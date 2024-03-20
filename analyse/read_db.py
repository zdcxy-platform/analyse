from task.logmanage import setup_logger, read_db_config
import pymysql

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
        print(results)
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
