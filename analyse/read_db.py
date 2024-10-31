import pymysql

from task.logmanage import setup_logger, read_db_config

app_logger = setup_logger("read_analyse_db", "./logs/app.log")


def read_analyse_db(module):
    """
    根据模块读取并分析数据库。

    该函数连接到数据库，执行查询以获取特定模块的指标信息，并返回结果的字典。

    参数:
    - module: str，要查询的模块名称。

    返回:
    - dict，包含查询结果的字典，键为指标名称，值为包含指标详情的字典。

    异常处理:
    - 如果发生Exception异常，将记录错误并关闭数据库连接（如果已打开）。
    """
    try:
        # 记录进入函数的日志
        app_logger.debug(f"read_analyse_db")
        # 读取数据库配置
        db_config = read_db_config()
        # 解包数据库配置
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        # 建立数据库连接
        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        # 创建游标
        cursor = conn.cursor()
        # 定义查询SQL
        sql = f"""SELECT `module`, `category`, `metric_name`, `metric_description`,`comparison_value`, `matching_rule`,
                    `optimization_suggestion`, `optimization_measure`
                    from `metrics`
                    WHERE `module` = (%s)
                                """
        # 执行查询
        cursor.execute(sql, (module,))
        # 获取所有查询结果
        results = cursor.fetchall()
        # 记录查询结果的日志
        app_logger.debug(results)
        # 关闭游标和数据库连接
        cursor.close()
        conn.close()
        # 初始化结果数据字典
        results_data = {}
        # 遍历结果集，构建返回数据结构
        for result in results:
            results_data[f'{result[2]}'] = {
                "分类": f"{result[1]}",
                "指标": f"{result[2]}",
                "指标描述": f"{result[3]}",
                "对比值": f"{result[4]}",
                "对比规则": f"{result[5]}",
                "优化建议": f"{result[6]}",
            }

        # 返回结果数据字典
        return results_data

    except Exception as e:
        # 如果发生异常，检查并关闭数据库连接
        if 'conn' in locals():
            conn.close()
        # 记录异常错误
        app_logger.error(f"read_analyse_db: {str(e)}")
        # 返回空列表表示失败
        return []


def read_process_analyse_db():
    """
    从数据库中读取、处理分析数据，并返回结果。
    
    该函数尝试连接到MySQL数据库，执行特定的SQL查询，收集指标信息，
    并将这些信息组织成字典格式返回。如果在过程中遇到任何异常，
    函数将记录错误并返回一个表示错误的字典。
    
    返回:
        - 如果查询成功，返回一个字典，其中键是指标名称，值是包含指标详细信息的字典。
        - 如果发生异常，返回一个包含错误信息的字典。
    """

    try:
        # 调用日志记录器记录函数开始执行
        app_logger.debug(f"read_process_analyse_db")

        # 读取数据库配置信息
        db_config = read_db_config()

        # 从配置中提取数据库连接参数
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        # 使用PyMySQL库连接到MySQL数据库
        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()

        # 构造SQL查询语句，用于从metrics_process表中获取所有指标信息
        sql = f"""SELECT `module`, `category`, `metric_name`, `metric_description`,`comparison_value`, `matching_rule`,
                    `optimization_suggestion`, `optimization_measure`
                    from `metrics_process`
                                """

        # 执行SQL查询
        cursor.execute(sql)

        # 获取所有查询结果
        results = cursor.fetchall()

        # 调用日志记录器记录查询结果
        app_logger.debug(results)

        # 关闭游标和数据库连接
        cursor.close()
        conn.close()

        # 初始化一个字典，用于存储处理后的指标数据
        results_data = {}

        # 遍历所有查询结果，将每个结果组织成字典格式，并添加到results_data中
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

        # 返回处理后的指标数据
        return results_data

    except Exception as e:
        # 如果在执行过程中遇到异常，关闭数据库连接
        if 'conn' in locals():
            conn.close()

        # 记录错误信息到日志
        app_logger.error(f"read_analyse_db: {str(e)}")

        # 返回一个表示错误的字典
        return {"error": f"{e}"}


def read_java_analyse_db():
    """
    从数据库中读取、处理分析数据，并返回结果。

    该函数尝试连接到MySQL数据库，执行特定的SQL查询，收集指标信息，
    并将这些信息组织成字典格式返回。如果在过程中遇到任何异常，
    函数将记录错误并返回一个表示错误的字典。

    返回:
        - 如果查询成功，返回一个字典，其中键是指标名称，值是包含指标详细信息的字典。
        - 如果发生异常，返回一个包含错误信息的字典。
    """

    try:
        # 调用日志记录器记录函数开始执行
        app_logger.debug(f"read_process_analyse_db")

        # 读取数据库配置信息
        db_config = read_db_config()

        # 从配置中提取数据库连接参数
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        # 使用PyMySQL库连接到MySQL数据库
        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()

        # 构造SQL查询语句，用于从metrics_process表中获取所有指标信息
        sql = f"""SELECT `module`, `category`, `metric_name`, `metric_description`,`comparison_value`, `matching_rule`,
                    `optimization_suggestion`, `optimization_measure`
                    from `metrics_java`
                                """

        # 执行SQL查询
        cursor.execute(sql)

        # 获取所有查询结果
        results = cursor.fetchall()

        # 调用日志记录器记录查询结果
        app_logger.debug(results)

        # 关闭游标和数据库连接
        cursor.close()
        conn.close()

        # 初始化一个字典，用于存储处理后的指标数据
        results_data = {}

        # 遍历所有查询结果，将每个结果组织成字典格式，并添加到results_data中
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

        # 返回处理后的指标数据
        return results_data

    except Exception as e:
        # 如果在执行过程中遇到异常，关闭数据库连接
        if 'conn' in locals():
            conn.close()

        # 记录错误信息到日志
        app_logger.error(f"read_analyse_db: {str(e)}")

        # 返回一个表示错误的字典
        return {"error": f"{e}"}




def read_optimization_measure_db(metric_name):
    """
    从数据库中读取指定指标的优化措施和优化建议。

    参数:
    metric_name (str): 指标的名称。

    返回:
    dict: 包含优化建议和优化措施的字典。如果查询失败，返回空字典。
    """
    try:
        # 初始化数据库连接
        app_logger.debug(f"read_optimization_measure_db")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        # 连接到MySQL数据库
        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()
        # 构造SQL查询语句
        sql = f"""SELECT `optimization_measure`,`optimization_suggestion`
                    from `metrics`
                    WHERE `metric_name` = (%s)
                                """
        # 执行SQL查询
        cursor.execute(sql, (metric_name,))
        # 获取查询结果
        result = cursor.fetchone()
        app_logger.debug(result)
        # 关闭游标和数据库连接
        cursor.close()
        conn.close()
        # 构造并返回结果字典
        results_data = {
            "优化建议": f"{result[1]}",
            "优化措施": f"{result[0]}"
        }

        return results_data

    except Exception as e:
        # 在发生异常时关闭数据库连接，并记录错误
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"read_optimization_measure_db: {str(e)}")
        return {}


def read_process_optimization_measure_db(metric_name):
    """
    从数据库中读取特定指标的优化措施和建议。

    根据给定的指标名称，查询数据库中的优化措施和建议。此函数旨在为性能优化提供指导信息。

    参数:
    metric_name (str): 指标名称，用于查询数据库。

    返回:
    dict: 包含优化建议和优化措施的字典。如果查询失败，返回包含错误信息的字典。
    """
    try:
        # 初始化数据库连接
        app_logger.debug(f"read_optimization_measure_db")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        # 建立数据库连接并准备执行查询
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
        # 关闭数据库游标和连接
        cursor.close()
        conn.close()
        # 构建并返回查询结果
        results_data = {
            "优化建议": f"{result[1]}",
            "优化措施": f"{result[0]}"
        }

        return results_data

    except Exception as e:
        # 在发生异常时关闭数据库连接并记录错误
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"read_optimization_measure_db: {str(e)}")
        return {"error": f"{e}"}


def read_java_optimization_measure_db(metric_name):
    """
    从数据库中读取特定指标的优化措施和建议。

    根据给定的指标名称，查询数据库中的优化措施和建议。此函数旨在为性能优化提供指导信息。

    参数:
    metric_name (str): 指标名称，用于查询数据库。

    返回:
    dict: 包含优化建议和优化措施的字典。如果查询失败，返回包含错误信息的字典。
    """
    try:
        # 初始化数据库连接
        app_logger.debug(f"read_optimization_measure_db")
        db_config = read_db_config()
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']

        # 建立数据库连接并准备执行查询
        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")
        cursor = conn.cursor()
        sql = f"""SELECT `optimization_measure`,`optimization_suggestion`
                    from `metrics_java`
                    WHERE `metric_name` = (%s)
                                """
        cursor.execute(sql, (metric_name,))
        result = cursor.fetchone()
        app_logger.debug(result)
        # 关闭数据库游标和连接
        cursor.close()
        conn.close()
        # 构建并返回查询结果
        results_data = {
            "优化建议": f"{result[1]}",
            "优化措施": f"{result[0]}"
        }

        return results_data

    except Exception as e:
        # 在发生异常时关闭数据库连接并记录错误
        if 'conn' in locals():
            conn.close()
        app_logger.error(f"read_optimization_measure_db: {str(e)}")
        return {"error": f"{e}"}


def node_data_insert_db(node, type, start_time, data, duration, task_name, runtimes):
    """
    将节点数据插入数据库。

    参数:
    - node: 节点名称
    - type: 数据类型
    - start_time: 开始时间
    - data: 数据内容
    - duration: 持续时间
    - task_name: 任务名称
    - runtimes: 运行次数

    返回:
    - 字典类型，包含插入结果信息
    """
    try:
        # 初始化日志记录，表明开始插入数据库操作
        app_logger.debug(f"任务信息插入历史数据库")
        # 读取数据库配置信息
        db_config = read_db_config()
        # 从配置中提取数据库连接参数
        mysql_ip = db_config['ip']
        port = db_config['port']
        username = db_config['username']
        password = db_config['password']
        database = db_config['database']
        # 建立数据库连接
        conn = pymysql.connect(host=mysql_ip, port=int(port), user=username, password=password, db=database,
                               charset="utf8mb4")

        # 创建游标对象
        cursor = conn.cursor()
        # 定义建表SQL语句，如果表不存在则创建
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
        # 执行建表SQL语句
        cursor.execute(sql2)
    except Exception as e:
        # 异常处理：关闭数据库连接
        if 'conn' in locals():
            conn.close()
        # 记录错误日志并返回错误信息
        app_logger.error(f"任务信息插入历史数据库: {str(e)}")
        return {"error": f"{e}"}
    # 插入数据
    try:
        # 定义插入数据的SQL语句
        sql = f"""INSERT INTO `node_data` (`node`, `type`, `start_time`, `data`, `duration`, `task_name`, `runtimes`)
                VALUES ( (%s), (%s), (%s),(%s), (%s), (%s),(%s))"""
        # 执行插入操作
        cursor.execute(sql,
                       (f"{node}", f"{type}", f"{start_time}", f"{data}", f"{duration}", f"{task_name}", f"{runtimes}"))
        # 提交事务
        conn.commit()
        # 关闭游标
        cursor.close()
    except Exception as e:
        # 异常处理：回滚事务
        conn.rollback()
        # 确认关闭连接
        if 'conn' in locals():
            conn.close()
        # 记录错误日志并返回错误信息
        app_logger.error(f"任务信息插入历史数据库:{e}")
        return {"error": f"{e}"}
    # 关闭数据库连接
    conn.close()
    # 返回成功信息
    return {"success": "success"}
