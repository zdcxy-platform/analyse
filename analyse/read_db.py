import pymysql

from task.logmanage import setup_logger, read_db_config

app_logger = setup_logger("read_analyse_db", "./logs/app.log")


def read_analyse_db(module):
    """

    :return:
    """

    try:
        app_logger.debug(f"read_analyse_db")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()
        sql = f"""SELECT `module`, `category`, `metric_name`, `metric_description`,`comparison_value`, `matching_rule`,
                    `optimization_suggestion`, `optimization_measure`
                    from `metrics`
                    WHERE `module` = (%s)
                                """
        cursor.execute(sql, (module,))
        results = cursor.fetchall()
        app_logger.debug(results)
        cursor.close()
        conn.close()
        results_data = {}
        for result in results:
            results_data[f'{result[2]}'] = {
                "模块": f"{result[0]}",
                "分类": f"{result[1]}",
                "指标": f"{result[2]}",
                "指标描述": f"{result[3]}",
                "对比值": f"{result[4]}",
                "对比规则": f"{result[5]}",
                "优化建议": f"{result[6]}",
                # "优化措施": f"{result[7]}",
            }

        return results_data

    except Exception as e:
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"read_analyse_db: {str(e)}")
        return {"error": f"{e}"}


def read_process_analyse_db():
    """

    :return:
    """

    try:
        app_logger.debug(f"read_process_analyse_db")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()
        sql = f"""SELECT `module`, `category`, `metric_name`, `metric_description`,`comparison_value`, `matching_rule`,
                    `optimization_suggestion`, `optimization_measure`
                    from `metrics_process`
                                """
        cursor.execute(sql)
        results = cursor.fetchall()
        app_logger.debug(results)
        cursor.close()
        conn.close()
        results_data = {}
        for result in results:
            results_data[f'{result[2]}'] = {
                "模块": f"{result[0]}",
                "分类": f"{result[1]}",
                "指标": f"{result[2]}",
                "指标描述": f"{result[3]}",
                "对比值": f"{result[4]}",
                "对比规则": f"{result[5]}",
                "优化建议": f"{result[6]}",
                # "优化措施": f"{result[7]}",
            }

        return results_data

    except Exception as e:
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"read_analyse_db: {str(e)}")
        return {"error": f"{e}"}




def read_optimization_measure_db(metric_name):
    """

    :return:
    """

    try:
        app_logger.debug(f"read_optimization_measure_db")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()
        sql = f"""SELECT `optimization_measure`,`optimization_suggestion`
                    from `metrics`
                    WHERE `metric_name` = (%s)
                                """
        cursor.execute(sql, (metric_name,))
        result = cursor.fetchone()
        app_logger.debug(result)
        cursor.close()
        conn.close()
        results_data = {
            "优化建议": f"{result[1]}",
            "优化措施": f"{result[0]}"
        }

        return results_data

    except Exception as e:
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"read_optimization_measure_db: {str(e)}")
        return {"error": f"{e}"}




def read_process_optimization_measure_db(metric_name):
    """

    :return:
    """

    try:
        app_logger.debug(f"read_optimization_measure_db")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()
        sql = f"""SELECT `optimization_measure`,`optimization_suggestion`
                    from `metrics_process`
                    WHERE `metric_name` = (%s)
                                """
        cursor.execute(sql, (metric_name,))
        result = cursor.fetchone()
        app_logger.debug(result)
        cursor.close()
        conn.close()
        results_data = {
            "优化建议": f"{result[1]}",
            "优化措施": f"{result[0]}"
        }

        return results_data

    except Exception as e:
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"read_optimization_measure_db: {str(e)}")
        return {"error": f"{e}"}

def node_data_insert_db(node, type, start_time, data, duration, task_name, runtimes):
    """
    插入任务数据
    :param node:
    :param type:
    :param start_time:
    :param data: 任务信息
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """

    # 建表
    try:
        app_logger.debug(f"任务信息插入历史数据库")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']
        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")

        cursor = conn.cursor()
        sql2 = f"""CREATE TABLE IF NOT EXISTS `node_data` (
                      `id` int(11) NOT NULL AUTO_INCREMENT,
                      `node` varchar(255) DEFAULT NULL,
                      `type` varchar(255) DEFAULT NULL,
                      `duration` int(11) DEFAULT NULL,
                      `task_name` varchar(255) DEFAULT NULL,
                      `runtimes` int(11) DEFAULT NULL,
                      `start_time` datetime DEFAULT NULL,
                      `data` text,
                      PRIMARY KEY (`id`),
                      UNIQUE KEY `runtimes_task_name_type_node` (`runtimes`,`task_name`,`type`,`node`)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8;
                    """
        cursor.execute(sql2)
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"任务信息插入历史数据库: {str(e)}")
        return {"error": f"{e}"}
    # 插入数据
    try:
        # print(results)
        sql = f"""INSERT INTO `node_data` (`node`, `type`, `start_time`, `data`, `duration`, `task_name`, `runtimes`)
                VALUES ( (%s), (%s), (%s),(%s), (%s), (%s),(%s))"""
        cursor.execute(sql, (f"{node}", f"{type}", f"{start_time}", f"{data}", f"{duration}", f"{task_name}", f"{runtimes}"))
        conn.commit()
        cursor.close()
    except Exception as e:
        conn.rollback()
        # 确认关闭连接
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"任务信息插入历史数据库:{e}")
        return {"error": f"{e}"}
    conn.close()
    return {"success": "success"}


