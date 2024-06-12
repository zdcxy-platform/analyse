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
        ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        conn = pymysql.connect(host=ip, port=int(port), user=username, password=password, db=database,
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
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def read_optimization_measure_db(metric_name):
    """

    :return:
    """

    try:
        app_logger.debug(f"read_optimization_measure_db")
        db_config = read_db_config()
        ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        conn = pymysql.connect(host=ip, port=int(port), user=username, password=password, db=database,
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
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}


def node_data_insert_db(ip, type, start_time, data):
    """
    插入任务数据
    :param task_name:
    :param data: 任务信息
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """

    # 建表
    try:
        app_logger.debug(f"任务信息插入历史数据库")
        db_config = read_db_config()
        ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']
        conn = pymysql.connect(host=ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")

        cursor = conn.cursor()
        sql2 = f"""CREATE TABLE  IF NOT EXISTS  node_data (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        ip VARCHAR(255),
                        type VARCHAR(255),
                        start_time DATETIME,
                        data TEXT
                    );"""
        cursor.execute(sql2)
    except Exception as e:
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}
    # 插入数据
    try:
        # print(results)
        sql = f"""INSERT INTO `node_data` (`ip`, `type`, `start_time`, `data`)
                VALUES ( (%s), (%s), (%s),(%s))"""
        cursor.execute(sql2, (f"{ip}", f"{type}", f"{start_time}", f"{data}"))
        conn.commit()
        cursor.close()
    except Exception as e:
        conn.rollback()
        # 确认关闭连接
        if 'conn' in locals():
            conn.close()
        app_logger.error(e)
        return {"error": f"{e}"}
    conn.close()
    return {"success": "success"}
