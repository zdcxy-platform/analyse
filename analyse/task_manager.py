import json

from analyse.input import *
from analyse.logmanage import *
from analyse.task_manager_db import *

app_logger = setup_logger("task_manager", "./logs/app.log")


def create_task(data):
    """

    :param data:
    :return:
    """
    app_logger.info(f"创建任务")
    task_name = data.get('task_name')
    if str_num(task_name):
        pass
    else:
        return {"error": "任务名只支持字母、数字、下划线、中文组合"}
    duration = data.get("duration")
    if integer_or_string_1(duration):
        pass
    else:
        return {"error": "持续时间只支持正整数"}
    result = task_insert_db(data)
    if "success" in result:
        return {"success": f"创建任务{task_name} 成功"}
    else:
        return result


def select_task(task_name):
    """

    :param task_name:
    :return:
    """
    app_logger.info(f"查询任务")
    if str_num(task_name):
        pass
    else:
        return {"error": "任务名只支持字母、数字、下划线、中文组合"}
    jmx_list = task_select_db(task_name)
    app_logger.debug(jmx_list)
    if jmx_list is None:
        return {"error": f"task {task_name} not found"}
    return jmx_list


def select_task_history(task_name):
    """

    :param task_name:
    :return:
    """
    app_logger.info(f"查询任务")
    if str_num(task_name):
        pass
    else:
        return {"error": "任务名只支持字母、数字、下划线、中文组合"}
    return_results = task_history_select_db(task_name)
    app_logger.debug(return_results)
    return return_results


def select_task_runtimes_history(task_name, runtimes):
    """

    :param task_name:
    :return:
    """
    app_logger.info(f"查询任务")
    if str_num(task_name):
        pass
    else:
        return {"error": "任务名只支持字母、数字、下划线、中文组合"}
    return_results = task_history_select_runtimes_db(task_name, runtimes)
    app_logger.debug(return_results)
    return return_results



def select_task_runtimes(task_name):
    """

    :param task_name:
    :return:
    """
    app_logger.info(f"查询任务")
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


def select_task_all():
    """

    :return:
    """
    app_logger.info(f"查询所有任务")
    tmp = []
    jmx_list_all = task_select_all_db()
    app_logger.debug(jmx_list_all)
    if jmx_list_all is None:
        return {"error": "任务未发现"}
    return jmx_list_all


def update_task(data):
    """

    :param data:
    :return:
    """
    app_logger.info(f"更新任务")
    task_name = data.get('task_name')
    if str_num(task_name):
        pass
    else:
        return {"error": "任务名只支持字母、数字、下划线、中文组合"}
    duration = data.get("duration")
    if integer_or_string_1(duration):
        pass
    else:
        return {"error": "持续时间只支持正整数"}
    result = task_update_db(data)
    if "success" in result:
        return {"success": f"更新任务 {task_name} 成功"}
    else:
        return result


def delete_task(task_name):
    """
    删除任务
    :param task_name:
    :return:
    """
    app_logger.info(f"删除任务")
    if str_num(task_name):
        pass
    else:
        return {"error": "任务名只支持字母、数字、下划线、中文组合"}
    result = task_delete_db(task_name)
    if "success" in result:
        return {"success": f"删除任务 {task_name} 成功"}
    else:
        return result


def exec_task(task_name):
    """
    执行任务
    :param task_name:
    :return:
    """
    app_logger.info(f"执行任务{task_name}")
    if str_num(task_name):
        pass
    else:
        return {"error": "任务名只支持字母、数字、下划线、中文组合"}

    node = task_get_node(task_name)

    # 更新运行时间和运行次数
    task_update_start_time(task_name)
    start_time = task_get_start_time(task_name)
    task_update_runtimes(task_name)
    runtimes = task_get_runtimes(task_name)
    try:
        print(node + ";" + start_time + ";" + runtimes)
        data = [{'内存': '内存测试高'}, {'内存': '内存测试高'}, {'内存': '内存测试高'}, {'内存': '内存测试高'}]
        task_history_insert_db(task_name, data)
        return {"success": "success"}
    except Exception as e:
        app_logger.error(e)
        task_update_status(task_name=task_name, status=f"error:{e}")
        return {"error": f"{e}"}
