import threading
import time

import pymysql
import requests
from engineio import json

from analyse.analyse_manager import analyse_all, analyse_all_data
from analyse.perf_analyse import perf_save_data, perf_analyse_svg, perf_g_run, perf_analyse_top30
from analyse.process_analyse import analyse_process, analyse_process_all, analyse_java, analyse_java_all
from analyse.read_db import node_data_insert_db
from task.input import str_num
from task.logmanage import setup_logger, read_db_config
from task.task_manager_db import task_select_all_name_db, task_insert_db, task_select_db, task_history_select_db, \
    task_history_select_runtimes_db, task_select_runtimes_db, task_select_all_db, task_update_db, task_get_status, \
    task_delete_db, task_get_duration, perf_run, result_insert_db, perf_insert_db, task_update_status, \
    task_get_start_time, result_insert_porcess_db, task_get_node, task_update_start_time, \
    task_update_runtimes, task_get_runtimes, task_history_insert_db, task_get_command, task_get_pid, result_select_db, \
    perf_select_db, task_get_history_status, data_select_db, data_select_db_format, task_update_history_status

app_logger = setup_logger("task_manager", "./logs/app.log")


def create_task(data):
    """
    创建任务的函数。

    根据传入的数据创建新任务。首先检查任务名是否已存在，然后验证任务名的格式，最后将任务信息插入数据库。

    参数:
    - data (dict): 包含任务信息的字典，必须包含任务名。

    返回:
    - dict: 创建任务的结果。如果成功，返回包含成功消息的字典；如果失败，返回包含错误消息的字典。
    """
    try:
        # 记录创建任务的开始信息
        app_logger.info(f"创建任务")

        # 从数据中获取任务名
        task_name = data.get('task_name')
        task_type = data.get("task_type")
        all_name = task_select_all_name_db(task_type)

        # 检查任务名是否已存在
        if task_name in all_name:
            return {"error": f"任务{task_name}已存在"}

        # 验证任务名是否符合要求
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}

        # 将任务信息插入数据库
        result = task_insert_db(data)

        # 根据插入结果返回相应的信息
        if "success" in result:
            return {"success": f"创建任务{task_name} 成功"}
        else:
            return result
    except Exception as e:
        # 记录异常信息
        app_logger.error(e)
        # 返回异常信息
        return {"error": f"{e}"}


def select_task(task_name, task_type):
    """
    根据任务名称选择任务。
    
    从数据库中查询指定任务名称的任务配置，并返回任务相关的JMX列表。如果任务不存在或名称格式不正确，则返回错误信息。
    
    参数:
    - task_name: 任务名称，用于查询数据库中的任务配置。
    
    返回:
    - 如果任务存在且名称格式正确，返回该任务的JMX列表。
    - 如果任务不存在或名称格式不正确，返回包含错误信息的字典。
    """

    try:
        # 查询任务
        app_logger.info(f"查询任务")
        # 从数据库中获取所有任务名称
        all_name = task_select_all_name_db(task_type)
        # 检查任务名称是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        # 检查任务名称是否符合规定格式
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        # 根据任务名称从数据库中查询任务的JMX列表
        jmx_list = task_select_db(task_name, task_type)
        # 输出查询结果到日志
        app_logger.debug(jmx_list)
        # 检查查询结果是否为空
        if jmx_list is None:
            return {"error": f"task {task_name} not found"}
        # 返回查询结果
        return jmx_list
    except Exception as e:
        # 记录异常信息到日志
        app_logger.error(e)
        # 返回异常信息
        return {"error": f"{e}"}


def select_task_history(task_name, task_type):
    """
    根据任务名称查询任务的历史记录。

    本函数尝试从数据库中检索与给定任务名称匹配的历史记录。
    如果任务名称不存在或格式不正确，则返回错误信息。
    如果成功检索到历史记录，则返回这些记录。

    参数:
    - task_name: 待查询的任务名称。

    返回:
    - 如果任务名称不存在或格式不正确，返回一个包含错误信息的字典。
    - 如果查询成功，返回包含任务历史记录的字典。
    """

    try:
        # 记录查询开始
        app_logger.info(f"select_task_history")

        # 查询所有任务名称
        all_name = task_select_all_name_db(task_type)

        # 检查任务名称是否存在
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}

        # 检查任务名称格式是否正确
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}

        # 查询并返回指定任务的历史记录
        return_results = task_history_select_db(task_name,task_type)
        app_logger.debug(return_results)
        return return_results
    except Exception as e:
        # 记录查询异常
        app_logger.error(e)
        return {"error": f"{e}"}


def select_task_runtimes_history(task_name, runtimes, task_type):
    """
    根据任务名称和运行次数，从数据库中查询并返回指定任务的历史运行时长数据。
    
    :param task_type:
    :param task_name: 任务名称，用于查询任务历史数据的关键标识。
    :param runtimes: 运行次数。
    :return: 返回查询结果，如果任务不存在或参数不合法，则返回错误信息。
    """
    try:
        # 记录查询开始的信息
        app_logger.info(f"select_task_runtimes_history")

        # 查询数据库中所有任务的名称
        all_name = task_select_all_name_db(task_type)

        # 检查请求的任务名称是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}

        # 检查任务名称是否符合命名规则
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}

        # 从数据库中查询并返回指定任务的历史运行时长数据
        return_results = task_history_select_runtimes_db(task_name, runtimes, task_type)
        app_logger.debug(return_results)  # 记录查询结果的调试信息
        return return_results
    except Exception as e:
        # 记录查询过程中出现的异常信息
        app_logger.error(e)
        # 返回异常信息，告知调用者查询失败的原因
        return {"error": f"{e}"}


def select_task_runtimes(task_name, task_type):
    """
    根据任务名称选择任务的运行时信息。
    
    从数据库中查询指定任务名称的运行时信息，并返回。如果任务名称不存在或格式不正确，则返回错误信息。
    
    :param task_type:
    :param task_name: 任务名称
    :return: 任务的运行时信息列表，如果任务不存在或出现异常，则返回包含错误信息的字典。
    """
    try:
        # 记录函数开始执行的日志
        app_logger.info(f"select_task_runtimes")

        # 从数据库中查询所有任务名称
        all_name = task_select_all_name_db(task_type)

        # 检查任务名称是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}

        # 检查任务名称是否符合规定格式
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}

        # 从数据库中查询指定任务的运行时信息
        jmx_list = task_select_runtimes_db(task_name, task_type)
        app_logger.debug(jmx_list)

        # 检查查询结果是否为空
        if jmx_list is None:
            return {"error": f"任务 {task_name} 未发现"}

        # 将查询结果转换为JSON格式
        tmp = {
            "runtime": f"{jmx_list}"
        }
        json_jmx = json.dumps(tmp)
        app_logger.debug(json_jmx)

        # 返回转换后的JSON格式数据
        return jmx_list
    except Exception as e:
        # 记录异常信息
        app_logger.error(e)
        # 返回异常信息
        return {"error": f"{e}"}


def select_task_all():
    """
    从数据库中查询所有任务的信息。
    
    这个函数尝试从数据库中获取所有任务的列表，并返回这个列表。如果发生错误或者没有找到任务，
    它会返回一个包含错误信息的字典。
    
    Returns:
        list or dict: 如果查询成功，返回包含所有任务信息的列表；如果查询失败或没有找到任务，
                      返回一个包含错误信息的字典。
    """
    try:
        # 记录查询所有任务的开始信息
        app_logger.info(f"查询所有任务")
        # 调用函数从数据库中查询所有任务的信息
        jmx_list_all = task_select_all_db()
        # 使用debug级别记录查询结果
        app_logger.debug(jmx_list_all)
        # 检查查询结果是否为空，如果为空，则返回错误信息
        if jmx_list_all is None:
            return {"error": "任务未发现"}
        # 如果查询成功，返回查询结果
        return jmx_list_all
    except Exception as e:
        # 如果发生异常，记录异常信息，并返回包含异常信息的字典
        app_logger.error(e)
        return {"error": f"{e}"}


def update_task(data):
    """
    更新任务信息。

    通过传入的任务数据更新数据库中的任务信息。如果任务不存在、任务正在运行、任务名格式不正确或更新操作失败，则返回相应的错误信息。
    
    :param data: 包含任务名称和更新信息的字典。
    :return: 更新操作的结果，成功时返回成功信息，失败时返回错误信息。
    """
    try:
        # 记录更新任务的日志信息
        app_logger.info(f"更新任务")
        # 从传入的数据中获取任务名称
        task_name = data.get('task_name')
        task_type = data.get('task_type')
        # 获取数据库中所有任务的名称
        all_name = task_select_all_name_db(task_type)
        # 检查任务名称是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        # 获取任务的当前状态
        status = task_get_status(task_name, task_type)
        # 如果状态获取失败，则直接返回错误信息
        if status.get('error'):
            return status
        # 如果任务正在运行，则不允许更新
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        # 检查任务名称是否符合格式要求
        if not str_num(task_name):
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        # 更新任务信息到数据库
        result = task_update_db(data)
        # 如果更新成功，则返回成功信息
        if "success" in result:
            return {"success": f"更新任务 {task_name} 成功"}
        # 如果更新失败，则返回失败的具体信息
        else:
            return result
    except Exception as e:
        # 记录更新任务时出现的异常信息
        app_logger.error(e)
        # 返回异常信息
        return {"error": f"{e}"}


def delete_task(task_name, task_type):
    """
    删除指定的任务。

    参数:
    task_name (str): 要删除的任务名称。

    返回:
    dict: 删除操作的结果。如果任务删除成功，返回包含"success"键的消息；
          如果任务删除失败，返回包含"error"键和错误消息的字典。
    """
    try:
        # 记录删除任务的开始信息
        app_logger.info(f"删除任务")
        # 获取所有任务名称，用于后续判断任务是否存在
        all_name = task_select_all_name_db(task_type)
        # 检查任务是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        # 获取任务的状态
        status = task_get_status(task_name, task_type)
        # 如果状态获取失败，直接返回错误信息
        if status.get('error'):
            return status
        # 如果任务正在运行，则不能删除
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        # 检查任务名称是否符合规定
        if not str_num(task_name):
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        # 删除任务 from 数据库
        result = task_delete_db(task_name, task_type)
        # 根据删除结果返回相应的信息
        if "success" in result:
            return {"success": f"删除任务 {task_name} 成功"}
        else:
            return result
    except Exception as e:
        # 记录异常信息
        app_logger.error(e)
        # 返回异常信息
        return {"error": f"{e}"}


def delete_task_history(task_name, number, task_type):
    """
    删除指定的任务执行历史。

    参数:
    task_name (str): 要删除的任务名称。
    number (str): 要删除的任务执行次数。


    返回:
    dict: 删除操作的结果。如果任务删除成功，返回包含"success"键的消息；
          如果任务删除失败，返回包含"error"键和错误消息的字典。
    """
    try:
        # 记录删除任务的开始信息
        app_logger.info(f"删除任务")
        # 获取所有任务名称，用于后续判断任务是否存在
        all_name = task_select_all_name_db(task_type)
        # 检查任务是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        # 获取任务的状态
        status = task_get_history_status(task_name, number, task_type)
        # 如果状态获取失败，直接返回错误信息
        if status.get('error'):
            return status
        # 如果任务正在运行，则不能删除
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        # 检查任务名称是否符合规定
        if not str_num(task_name):
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        # 删除任务 from 数据库
        result = task_update_history_status(task_name, number, 'deleted', task_type)
        # 根据删除结果返回相应的信息
        if "success" in result:
            return {"success": f"删除任务 {task_name}执行次数{number}成功"}
        else:
            return result
    except Exception as e:
        # 记录异常信息
        app_logger.error(e)
        # 返回异常信息
        return {"error": f"{e}"}


def result_insert(task_name, runtimes, start_time, node_list, task_type):
    """
    插入任务结果数据。

    该函数负责将给定任务在指定节点上运行的结果插入到数据库中。它首先计算任务持续时间，
    然后为每个节点生成性能运行数据，之后暂停一段时间，接着分析并插入任务结果数据，并更新任务状态。

    :param task_type:
    :param task_name: 任务名称，用于标识特定的任务。
    :param runtimes: 任务运行次数，表示任务执行的轮次。
    :param start_time: 任务开始时间，用于计算任务持续时间和分析任务结果。
    :param node_list: 节点列表，指定任务运行的环境或位置。
    :return: 返回一个字典，包含操作结果的反馈信息。
    """
    # print(start_time)
    # print(type(start_time))
    try:
        # 记录函数开始执行的日志。
        app_logger.info(f"result_insert")
        # 获取任务持续时间。
        duration = task_get_duration(task_name, task_type)
        # 为每个节点生成性能运行数据。
        for node in node_list:
            data = {
                'task_name': task_name,
                'runtimes': runtimes,
                'node': node,
                'duration': duration
            }
            perf_run(data)
        # 记录暂停时间的日志。
        app_logger.debug(f"sleep {duration}")
        # 暂停执行，确保结果数据的准确。
        time.sleep(duration * 2 + 60)
        # 分析并插入每个节点的任务结果数据。
        for node in node_list:
            result_tmp = analyse_all(node, start_time, duration, task_name, runtimes)
            result_data_tmp = analyse_all_data(node, start_time, duration, task_name, runtimes)
            data = {
                'task_name': task_name,
                'runtimes': runtimes,
                'node': node,
                'result': result_tmp,
                'task_type': task_type,
                'result_data': result_data_tmp
            }
            result_insert_db(data)
            perf_insert_db(data)
        # 更新任务状态为完成。
        task_update_status(task_name=task_name, status=f"completed", task_type=task_type)
        return {"success": "success"}
    except Exception as e:
        # 记录错误信息，并更新任务状态为错误。
        app_logger.error(e)
        task_update_status(task_name=task_name, status=f"error:{e}", task_type=task_type)
        return {"error": f"{e}"}


def result_analyse(data):
    """
    分析给定任务的结果。此函数首先记录分析开始的信息，然后获取任务的持续时间以计算分析等待时间，模拟耗时过程。
    在等待期结束后，保存性能数据，生成分析图表，最后更新任务状态为完成。

    :param data: 包含任务信息的字典，包括任务名称。
    :return: 返回一个字典，'success' 表示分析成功，'error' 表示分析出错。
    """
    try:
        # 记录结果分析的开始
        app_logger.info(f"result_analyse")

        # 获取任务名称
        task_name = data.get("task_name")
        task_type = data.get("task_type")

        # 获取任务持续时间并计算等待时间
        duration = task_get_duration(task_name, task_type)

        # 模拟耗时过程
        time.sleep(duration * 2 + 120)

        # 保存性能数据
        perf_save_data(data)

        # 短暂暂停以模拟数据保存时间
        time.sleep(10)

        # 生成性能分析图表
        perf_analyse_svg(data)
        data_result = perf_analyse_top30(data)
        data_result_all = {
            'task_name': data.get("task_name"),
            'runtimes': data.get("runtimes"),
            'node': data.get("node"),
            'result': data_result,
            'result_data': data_result
        }
        result_insert_db(data_result_all)

        # 更新任务状态为完成
        task_update_status(task_name=data.get("task_name"), status=f"completed", task_type=task_type)

        # 返回成功信息
        return {"success": "success"}
    except Exception as e:
        # 记录错误
        app_logger.error(e)

        # 更新任务状态为错误
        task_update_status(task_name=data.get("task_name"), status=f"error:{e}", task_type=task_type)

        # 返回错误信息
        return {"error": f"{e}"}


def process_analyse_pid_run(task_name, runtimes, duration, node, pid):
    """
    进行任务分析。

    该函数通过发送HTTP请求来分析特定任务的运行情况，并返回分析结果。

    参数:
    - task_name (str): 任务名称。
    - runtimes (int): 任务运行次数。
    - duration (int): 任务持续时间。
    - node (str): 节点地址，用于构建请求URL。
    - pid (int): 进程ID。

    返回:
    - dict: 包含分析结果的字典。如果分析成功，返回{"success": "success"}；
            如果分析失败，返回{"error": "错误信息"}。
    """
    try:
        # 构建请求URL
        url = f"http://{node}:8000/analyse/process/{task_name}/{runtimes}/{pid}/{duration}"
        # 发送GET请求，获取分析结果
        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
        # 检查响应状态码
        if response.status_code == 200:
            # 解析响应内容
            result = response.json()
            # 检查结果代码
            if result.get('code') == 200:
                # 如果分析成功，返回成功信息
                return {"success": "success"}
            else:
                # 如果分析失败，返回错误信息
                return {"error": f"{result.get('message')}"}
        # 无论如何，都返回成功信息（可能会重复返回，但确保函数总是以返回成功结束）
        return {"success": "success"}
    except Exception as e:
        # 记录错误日志
        app_logger.error(e)
        # 返回错误信息
        return {"error": f"{e}"}


def process_analyse_all(task_name, runtimes, duration, node, pid_list):
    """
    根据进程pid进行进程分析

    参数:
    task_name (str): 任务名称
    runtimes (int): 运行次数
    duration (float): 持续时间
    node (str): 节点信息
    pid_list (list): 进程ID列表

    返回:
    dict: 包含错误信息的字典，如果没有错误则为空
    """
    try:
        # 初始化线程列表
        thread_all = []
        # 遍历进程ID列表，为每个进程创建并启动一个线程
        for pid in pid_list:
            # 创建线程，目标函数为process_analyse_pid，参数包括任务名称、运行次数、持续时间、节点信息和进程ID
            thread = threading.Thread(target=process_analyse_pid,
                                      args=(task_name, runtimes, duration, node, pid))
            # 启动线程
            thread.start()
            # 将线程添加到线程列表中
            thread_all.append(thread)
        # 遍历线程列表，等待所有线程完成
        for thread in thread_all:
            thread.join()
        # 所有线程完成后，更新任务状态为完成
        task_update_status(task_name=task_name, status=f"completed", task_type='process')
    except Exception as e:
        # 捕获异常，记录错误日志，并返回错误信息
        app_logger.error(e)
        return {"error": f"{e}"}


def process_analyse_pid(task_name, runtimes, duration, node, pid):
    """
    根据进程pid进行进程分析
    """
    try:
        # 调用进程分析函数
        process_analyse_pid_run(task_name, runtimes, duration, node, pid)
        while_number = 0
        # 等待进程分析完成
        time.sleep(30)
        try:
            while True:
                time.sleep(30)
                while_number += 1
                if while_number > 600:
                    result_data_tmp = {}
                    break
                try:
                    # 构造请求url
                    url = f"http://{node}:8000/analyse/process/{task_name}/{runtimes}/{pid}"
                    # print(url)
                    app_logger.debug(url)
                    # 发送http请求获取分析结果
                    response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
                    if response.status_code == 200:
                        # print(response.json())
                        result = response.json()
                        app_logger.debug(result)
                        # print(json.loads(result))
                        result_data_tmp = result.get("data")
                        if result.get('code') == 200:
                            if result.get('data'):
                                break
                except Exception as e:
                    app_logger.error(e)

        except Exception as e:
            app_logger.error(e)
            return {"error": f"{e}"}

        # 获取任务开始时间
        start_time = task_get_start_time(task_name, 'process')
        # 将分析结果插入数据库
        node_data_insert_db(node, f'process-{pid}', start_time, result_data_tmp, duration, task_name, runtimes)

        data = {
            'task_name': task_name,
            'runtimes': runtimes,
            'node': node,
            'pid': pid,
            'result': analyse_process(result_data_tmp),
            'result_data': analyse_process_all(result_data_tmp),
            'task_type': 'process'
        }

        # 将处理后的结果插入数据库
        result_insert_porcess_db(data)

        return data
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def java_analyse_pid_run(task_name, runtimes, duration, node, pid):
    """
    远程调用Java分析服务，分析指定进程的性能数据。

    Args:
        task_name (str): 任务名称，用于标识不同的分析任务。
        runtimes (int): 运行次数，指示需要进行分析的次数。
        duration (int): 持续时间，每次分析持续的时间。
        node (str): 节点地址，指定运行分析服务的节点。
        pid (int): 进程ID，需要分析的进程标识符。

    Returns:
        dict: 包含分析结果的字典，如果成功，返回{"success": "success"}，否则返回错误信息。
    """
    try:
        # 构造请求URL
        url = f"http://{node}:8000/analyse/java/{task_name}/{runtimes}/{pid}/{duration}"
        # 发起GET请求到分析服务
        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
        # 检查响应状态码
        if response.status_code == 200:
            # 解析响应内容
            result = response.json()
            # 检查结果代码
            if result.get('code') == 200:
                # 如果成功，返回成功信息
                return {"success": "success"}
            else:
                # 如果失败，返回错误信息
                return {"error": f"{result.get('message')}"}
        # 无论如何，都返回成功信息（可能会重复返回，但确保调用方知道请求已被处理）
        return {"success": "success"}
    except Exception as e:
        # 记录错误信息
        app_logger.error(e)
        # 返回异常错误信息
        return {"error": f"{e}"}


def java_analyse_all(task_name, runtimes, duration, node, pid_list):
    """
    根据进程pid进行进程分析
    :param task_name: 任务名称
    :param runtimes: 运行次数
    :param duration: 持续时间
    :param node: 节点信息
    :param pid_list: 进程id列表
    :return: 错误信息字典，若无错误则返回None
    """
    try:
        # 初始化线程列表
        thread_all = []
        # 遍历进程id列表
        for pid in pid_list:
            # 创建线程，每个进程id对应一个线程
            thread = threading.Thread(target=java_analyse_pid,
                                      args=(task_name, runtimes, duration, node, pid))
            # 启动线程
            thread.start()
            # 将线程添加到线程列表中
            thread_all.append(thread)
        # 等待所有线程执行完毕
        for thread in thread_all:
            thread.join()
        # 所有任务完成后，更新任务状态为完成
        task_update_status(task_name=task_name, status=f"completed", task_type='java')
    except Exception as e:
        # 捕获异常并记录错误日志
        app_logger.error(e)
        # 返回错误信息字典
        return {"error": f"{e}"}


def java_analyse_pid(task_name, runtimes, duration, node, pid):
    """
    根据进程pid进行进程分析
    :param task_name: 任务名称
    :param runtimes: 运行次数
    :param duration: 持续时间
    :param node: 节点
    :param pid: 进程ID
    :return: 分析数据
    """
    try:
        # 调用其他函数进行分析
        java_analyse_pid_run(task_name, runtimes, duration, node, pid)
        while_number = 0
        # 等待分析完成
        time.sleep(30)
        try:
            while True:
                time.sleep(30)
                while_number += 1
                if while_number > 600:
                    result_data_tmp = {}
                    break
                try:
                    # 构造请求URL
                    url = f"http://{node}:8000/analyse/java/{task_name}/{runtimes}/{pid}"
                    # print(url)
                    app_logger.debug(url)
                    # 发送HTTP请求获取分析结果
                    response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
                    if response.status_code == 200:
                        # print(response.json())
                        result = response.json()
                        app_logger.debug(result)
                        # print(json.loads(result))
                        result_data_tmp = result.get("data")
                        if result.get('code') == 200:
                            if result.get('data'):
                                break

                except Exception as e:
                    app_logger.error(e)

        except Exception as e:
            app_logger.error(e)
            return {"error": f"{e}"}

        # 获取任务开始时间
        start_time = task_get_start_time(task_name, 'java')
        # 将分析结果插入数据库
        node_data_insert_db(node, f'java-{pid}', start_time, result_data_tmp, duration, task_name, runtimes)

        data = {
            'task_name': task_name,
            'runtimes': runtimes,
            'node': node,
            'pid': pid,
            'result': analyse_java(result_data_tmp),
            'result_data': analyse_java_all(result_data_tmp),
            'task_type': 'java'
        }

        # 将数据插入进程数据库
        result_insert_porcess_db(data)

        return data
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def exec_task(task_name, task_type):
    """
    执行指定的任务。
    
    根据任务名称，从数据库中检索任务信息，并根据任务类型执行相应的操作。
    如果任务不存在、任务名格式不正确或任务正在运行，则返回错误信息。
    否则，根据任务类型启动相应的处理线程，并更新任务状态。
    
    参数:
    - task_name: 任务名称，用于识别和检索任务。
    
    返回:
    - 字典对象，包含任务执行的结果信息，成功时为{"success": "success"}，失败时包含错误信息。
    """

    try:
        # 记录任务开始执行的日志信息
        app_logger.info(f"执行任务{task_name}")

        # 从数据库中获取所有任务名称，检查指定任务是否存在
        all_name = task_select_all_name_db(task_type)
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}

        # 检查任务名称是否符合规定格式
        if not str_num(task_name):
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}

        # 获取任务当前状态
        status = task_get_status(task_name, task_type)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
            # pass

        # 获取任务节点信息，并处理成列表形式
        node_all_tmp = task_get_node(task_name, task_type)
        node_all = node_all_tmp.replace(' ', '')
        node_list = node_all.split(",")
        app_logger.debug(node_list)

        # print(task_type)

        # 获取任务持续时间
        duration = task_get_duration(task_name, task_type)

        # 根据任务类型执行相应的操作
        if task_type == "function":
            # 对于函数类型任务，启动多个线程分别处理每个节点
            # 更新任务的开始时间和运行次数
            for node in node_list:
                url = f"http://{node}:8000/analyse/check_function"
                # print(url)
                app_logger.debug(url)
                response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
                if response.status_code == 200:
                    response_json = response.json()
                    if response_json.get('code') == 200:
                        pass
                    else:
                        return {"error": response_json.get('message')}
                elif response.status_code == 400:
                    response_json = response.json()
                    return {"error": f"节点{node}返回：{response_json.get('message')}"}
                else:
                    return {"error": f"节点{node}返回：{response.status_code}"}
            task_update_start_time(task_name, task_type)
            # start_time = task_get_start_time(task_name)
            task_update_runtimes(task_name, task_type)
            runtimes = task_get_runtimes(task_name, task_type)

            task_history_insert_db(task_name, task_type)

            task_update_status(task_name=task_name, status=f"running", task_type=task_type)
            for node in node_list:
                data = {
                    'task_name': task_name,
                    'runtimes': runtimes,
                    'node': node,
                    'duration': duration,
                    'task_type': task_type
                }
                perf_g_run(data)

            for node in node_list:
                data = {
                    'task_name': task_name,
                    'runtimes': runtimes,
                    'node': node,
                    'duration': duration,
                    'task_type': task_type
                }

                thread = threading.Thread(target=result_analyse, args=(data,))
                thread.start()
            return {"success": "success"}
        elif task_type == "system":
            # 对于系统类型任务，启动一个线程处理所有节点
            # 更新任务的开始时间和运行次数
            task_update_start_time(task_name, task_type)
            start_time = task_get_start_time(task_name, task_type)
            task_update_runtimes(task_name, task_type)
            runtimes = task_get_runtimes(task_name, task_type)

            task_history_insert_db(task_name, task_type)
            task_update_status(task_name=task_name, status=f"running", task_type=task_type)
            thread = threading.Thread(target=result_insert,
                                      args=(task_name, runtimes, start_time, node_list, task_type))
            thread.start()
            return {"success": "success"}
        elif task_type == "process":
            # 对于进程类型任务，根据PID或命令行启动处理线程
            pid = task_get_pid(task_name, task_type)
            app_logger.debug(pid)
            command = task_get_command(task_name, task_type)
            if pid:

                for node in node_list:
                    for pid_one in pid:
                        url = f"http://{node}:8000/analyse/check_process/{pid_one}"
                        # print(url)
                        app_logger.debug(url)
                        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
                        if response.status_code == 200:
                            response_json = response.json()
                            if response_json.get('code') == 200:
                                pass
                            else:
                                return {"error": response_json.get('message')}
                        elif response.status_code == 400:
                            response_json = response.json()
                            return {"error": f"节点{node}返回：{response_json.get('message')}"}
                        else:
                            return {"error": f"节点{node}返回：{response.status_code}"}

                # 更新任务的开始时间和运行次数
                task_update_start_time(task_name, task_type)
                # start_time = task_get_start_time(task_name)
                task_update_runtimes(task_name, task_type)
                runtimes = task_get_runtimes(task_name, task_type)
                task_history_insert_db(task_name, task_type)
                task_update_status(task_name=task_name, status=f"running", task_type=task_type)

                for node in node_list:
                    thread = threading.Thread(target=process_analyse_all,
                                              args=(task_name, runtimes, duration, node, pid))
                    thread.start()
            elif command:
                return {"error": "暂不支持"}
            else:
                return {"error": "没有pid"}
            return {"success": "success"}
        elif task_type == "java":
            # 对于进程类型任务，根据PID或命令行启动处理线程
            pid = task_get_pid(task_name, task_type)
            app_logger.debug(pid)
            command = task_get_command(task_name, task_type)
            if pid:

                for node in node_list:
                    for pid_one in pid:
                        url = f"http://{node}:8000/analyse/check_java/{pid_one}"
                        # print(url)
                        app_logger.debug(url)
                        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})

                        if response.status_code == 200:
                            response_json = response.json()
                            print(response_json)
                            if response_json.get('code') == 200:
                                pass
                            else:
                                return {"error": response_json.get('message')}
                        elif response.status_code == 400:
                            response_json = response.json()
                            return {"error": f"节点{node}返回：{response_json.get('message')}"}
                        else:
                            return {"error": f"节点{node}返回：{response.status_code}"}

                # 更新任务的开始时间和运行次数
                task_update_start_time(task_name, task_type)
                # start_time = task_get_start_time(task_name)
                task_update_runtimes(task_name, task_type)
                runtimes = task_get_runtimes(task_name, task_type)
                task_history_insert_db(task_name, task_type)
                task_update_status(task_name=task_name, status=f"running", task_type=task_type)

                for node in node_list:
                    thread = threading.Thread(target=java_analyse_all,
                                              args=(task_name, runtimes, duration, node, pid))
                    thread.start()
            elif command:
                return {"error": "暂不支持"}
            else:
                return {"error": "没有pid"}
            return {"success": "success"}
        else:
            # 对于未知类型任务
            return {"error": "error 任务类型不支持"}
    except Exception as e:
        # 记录任务执行过程中出现的异常
        app_logger.error(e)
        task_history_insert_db(task_name, task_type)
        task_update_status(task_name=task_name, status=f"error:{e}", task_type=task_type)
        return {"error": f"{e}"}


def result_select(task_name, runtimes, node, task_type):
    """
    根据任务名称、运行时间和节点选择结果

    :param task_type:
    :param task_name: 任务名称
    :param runtimes: 运行时间
    :param node: 节点
    :return: 选择的结果或错误信息
    """
    try:
        # 记录函数入口日志
        app_logger.debug("result_select")

        # 从数据库中获取所有任务名称
        all_name = task_select_all_name_db(task_type)

        # 检查任务是否存在
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}

        # 获取任务的历史状态
        status = task_get_history_status(task_name, runtimes, task_type)

        # 处理状态错误
        if status.get('error'):
            return status

        # 处理正在运行的任务
        if status.get("success") == 'running':
            return {"error": "任务运行中"}

        # 从数据库中选择结果
        return_result = result_select_db(task_name, runtimes, node, task_type)

        # 对于系统任务，获取性能结果
        if task_type == 'system':
            perf_result = perf_select_db(task_name, runtimes, node)
            return_result['result']['perf'] = perf_result

        # 返回最终结果
        return return_result
    except Exception as e:
        # 记录并返回任何发生的异常
        app_logger.error(e)
        return {"error": f"{e}"}


def result_data_select(task_name, runtimes, node, task_type):
    """
    根据任务名称、运行次数和节点选择结果数据

    :param task_type:
    :param task_name: 任务名称，用于标识特定的任务
    :param runtimes: 任务运行次数，用于获取特定运行的结果
    :param node: 节点信息，用于细化结果数据的获取
    :return: 返回结果数据，如果存在错误则返回错误信息
    """
    try:
        # 记录调试信息，表明进入result_data_select函数
        app_logger.debug("result_data_select")

        # 获取数据库中所有任务名称
        all_name = task_select_all_name_db(task_type)

        # 检查任务名称是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}

        # 获取任务的历史状态信息
        status = task_get_history_status(task_name, runtimes, task_type)

        # 如果状态信息中包含错误，直接返回错误信息
        if status.get('error'):
            return status

        # 如果任务仍在运行中，返回提示信息
        if status.get("success") == 'running':
            return {"error": "任务运行中"}

        # 从数据库中选择并返回结果数据
        return_result = data_select_db(task_name, runtimes, node, task_type)

        # perf_result = perf_select_db(task_name, runtimes, node)
        # return_result['result']['perf'] = (perf_result)

        # 返回结果数据
        return return_result
    except Exception as e:
        # 记录异常信息
        app_logger.error(e)

        # 返回异常信息
        return {"result_data_select": f"{e}"}


# data_select_db_format


def result_data_select_format(task_name, runtimes, node, task_type):
    """
    根据任务名称、运行次数和节点信息选择并格式化结果数据。

    :param task_type:
    :param task_name: 任务名称，用于标识特定的任务。
    :param runtimes: 任务运行的次数，用于获取特定运行次数的任务状态。
    :param node: 节点信息，用于获取特定节点的数据。
    :return: 返回格式化后的结果数据，如果遇到错误则返回错误信息。
    """
    try:
        # if True:
        app_logger.debug("result_data_select")
        all_name = task_select_all_name_db(task_type)
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        status = task_get_history_status(task_name, runtimes, task_type)
        # print(status)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        return_result = data_select_db_format(task_name, runtimes, node, task_type)
        # print(return_result)
        # perf_result = perf_select_db(task_name, runtimes, node)
        # return_result['result']['perf'] = (perf_result)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"result_data_select": f"{e}"}


def perf_select(task_name, runtimes, node, task_type):
    """
    执行性能选择任务。

    该函数根据任务名称、运行时间和节点信息来选择性能任务。它首先检查任务是否存在，
    然后检查任务的当前状态，最后执行性能选择数据库操作并返回结果。

    :param task_type:
    :param task_name: 任务名称，用于标识特定的任务。
    :param runtimes: 任务的运行时间，用于选择特定时间的任务。
    :param node: 节点信息，用于指定任务执行的节点。
    :return: 返回性能选择的结果，如果遇到错误则返回错误信息。
    """
    try:
        # 记录日志，表明开始执行perf_select函数
        app_logger.info(f"perf_select")

        # 获取数据库中所有任务名称
        all_name = task_select_all_name_db(task_type)

        # 检查任务名称是否存在于数据库中
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}

        # 获取任务的历史状态
        status = task_get_history_status(task_name, runtimes, task_type)

        # 如果获取状态时出现错误，直接返回错误信息
        if status.get('error'):
            return status

        # 如果任务正在运行，返回错误信息
        if status.get("success") == 'running':
            return {"error": "任务运行中"}

        # 执行性能选择数据库操作并返回结果
        return_result = perf_select_db(task_name, runtimes, node)
        return return_result
    except Exception as e:
        # 记录异常日志并返回错误信息
        app_logger.error(e)
        return {"error": f"{e}"}


def get_node_running(node_name):
    """
    检查指定节点上是否有数据分析任务正在运行

    :param node_name: 需要检查的节点名称
    :return: 如果有任务正在运行，则返回任务信息和节点信息；如果没有任务运行，则返回错误信息
    """
    try:
        # 读取数据库配置
        db_config = read_db_config()
        ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        # 连接数据库
        conn = pymysql.connect(host=ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()

        # 查询正在运行的任务
        sql = f"SELECT `task_name`,`node` from `tasks` WHERE status = 'running'"
        cursor.execute(sql)

        # 初始化节点列表和字符串变量
        all_node_list = []
        all_node_str = cursor.fetchall()

        # 关闭游标和数据库连接
        cursor.close()
        conn.close()

        # 如果查询结果不为空，则遍历所有节点字符串
        if all_node_str:
            for node_str_1 in all_node_str:
                task_name = node_str_1[0]
                node_str = node_str_1[1]
                # 移除节点字符串中的空格并分割成列表
                node_list_tmp = node_str.replace(' ', '')
                node_list = node_list_tmp.split(',')

                # 遍历节点列表，检查是否与传入的节点名称匹配
                for i in node_list:
                    if i == node_name:
                        # 如果匹配，则返回正在运行的任务信息和节点信息
                        return {"success": f"数据分析任务[{task_name}]在节点{node_name}上运行"}
                    all_node_list.append(i)

        # 如果没有找到正在运行的任务，则返回错误信息
        return {"error": "无任务运行"}
    except Exception as e:
        # 返回异常信息
        return {"error": f"error: {e}"}
