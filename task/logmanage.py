import configparser
import logging
import os
import traceback


def setup_logger(name):
    """
    设置并返回一个日志记录器
    :param name: 日志记录器的名称
    :return: 日志记录器
    """
    config = configparser.ConfigParser()
    config_path = './config/app.ini'

    # 检查配置文件是否存在
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件 {config_path} 不存在")

    config.read(config_path, encoding='utf-8')

    # 获取日志相关配置
    try:
        log_level_str = config.get('analyse', 'log_level', fallback='ERROR')
        log_file = config.get('analyse', 'log_file', fallback='./logs/app.log')
    except (configparser.NoSectionError, configparser.NoOptionError) as e:
        raise ValueError(f"配置文件缺少必要字段: {e}")

    # 转换日志级别
    log_level = getattr(logging, log_level_str.upper(), None)
    if not isinstance(log_level, int):
        raise ValueError(f"无效的日志级别: {log_level_str}")

    # 创建日志目录（如果不存在）
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    formatter = logging.Formatter('%(asctime)s - %(process)s - %(name)s - %(levelname)s - %(funcName)s - %(message)s')

    # 初始化 logger
    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    # 避免重复添加 handler
    # 清除已有的 FileHandler
    for h in logger.handlers:
        if isinstance(h, logging.FileHandler):
            logger.removeHandler(h)

    # 添加 FileHandler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # 可选：添加 StreamHandler（用于调试）
    # stream_handler = logging.StreamHandler()
    # stream_handler.setFormatter(formatter)
    # logger.addHandler(stream_handler)
    return logger


#
app_logger = setup_logger("read_app_config")


def read_log_days():
    """
    读取app.ini文件中host和port配置
    :return: 配置信息
    """
    # 配置信息获取
    config = configparser.ConfigParser()
    config.read('./config/app.ini', encoding='utf-8')
    # 从配置文件中获取信息
    try:
        log_days = int(config.get('analyse', 'log_days', fallback=14))
        if log_days <= 0:
            log_days = 14
    except configparser.NoOptionError:
        log_days = 14  # 使用默认值
    return log_days


def read_app_config():
    """
    读取应用程序配置信息。
    本函数从配置文件 'config/app.ini' 中读取应用程序的配置信息，
    主要包括主机地址和端口号。如果配置文件中没有相应的选项，
    则使用默认值。
    Returns:
        dict: 包含 'host' 和 'port' 的配置字典。
    """
    config = configparser.ConfigParser()
    config.read('./config/app.ini', encoding='utf-8')
    try:
        host_config = config.get('analyse', 'host', fallback='0.0.0.0')
        port_config = int(config.get('analyse', 'port', fallback=5014))
        process_num = int(config.get('analyse', 'process_num', fallback=4))
        thread_num = int(config.get('analyse', 'thread_num', fallback=10))
    except Exception:
        host_config = '0.0.0.0'
        port_config = 5014
        process_num = 4
        thread_num = 10

    app_config_config = {'host': host_config, 'port': port_config, 'process_num': process_num, 'thread_num': thread_num}
    app_logger.info(app_config_config)
    return app_config_config


def get_app_path():
    """
    获取应用程序配置路径
    通过读取配置文件(app.ini)获取应用程序的安装路径。如果配置文件中没有指定路径，
    则使用当前工作目录作为默认路径。
    Returns:
        str: 应用程序的安装路径
    """
    config = configparser.ConfigParser()
    config.read('./config/app.ini', encoding='utf-8')
    try:
        app_path = config.get('analyse', 'path', fallback=os.getcwd())
    except configparser.NoOptionError as e:
        traceback.print_exc()
        app_logger.warning(e)
        app_path = os.getcwd()
        app_logger.warning(f"未指定安装路径（下载功能接口需要指定安装路径)，使用默认路径:{app_path}")
    return app_path


def read_db_config(filename='./config/app.ini', section='mysql'):
    """
    读取数据库配置文件并返回数据库连接信息。
    参数:
    - filename: 配置文件路径，默认为'./config/app.ini'
    - section: 配置文件中的数据库部分，默认为'mysql'
    返回:
    - db_config: 数据库连接信息的字典
    异常:
    - 如果配置文件中没有指定的section，抛出Exception
    """
    config = configparser.ConfigParser()
    config.read(filename)
    db_config = {}
    if config.has_section(section):
        items = config.items(section)
        for item in items:
            db_config[item[0]] = item[1]
    else:
        raise Exception(f"Section {section} not found in the {filename} file.")
    return db_config


def read_influxdb2_config(filename='./config/app.ini', section='influxdb2'):
    """
    读取InfluxDB2数据库配置信息。
    本函数从指定的配置文件中读取指定部分的InfluxDB2数据库连接信息，并以字典形式返回这些信息。
    参数:
    - filename: 配置文件路径，默认为'./config/app.ini'。
    - section: 配置文件中的部分（section）名称，默认为'influxdb2'。
    返回:
    - 一个字典，包含读取到的数据库连接信息。
    异常:
    - 如果配置文件中不存在指定的部分（section），将抛出Exception异常。
    """
    config = configparser.ConfigParser()
    config.read(filename)
    db_config = {}
    if config.has_section(section):
        items = config.items(section)
        for item in items:
            db_config[item[0]] = item[1]
    else:
        raise Exception(f"Section {section} not found in the {filename} file.")
    return db_config
