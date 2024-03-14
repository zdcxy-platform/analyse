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
        cursor.execute(sql,(module,))
        results = cursor.fetchall()
        app_logger.debug(results)
        cursor.close()
        conn.close()
        results_data = {}
        for result in results:
            results_data[f'{result[2]}'] = {
                "module": f"{result[0]}",
                "category": f"{result[1]}",
                "metric_name": f"{result[2]}",
                "metric_description": f"{result[3]}",
                "comparison_value": f"{result[4]}",
                "matching_rule": f"{result[5]}",
                "optimization_suggestion": f"{result[6]}",
                "optimization_measure": f"{result[7]}",
            }


        return results_data

    except Exception as e:
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"An error occurred: {str(e)}")
        return {"error": f"{e}"}
