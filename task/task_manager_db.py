import ast
import traceback

import pymysql
import requests

from analyse.perf_analyse import perf_save_data
from task import db_config_pymysql
from task.logmanage import setup_logger

app_logger = setup_logger("task_manager_db")


def task_insert_db(data):
    """
    插入任务信息
    :param data: 任务信息
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"任务信息插入数据库：{data}")

        sql = f"""CREATE TABLE  IF NOT EXISTS  tasks (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        task_name VARCHAR(255),
                        task_type VARCHAR(255),
                        creator VARCHAR(255),
                        status VARCHAR(255),
                        create_time DATETIME,
                        start_time DATETIME,
                        duration VARCHAR(255),
                        node VARCHAR(255),
                        runtimes VARCHAR(255),
                        command VARCHAR(255),
                        pid VARCHAR(255)
                    );"""
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql)
        sql2 = f"""CREATE TABLE  IF NOT EXISTS  tasks_history (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        task_name VARCHAR(255),
                        task_type VARCHAR(255),
                        creator VARCHAR(255),
                        status VARCHAR(255),
                        create_time DATETIME,
                        start_time DATETIME,
                        duration VARCHAR(255),
                        node VARCHAR(255),
                        runtimes VARCHAR(255),
                        optimization_suggestion TEXT,
                        command VARCHAR(255),
                        pid VARCHAR(255)
                    );"""
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql2)
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return e
    try:
        if data.get("duration"):
            duration = data.get("duration")
        else:
            duration = 300
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                if data.get("task_type") == "process" or data.get("task_type") == "java":
                    sql = f"""INSERT INTO `tasks` (`task_name`,`task_type`, `creator`, `status`, `create_time`, `duration`,`node`,`runtimes`,`command`,`pid`)
                                    VALUES ( (%s), (%s), (%s), 'prepare', NOW(), (%s), (%s), 0, (%s), (%s))"""
                    cursor.execute(sql, (
                    data.get("task_name"), data.get("task_type"), data.get("creator"), f"{duration}",
                    f"{data.get('node')}", f"{data.get('command')}", f"{data.get('pid')}"))
                    conn.commit()
                else:
                    sql = f"""INSERT INTO `tasks` (`task_name`,`task_type`, `creator`, `status`, `create_time`, `duration`,`node`,`runtimes`)
                        VALUES ( (%s), (%s), (%s), 'prepare', NOW(), (%s), (%s), 0)"""
                    cursor.execute(sql, (
                    data.get("task_name"), data.get("task_type"), data.get("creator"), f"{duration}",
                    f"{data.get('node')}"))
                    conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        app_logger.error(data)
        return {"error": f"{e}"}
    return {"success": "success"}


def task_history_insert_db(task_name, task_type):
    """
    插入任务数据
    :param task_name: 任务名称
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"任务信息插入历史数据库")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql2 = f"""CREATE TABLE  IF NOT EXISTS  tasks_history (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            task_name VARCHAR(255),
                            task_type VARCHAR(255),
                            creator VARCHAR(255),
                            status VARCHAR(255),
                            create_time DATETIME,
                            start_time DATETIME,
                            duration VARCHAR(255),
                            node VARCHAR(255),
                            runtimes VARCHAR(255),
                            optimization_suggestion TEXT,
                            command VARCHAR(255),
                            pid VARCHAR(255)
                        );"""
                cursor.execute(sql2)
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}
    try:
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""SELECT `task_name`, `task_type`,`creator`, `status`, `create_time`,`duration`, `node`, `runtimes` ,`command`,`pid`
                        from `tasks` WHERE `task_name` = (%s) AND task_type = (%s)"""
                cursor.execute(sql, (task_name, task_type))
                results = cursor.fetchone()
                sql2 = f"""INSERT INTO `tasks_history` (`task_name`, `task_type`,`creator`,`status`, `create_time`, `start_time`,
                                        `duration`, `node`, `runtimes`,`command`,`pid`)
                        VALUES ( (%s), (%s), (%s),(%s), (%s),NOW(), (%s),(%s),(%s),(%s),(%s))"""
                cursor.execute(sql2, (
                    f"{results[0]}", f"{results[1]}", f"{results[2]}", f"{results[3]}", f"{results[4]}", f"{results[5]}",
                    f"{results[6]}", f"{results[7]}", f"{results[8]}", f"{results[9]}"))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}
    return {"success": "success"}


def task_select_db(task_name, task_type):
    """
    查询任务信息
    :param task_name: 任务名
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"查询{task_name}任务信息")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"SELECT `task_name`,`task_type`, `duration`,`node`, `pid`, `creator` from `tasks` WHERE task_name = (%s) AND task_type = (%s)"
                cursor.execute(sql, (task_name, task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        if results[4]:
            pid = ast.literal_eval(results[4])
        else:
            pid = results[4]
        return_result = {'task_name': results[0], 'task_type': results[1], 'duration': results[2], 'node': results[3],
                         'pid': pid, 'creator': results[5]}
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def task_history_select_db(task_name, task_type):
    """
    查询任务信息
    :param task_name: 任务名
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"查询{task_name}任务历史信息")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""SELECT `task_name`, `task_type`, `creator`,`create_time`, `start_time`, 
                `status`, `node`,  `runtimes`,`pid` from `tasks_history` 
                WHERE task_name = (%s) and `status` != 'deleted' and `task_type` = (%s) order by `id` desc
                                        """
                cursor.execute(sql, (task_name, task_type))
                results = cursor.fetchall()
        app_logger.debug(results)
        return_results = []
        if results:
            for result in results:
                return_results.append(
                    {"runtimes": f"{result[7]}", "task_name": f"{result[0]}", "task_type": f"{result[1]}",
                     "creator": f"{result[2]}", "start_time": f"{result[4].strftime('%m-%d %H:%M')}", "status": f"{result[5]}",
                     "node": f"{result[6]}", "pid": f"{result[8]}", })
            return return_results
        else:
            return return_results
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def task_history_select_runtimes_db(task_name, runtimes, task_type):
    """
    查询任务信息
    :param runtimes: 运行次数
    :param task_name: 任务名
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"查询{task_name}任务历史运行次数")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""SELECT `task_name`, `task_type`, `create_time`, `start_time`,
                                    `duration`, `node`, `runtimes`, `pid` from `tasks_history` 
                        WHERE task_name = (%s) AND runtimes = (%s) AND task_type = (%s)
                                    """
                cursor.execute(sql, (task_name, runtimes, task_type))
                result = cursor.fetchone()
                app_logger.debug(result)
        if result:
            results_data = {"runtimes": f"{result[6]}", "task_name": f"{result[0]}", "task_type": f"{result[1]}",
                            "create_time": f"{result[2]}", "start_time": f"{result[3]}", "node": f"{result[5]}",
                            "pid": f"{result[7]}", }
        else:
            return {"error": "任务获取失败"}
        return results_data
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def task_select_runtimes_db(task_name, task_type):
    """
    查询任务信息
    :param task_name: 任务名
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"查询{task_name}任务运行次数")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"SELECT `runtimes` from `tasks` WHERE task_name = (%s) AND task_type = (%s)"
                cursor.execute(sql, (f"{task_name}", f"{task_type}"))
                results = cursor.fetchone()
            if results:
                return_results = results[0]
            else:
                return_results = 0
            app_logger.debug(results)
        return return_results
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def task_select_all_db():
    """
    查询所有任务信息
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"查询所有任务信息")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""SELECT `id`, `task_name`, `task_type`, `creator`, `create_time`,
                                    `duration`, `node`, `status` from `tasks`"""
                cursor.execute(sql)
                results = cursor.fetchall()
                app_logger.debug(results)
        tmp = []
        for jmx_list in results:
            tmp.append({'id': f"{jmx_list[0]}", 'task_name': f"{jmx_list[1]}", 'task_type': f"{jmx_list[2]}",
                        'creator': f"{jmx_list[3]}", 'create_time': f"{jmx_list[4].strftime('%Y-%m-%d')}", 'duration': f"{jmx_list[5]}",
                        'node': f"{jmx_list[6]}", 'status': f"{jmx_list[7]}", })
        return tmp
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def task_select_all_name_db(task_type):
    """
    查询所有任务信息
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"查询所有任务名")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""SELECT `task_name` from `tasks` where task_type = '{task_type}'"""
                cursor.execute(sql)
                results = cursor.fetchall()
        app_logger.debug(results)
        tmp = []
        for jmx_list in results:
            tmp.append(f"{jmx_list[0]}")
        return tmp
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def task_update_db(data):
    """
    更新任务信息
    :param data: 任务数据
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"更新任务信息{data}")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                if data.get("task_type") == "process" or data.get("task_type") == "java":
                    sql = """ UPDATE `tasks` 
                        set `duration`= (%s), `node`= (%s), `command` = (%s),`pid` = (%s)
                        WHERE `task_name` = (%s) AND `task_type`= (%s)
                        """
                    app_logger.debug(sql)
                    if data.get("duration"):
                        duration = data.get("duration")
                    else:
                        duration = 300
                    cursor.execute(sql, (
                        f"{duration}", f"{data.get('node')}", f"{data.get('command')}", f"{data.get('pid')}",
                        data["task_name"], data.get("task_type")))
                else:
                    sql = """ UPDATE `tasks` 
                                    set `duration`= (%s), `node`= (%s)
                                    WHERE `task_name` = (%s) AND `task_type`= (%s)
                                    """
                    app_logger.debug(sql)
                    if data.get("duration"):
                        duration = data.get("duration")
                    else:
                        duration = 300
                    cursor.execute(sql,
                                   (f"{duration}", f"{data.get('node')}", data["task_name"], data.get("task_type")))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}
    return {"success": "success"}


def task_delete_db(task_name, task_type):
    """
    删除任务数据库信息
    :param task_name: 任务名称
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"删除任务{task_name}")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" DELETE FROM `tasks` 
                    where `task_name` = (%s) AND `task_type` = (%s)
                    """
                cursor.execute(sql, (f"{task_name}", task_type))
                sql2 = f""" DELETE FROM `tasks_history` 
                        where `task_name` = (%s) AND `task_type` = (%s)
                        """
                cursor.execute(sql2, (f"{task_name}", task_type))
                sql3 = f""" DELETE FROM `results` 
                        where `task_name` = (%s) AND `task_type` = (%s)
                        """
                cursor.execute(sql3, (f"{task_name}", task_type))
                if task_type == "system":
                    sql4 = f""" DELETE FROM `node_data` 
                            where `task_name` = (%s) 
                            """
                    cursor.execute(sql4, (f"{task_name}",))
                    sql5 = f""" DELETE FROM `perf` 
                            where `task_name` = (%s)
                            """
                    cursor.execute(sql5, (f"{task_name}",))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}
    return {"success": "success"}


def task_get_status(task_name, task_type):
    """
    获取数据库中任务任务的状态
    :param task_name: 任务名
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}状态")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `status` FROM `tasks` 
                    where `task_name` = (%s) AND `task_type` = (%s)
                    """
                app_logger.debug(sql)
                cursor.execute(sql, (f"{task_name}", task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        return {"success": results[0]}
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_get_history_status(task_name, runtimes, task_type):
    """
    获取数据库中任务任务的状态
    :param task_name: 任务名
    :param runtimes: 任务运行次数
    :return: 成功返回任务信息，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}历史状态")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `status` FROM `tasks_history` 
                    where `task_name` = (%s) AND `runtimes` = (%s) AND `task_type` = (%s)
                    """
                app_logger.debug(sql)
                cursor.execute(sql, (f"{task_name}", f"{runtimes}", f"{task_type}"))
                results = cursor.fetchone()
        app_logger.debug(results)
        if results:
            return {"success": results[0]}
        else:
            return {"error": f"未查到任务{task_name}的第{runtimes}次执行"}
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_update_status(task_name, status, task_type):
    """
    更新任务任务的状态
    :param task_name: 任务名
    :param status: 任务状态，一般为running、prepare、completed
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"更新任务{task_name}状态{status}")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = """ UPDATE `tasks` 
                    set `status` = (%s)
                    where `task_name` = (%s) AND `task_type` = (%s)
                    """
                cursor.execute(sql, (f"{status}", f"{task_name}", task_type))
                conn.commit()
                sql2 = """ UPDATE `tasks_history` 
                        set `status` = (%s)
                        where `task_name` = (%s) AND `task_type` = (%s) AND `runtimes` = (SELECT runtimes FROM tasks WHERE `task_name` = (%s) AND `task_type` = (%s))
                        """
                cursor.execute(sql2, (f"{status}", f"{task_name}", task_type, f"{task_name}", task_type))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return e
    return 1


def task_update_history_status(task_name, number, status, task_type):
    """
    更新任务历史的状态
    :param task_name: 任务名
    :param number: 执行次数
    :param status: 任务状态，一般为running、prepare、completed
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"更新任务{task_name}状态{status}")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = """ UPDATE `tasks_history` 
                    set `status` = (%s)
                    where `task_name` = (%s) and `runtimes` = (%s) and `task_type` = (%s)
                    """
                cursor.execute(sql, (f"{status}", f"{task_name}", f"{number}", task_type))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}
    return {"success": "success"}


def task_get_runtimes(task_name, task_type):
    """
    查询任务运行次数，用于结果的保存
    :param task_name: 任务名
    :return: 成功返回{'success': '次数'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}的运行次数")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `runtimes` FROM `tasks` 
                        where `task_name` = (%s) and `task_type` = (%s)
                        """
                cursor.execute(sql, (f"{task_name}", task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        return results[0]
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_update_runtimes(task_name, task_type):
    """
    更新任务的运行次数，任务运行一次会+1
    :param task_name: 任务名
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"更新任务{task_name}的运行次数")

        runtimes = task_get_runtimes(task_name, task_type)
        try:
            if type(runtimes) is dict:
                return runtimes
        except Exception as e:
            app_logger.error(e)
        runtimes = int(runtimes)
        if runtimes == 0:
            runtimes = 1
        else:
            runtimes = runtimes + 1
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" UPDATE `tasks` SET `runtimes` = (%s) 
                        where `task_name` = (%s) and  `task_type` = (%s)
                        """
                app_logger.debug(sql)
                cursor.execute(sql, (f"{runtimes}", f"{task_name}", task_type))
                conn.commit()
        return {"success": "success"}
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_get_start_time(task_name, task_type):
    """
    查询任务运行次数，用于结果的保存
    :param task_name: 任务名
    :return: 成功返回{'success': '次数'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}的运行时间")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `start_time` FROM `tasks` 
                        where `task_name` = (%s) and  task_type = (%s)
                        """
                cursor.execute(sql, (f"{task_name}", task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        start_time = results[0]
        start_time_tmp = start_time.strftime("%Y-%m-%d %H:%M:%S")
        return start_time_tmp
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_update_start_time(task_name, task_type):
    """
    更新任务的运行次数，任务运行一次会+1
    :param task_name: 任务名
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"更新任务{task_name}的运行时间")

        runtimes = task_get_runtimes(task_name=task_name, task_type=task_type)
        try:
            if type(runtimes) is dict:
                return runtimes
        except Exception as e:
            traceback.print_exc()
            app_logger.error(e)
        runtimes = int(runtimes)
        if runtimes == 0:
            runtimes = 1
        else:
            runtimes = runtimes + 1
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" UPDATE `tasks` SET `start_time` = NOW()
                        where `task_name` = (%s) and task_type = (%s)
                        """
                app_logger.debug(sql)
                cursor.execute(sql, (f"{task_name}", task_type))
                conn.commit()
        return {"success": "success"}
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_get_pid(task_name, task_type):
    """
    查询任务运行次数，用于结果的保存
    :param task_name: 任务名
    :return: 成功返回{'success': '次数'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}类型")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `pid` FROM `tasks` 
                        where `task_name` = (%s) and task_type = (%s)
                        """
                cursor.execute(sql, (task_name, task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        return eval(results[0])
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_get_command(task_name, task_type):
    """
    查询任务运行次数，用于结果的保存
    :param task_name: 任务名
    :return: 成功返回{'success': '次数'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}类型")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `command` FROM `tasks` 
                        where `task_name` = (%s) and task_type =(%s)
                        """
                cursor.execute(sql, (task_name, task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        return results[0]
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_get_node(task_name, task_type):
    """
    查询任务运行次数，用于结果的保存
    :param task_name: 任务名
    :return: 成功返回{'success': '次数'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}的运行节点")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `node` FROM `tasks` 
                        where `task_name` = (%s) and task_type = (%s)
                        """
                cursor.execute(sql, (task_name, task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        return results[0]
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def task_get_duration(task_name, task_type):
    """
    查询任务运行次数，用于结果的保存
    :param task_name: 任务名
    :return: 成功返回{'success': '次数'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"获取任务{task_name}的运行节点")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f""" SELECT `duration` FROM `tasks` 
                        where `task_name` = (%s) and task_type =(%s)
                        """
                cursor.execute(sql, (task_name, task_type))
                results = cursor.fetchone()
        app_logger.debug(results)
        if results:
            duration = int(results[0])
        else:
            duration = 300
        return duration
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return 300


def result_insert_db(data):
    """
    插入任务信息
    :param data: 任务信息
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"任务信息结果数据插入数据库：{data}")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""CREATE TABLE IF NOT EXISTS  `results` (
                              `id` int(11) NOT NULL AUTO_INCREMENT,
                              `task_name` varchar(255) NOT NULL,
                              `task_type` varchar(255) NOT NULL DEFAULT 'system',
                              `runtimes` varchar(255) NOT NULL,
                              `node` text NOT NULL,
                              `pid` text,
                              `result` longtext,
                              `result_data` longtext,
                              PRIMARY KEY (`id`)
                            ) ENGINE=InnoDB DEFAULT CHARSET=utf8;;"""
                cursor.execute(sql)
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}
    try:
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""INSERT INTO `results` (`task_name`,`task_type`,`runtimes`, `node`, `result`,`result_data`)
                    VALUES ( (%s),(%s), (%s), (%s),  (%s), (%s))"""
                cursor.execute(sql, (
                    data.get("task_name"), data.get("task_type"), f"{data.get('runtimes')}", data.get("node"),
                    f"{data.get('result')}", f"{data.get('result_data')}"))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        app_logger.error(data)
        return {"error": f"{e}"}
    return {"success": "success"}


def result_insert_porcess_db(data):
    """
    插入任务信息
    :param data: 任务信息
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"任务信息结果数据插入数据库：{data}")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""CREATE TABLE IF NOT EXISTS  `results` (
                                      `id` int(11) NOT NULL AUTO_INCREMENT,
                                      `task_name` varchar(255) NOT NULL,
                                      `task_type` varchar(255) NOT NULL DEFAULT 'system',
                                      `runtimes` varchar(255) NOT NULL,
                                      `node` text NOT NULL,
                                      `pid` text,
                                      `result` longtext,
                                      `result_data` longtext,
                                      PRIMARY KEY (`id`)
                                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8;;"""
                cursor.execute(sql)
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}
    try:
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""INSERT INTO `results` (`task_name`,`task_type`,`runtimes`, `node`,`pid`, `result`,`result_data`)
                    VALUES ( (%s),(%s), (%s), (%s),(%s),  (%s), (%s))"""
                cursor.execute(sql, (
                    data.get("task_name"), data.get("task_type"), f"{data.get('runtimes')}", data.get("node"),
                    data.get("pid"), f"{data.get('result')}", f"{data.get('result_data')}"))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        app_logger.error(data)
        return {"error": f"{e}"}
    return {"success": "success"}


def result_select_db(task_name, runtimes, node, task_type):
    """
    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        app_logger.debug(f"查询{task_name}任务结果信息")

        if task_type == "process" or task_type == "java":
            sql = f"SELECT `result` from `results` WHERE task_name = (%s) AND runtimes = (%s) AND pid = (%s) AND task_type = (%s)"
            with pymysql.connect(**db_config_pymysql) as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", task_type))
                    results = cursor.fetchone()
            all_result = task_history_select_db(task_name, task_type)
            for i in all_result:
                if i.get("runtimes") == runtimes:
                    all_pid = i.get("pid")
                    all_node = i.get("node")
            app_logger.debug(results)
            if results:
                result = results[0]
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'pid': node,
                                 'result': ast.literal_eval(result), "all_pid": all_pid, "node": all_node}
            else:
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'pid': node, 'result': {},
                                 "all_pid": all_pid, "node": all_node}
            return return_result
        else:
            sql = f"SELECT `result` from `results` WHERE task_name = (%s) AND runtimes = (%s) AND node = (%s) and task_type = (%s)"
            with pymysql.connect(**db_config_pymysql) as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", task_type))
                    results = cursor.fetchone()
            app_logger.debug(results)
            if results:
                result = results[0]
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node,
                                 'result': ast.literal_eval(result)}
            else:
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': {}}
            return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': {}}
        return return_result


def data_select_db(task_name, runtimes, node, task_type):
    """
    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        app_logger.debug(f"查询{task_name}任务结果信息")
        if task_type == "process" or task_type == "java":
            sql = f"SELECT `result_data` from `results` WHERE task_name = (%s) AND runtimes = (%s) AND pid = (%s) AND task_type = (%s)"
            with pymysql.connect(**db_config_pymysql) as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", task_type))
                    results = cursor.fetchone()
                    app_logger.debug(results)
            if results:
                result = results[0]
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'pid': node,
                                 'result': ast.literal_eval(result)}
            else:
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'pid': node, 'result': {}}
            return return_result
        else:
            sql = f"SELECT `result_data` from `results` WHERE task_name = (%s) AND runtimes = (%s) AND node = (%s) AND task_type = (%s)"
            with pymysql.connect(**db_config_pymysql) as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", task_type))
                    results = cursor.fetchone()
                    app_logger.debug(results)
            if results:
                result = results[0]
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node,
                                 'result': ast.literal_eval(result)}
            else:
                return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': {}}
            return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': {}}
        return return_result


def data_select_db_format(task_name, runtimes, node, task_type):
    """
    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        app_logger.debug(f"查询{task_name}任务结果信息")
        if task_type == "process" or task_type == "java":
            sql = f"SELECT `result_data` from `results` WHERE task_name = (%s) AND runtimes = (%s) AND pid = (%s) AND task_type = (%s)"
            with pymysql.connect(**db_config_pymysql) as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", task_type))
                    results = cursor.fetchone()
                    app_logger.debug(results)
            result = results[0]
            result_tmp = ast.literal_eval(result)
            return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': result_tmp}
            return return_result
        else:
            sql = f"SELECT `result_data` from `results` WHERE task_name = (%s) AND runtimes = (%s) AND node = (%s) AND task_type = (%s)"
            with pymysql.connect(**db_config_pymysql) as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", task_type))
                    results = cursor.fetchone()
                    app_logger.debug(results)
            result = results[0]
            result_tmp = ast.literal_eval(result)
            result_info = {}
            for i in result_tmp:
                info_farmat = {}
                result_one = result_tmp[f"{i}"]
                class_cpu = []
                for one_info in result_one:
                    if one_info['分类'] not in class_cpu:
                        class_cpu.append(one_info['分类'])
                        info_farmat[f"{one_info['分类']}"] = []
                        category = one_info["分类"]
                        del one_info["分类"]
                        info_farmat[f"{category}"].append(one_info)
                    else:
                        category = one_info["分类"]
                        del one_info["分类"]
                        info_farmat[f"{category}"].append(one_info)
                result_info[f"{i}"] = info_farmat
            return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': result_info}
            return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': {}}
        return return_result


def source_data_select_db(task_name, runtimes, node):
    """
    :param task_name:
    :param runtimes:
    :param node:
    :return:
    """
    try:
        app_logger.debug(f"查询{task_name}任务结果信息")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"SELECT `data` from `node_data` WHERE task_name = (%s) AND runtimes = (%s) AND node = (%s) AND type = (%s)"
                cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", "CPU"))
                result1 = cursor.fetchone()
                cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", "内存"))
                result2 = cursor.fetchone()
                cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", "网络"))
                result3 = cursor.fetchone()
                cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", "存储"))
                result4 = cursor.fetchone()
                cursor.execute(sql, (task_name, f"{runtimes}", f"{node}", "OS配置"))
                result5 = cursor.fetchone()
                results = {"CPU": ast.literal_eval(result1[0]), "内存": ast.literal_eval(result2[0]),
                           "网络": ast.literal_eval(result3[0]), "存储": ast.literal_eval(result4[0]),
                           "OS配置": ast.literal_eval(result5[0]), }
            app_logger.debug(results)
        return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node,
                         'result': ast.literal_eval(f"{results}")}
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"data_select_db: {str(e)}")
        return_result = {'task_name': task_name, 'runtimes': runtimes, 'node': node, 'result': {}}
        return return_result


def perf_run(data):
    """
    插入任务信息
    :param data: 任务信息
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"运行perf")
        url = f"http://{data.get('node')}:8000/analyse/perf/{data.get('task_name')}/{data.get('runtimes')}/{data.get('duration')}"
        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            result = response.json()
            app_logger.debug(result)
        else:
            url2 = f"http://{data.get('node')}:8000/analyse/perf/{data.get('task_name')}/{data.get('runtimes')}"
            response = requests.get(url2, timeout=10, headers={'Content-Type': 'application/json'})
            result = response.json()
            app_logger.debug(result)
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}
    return {"success": "success"}


def perf_insert_db(data):
    """
    插入任务信息
    :param data: 任务信息
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        app_logger.debug(f"perf数据插入数据库")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""CREATE TABLE  IF NOT EXISTS  perf (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            task_name VARCHAR(255),
                            runtimes VARCHAR(255),
                            node VARCHAR(255),
                            result TEXT
                        );"""
                cursor.execute(sql)
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}
    try:
        perf_save_data(data)
        url = f"http://{data.get('node')}:8000/analyse/top10/{data.get('task_name')}/{data.get('runtimes')}"
        response = requests.get(url, timeout=120, headers={'Content-Type': 'application/json'})
        result = response.json()
        result_tmp = []
        for i in result:
            one_tmp = {"CPU使用百分比": i.get("%CPU"), "执行命令": i.get("Command"), "函数名": i.get("函数名"),
                       "分类": i.get("分类"), "模块": i.get("模块"), }
            result_tmp.append(one_tmp)
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"""INSERT INTO `perf` (`task_name`,`runtimes`, `node`, `result`)
                    VALUES ( (%s), (%s), (%s),  (%s))"""
                cursor.execute(sql, (data.get("task_name"), f"{data.get('runtimes')}", data.get("node"), f"{result_tmp}"))
                conn.commit()
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        app_logger.error(data)
        return {"error": f"{e}"}
    return {"success": "success"}


def perf_select_db(task_name, runtimes, node):
    """
    从数据库中查询性能测试数据
    :param task_name: 任务名称，用于标识特定的性能测试任务
    :param runtimes: 运行次数，表示该任务执行的特定次数
    :param node: 节点信息，指明执行任务的特定环境或节点
    :return: 返回查询到的性能测试结果数据，如果发生错误则返回包含错误信息的字典
    """
    try:
        app_logger.debug(f"查询{task_name}perf数据")
        with pymysql.connect(**db_config_pymysql) as conn:
            with conn.cursor() as cursor:
                sql = f"SELECT `result` from `perf` WHERE task_name = (%s) AND runtimes = (%s) AND node = (%s)"
                cursor.execute(sql, (f"{task_name}", f"{runtimes}", f"{node}"))
                results = cursor.fetchone()
                app_logger.debug(results)
        result = results[0]
        return_result = ast.literal_eval(result)
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
        return []
