import threading
import time

from analyse.analyse_manager import analyse_all, analyse_all_data
from analyse.read_db import node_data_insert_db
from task.input import *
from task.logmanage import *
from task.task_manager_db import *

app_logger = setup_logger("task_manager", "./logs/app.log")


def create_task(data):
    """

    :param data:
    :return:
    """
    try:
        app_logger.info(f"创建任务")
        task_name = data.get('task_name')
        all_name = task_select_all_name_db()
        if task_name in all_name:
            return {"error": f"任务{task_name}已存在"}
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        result = task_insert_db(data)
        if "success" in result:
            return {"success": f"创建任务{task_name} 成功"}
        else:
            return result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def select_task(task_name):
    """

    :param task_name:
    :return:
    """
    try:
        app_logger.info(f"查询任务")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        jmx_list = task_select_db(task_name)
        app_logger.debug(jmx_list)
        if jmx_list is None:
            return {"error": f"task {task_name} not found"}
        return jmx_list
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def select_task_history(task_name):
    """

    :param task_name:
    :return:
    """
    try:
        app_logger.info(f"select_task_history")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        return_results = task_history_select_db(task_name)
        app_logger.debug(return_results)
        return return_results
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def select_task_runtimes_history(task_name, runtimes):
    """

    :param runtimes:
    :param task_name:
    :return:
    """
    try:
        app_logger.info(f"select_task_runtimes_history")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        return_results = task_history_select_runtimes_db(task_name, runtimes)
        app_logger.debug(return_results)
        return return_results
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def select_task_runtimes(task_name):
    """

    :param task_name:
    :return:
    """
    try:
        app_logger.info(f"select_task_runtimes")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        jmx_list = task_select_runtimes_db(task_name)
        app_logger.debug(jmx_list)
        if jmx_list is None:
            return {"error": f"任务 {task_name} 未发现"}
        tmp = {
            "runtime": f"{jmx_list}"
        }

        json_jmx = json.dumps(tmp)
        app_logger.debug(json_jmx)
        return jmx_list
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def select_task_all():
    """

    :return:
    """
    try:
        app_logger.info(f"查询所有任务")
        tmp = []
        jmx_list_all = task_select_all_db()
        app_logger.debug(jmx_list_all)
        if jmx_list_all is None:
            return {"error": "任务未发现"}
        return jmx_list_all
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def update_task(data):
    """

    :param data:
    :return:
    """
    try:
        app_logger.info(f"更新任务")
        task_name = data.get('task_name')
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        status = task_get_status(task_name)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        result = task_update_db(data)
        if "success" in result:
            return {"success": f"更新任务 {task_name} 成功"}
        else:
            return result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def delete_task(task_name):
    """
    删除任务
    :param task_name:
    :return:
    """
    try:
        app_logger.info(f"删除任务")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        status = task_get_status(task_name)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}

        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}
        result = task_delete_db(task_name)
        if "success" in result:
            return {"success": f"删除任务 {task_name} 成功"}
        else:
            return result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def result_insert(task_name, runtimes, start_time, node_list):
    """

    :param task_name:
    :param runtimes:
    :param node_list:
    :return:
    """
    # print(start_time)
    # print(type(start_time))
    try:
        app_logger.info(f"result_insert")
        duration = task_get_duration(task_name)
        for node in node_list:
            data = {
                'task_name': task_name,
                'runtimes': runtimes,
                'node': node,
                'duration': duration
            }
            perf_run(data)
        app_logger.debug(f"sleep {duration}")
        time.sleep(duration + 60)
        for node in node_list:
            result_tmp = analyse_all(node, start_time, duration, task_name, runtimes)
            result_data_tmp = analyse_all_data(node, start_time, duration, task_name, runtimes)
            data = {
                'task_name': task_name,
                'runtimes': runtimes,
                'node': node,
                'result': result_tmp,
                'result_data': result_data_tmp
            }
            result_insert_db(data)
            perf_insert_db(data)
        task_update_status(task_name=task_name, status=f"completed")
        return {"success": "success"}
    except Exception as e:
        app_logger.error(e)
        task_update_status(task_name=task_name, status=f"error:{e}")
        return {"error": f"{e}"}


def result_analyse(data):
    """
    time.sleep(60)
    :param data:
    :return:
    """
    try:
        app_logger.info(f"result_analyse")
        task_name = data.get("task_name")
        duration = task_get_duration(task_name)
        time.sleep(duration * 2 + 120)
        perf_save_data(data)
        perf_analyse_svg(data)
        task_update_status(task_name=data.get("task_name"), status=f"completed")
        return {"success": "success"}
    except Exception as e:
        app_logger.error(e)
        task_update_status(task_name=data.get("task_name"), status=f"error:{e}")
        return {"error": f"{e}"}


def process_analyse_pid_run(task_name, runtimes, duration, node, pid):
    try:

        url = f"http://{node}:8000/analyse/process/{task_name}/{runtimes}/{pid}/{duration}"
        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            result = response.json()
            app_logger.debug(result)
        return {"success": "success"}
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def process_analyse_pid(task_name, runtimes, duration, node, pid):
    """
    根据进程pid进行进程分析
    """
    try:
        result_data_tmp = {}
        thread = threading.Thread(target=process_analyse_pid_run, args=(task_name, runtimes, duration, node, pid))
        thread.start()
        time.sleep(30)
        time.sleep(int(duration))
        try:
            url = f"http://{node}:8000/analyse/process/{task_name}/{runtimes}/{pid}"
            # print(url)
            response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
            if response.status_code == 200:
                # print(response.json())
                result = response.json()
                # print(result)
                # print(json.loads(result))
                result_data_tmp[f"{node}"] = result
            else:
                result_data_tmp[f"{node}"] = {}

        except Exception as e:
            app_logger.error(e)
            result_data_tmp[f"{node}"] = {}
            return {"error": f"{e}"}


        start_time = task_get_start_time(task_name)
        node_data_insert_db(node, 'process', start_time, result_data_tmp, duration, task_name, runtimes)

        data = {
            'task_name': task_name,
            'runtimes': runtimes,
            'node': node,
            'result': result_data_tmp,
            'result_data': result_data_tmp
        }

        result_insert_db(data)
        task_update_status(task_name=task_name, status=f"completed")
        return data
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def process_analyse_command(task_name, runtimes, duration, node, command):
    """

    """
    try:
        pass
        return {"success": "success"}
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def exec_task(task_name):
    """
    执行任务
    :param task_name:
    :return:
    """
    try:
        app_logger.info(f"执行任务{task_name}")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        if str_num(task_name):
            pass
        else:
            return {"error": "任务名只支持字母、数字、下划线、中文组合"}

        status = task_get_status(task_name)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}

        node_all_tmp = task_get_node(task_name)
        node_all = node_all_tmp.replace(' ', '')
        node_list = node_all.split(",")
        # 更新运行时间和运行次数
        task_update_start_time(task_name)
        start_time = task_get_start_time(task_name)
        # # print(start_time)
        # # print(type(start_time))
        task_update_runtimes(task_name)
        runtimes = task_get_runtimes(task_name)

        task_type = task_get_type(task_name)
        print(task_type)

        duration = task_get_duration(task_name)
        if task_type == "function":
            task_history_insert_db(task_name)
            task_update_status(task_name=task_name, status=f"running")
            for node in node_list:
                data = {
                    'task_name': task_name,
                    'runtimes': runtimes,
                    'node': node,
                    'duration': duration
                }
                perf_g_run(data)

            for node in node_list:
                data = {
                    'task_name': task_name,
                    'runtimes': runtimes,
                    'node': node,
                    'duration': duration
                }

                thread = threading.Thread(target=result_analyse, args=(data,))
                thread.start()
            return {"success": "success"}
        elif task_type == "system":

            task_history_insert_db(task_name)
            task_update_status(task_name=task_name, status=f"running")
            thread = threading.Thread(target=result_insert, args=(task_name, runtimes, start_time, node_list))
            thread.start()
            return {"success": "success"}
        elif task_type == "process":
            pid = task_get_pid(task_name)
            command = task_get_command(task_name)
            if pid:

                task_history_insert_db(task_name)
                task_update_status(task_name=task_name, status=f"running")
                thread = threading.Thread(target=process_analyse_pid,
                                          args=(task_name, runtimes, duration, node_list, pid))
                thread.start()
            elif command:
                # task_history_insert_db(task_name)
                # task_update_status(task_name=task_name, status=f"running")
                # thread = threading.Thread(target=process_analyse_command,
                #                           args=(task_name, runtimes, duration, node_list, command))
                # thread.start()
                return {"error": "暂不支持"}
            else:
                return {"error": "没有pid"}
            return {"success": "success"}
        else:

            task_history_insert_db(task_name)
            task_update_status(task_name=task_name, status=f"running")
            thread = threading.Thread(target=result_insert, args=(task_name, runtimes, start_time, node_list))
            thread.start()
            return {"success": "success"}
    except Exception as e:
        app_logger.error(e)
        task_history_insert_db(task_name)
        task_update_status(task_name=task_name, status=f"error:{e}")
        return {"error": f"{e}"}


def result_select(task_name, runtimes, node):
    """

    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        # if True:
        app_logger.debug("result_select")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        status = task_get_history_status(task_name, runtimes)
        # print(status)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        return_result = result_select_db(task_name, runtimes, node)
        if task_get_type(task_name) == 'system':
            perf_result = perf_select_db(task_name, runtimes, node)
            return_result['result']['perf'] = (perf_result)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def result_data_select(task_name, runtimes, node):
    """

    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        # if True:
        app_logger.debug("result_data_select")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        status = task_get_history_status(task_name, runtimes)
        # print(status)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        return_result = data_select_db(task_name, runtimes, node)
        # print(return_result)
        # perf_result = perf_select_db(task_name, runtimes, node)
        # return_result['result']['perf'] = (perf_result)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"result_data_select": f"{e}"}


# data_select_db_format


def result_data_select_format(task_name, runtimes, node):
    """

    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        # if True:
        app_logger.debug("result_data_select")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        status = task_get_history_status(task_name, runtimes)
        # print(status)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        return_result = data_select_db_format(task_name, runtimes, node)
        # print(return_result)
        # perf_result = perf_select_db(task_name, runtimes, node)
        # return_result['result']['perf'] = (perf_result)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"result_data_select": f"{e}"}


def perf_select(task_name, runtimes, node):
    """

    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        app_logger.info(f"perf_select")
        all_name = task_select_all_name_db()
        if task_name not in all_name:
            return {"error": f"任务{task_name}不存在"}
        status = task_get_history_status(task_name, runtimes)
        if status.get('error'):
            return status
        if status.get("success") == 'running':
            return {"error": "任务运行中"}
        return_result = perf_select_db(task_name, runtimes, node)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}
