import configparser
import logging
import os
from logging.handlers import TimedRotatingFileHandler


def setup_logger(name, log_file):
    """
    设置并返回一个日志记录器。
    
    参数:
    - name: 日志记录器的名称。
    - log_file: 日志文件的路径。
    
    返回:
    - 一个配置好的日志记录器。
    
    说明:
    本函数通过读取配置文件来获取日志级别，并设置日志格式和文件处理器，
    然后将这些配置应用到日志记录器上，最后返回该记录器实例。
    """
    # 读取配置文件
    config = configparser.ConfigParser()
    config.read(f'./config/app.ini', encoding='utf-8')
    # 从配置文件中获取日志级别
    log_level = config.get('analyse', 'log_level')
    # 设置日志格式
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(funcName)s - %(message)s')
    # 创建文件处理器
    handler = TimedRotatingFileHandler(log_file, encoding='utf-8', when='midnight', interval=1, backupCount=30)
    # 将格式器设置到处理器上
    handler.setFormatter(formatter)
    # 创建日志记录器
    logger = logging.getLogger(name)
    # 将日志级别设置为配置文件中定义的级别
    logger.setLevel(log_level)

    # 将文件处理器添加到记录器上
    logger.addHandler(handler)
    # 返回配置好的日志记录器
    return logger


# # 使用示例
# app_logger = setup_logger("myapp", "app.log")
#
# # 记录日志
# app_logger.info("This is an info message")
# app_logger.error("This is an error message")

# app_logger = setup_logger("execute_command", "./logs/app.log")
app_logger = setup_logger("read_app_config", "./logs/app.log")


def read_app_config():
    """
    读取应用程序配置信息。

    本函数从配置文件 'config/app.ini' 中读取应用程序的配置信息，
    主要包括主机地址和端口号。如果配置文件中没有相应的选项，
    则使用默认值。

    Returns:
        dict: 包含 'host' 和 'port' 的配置字典。
    """
    # 创建配置解析器
    config = configparser.ConfigParser()
    # 读取配置文件
    config.read('./config/app.ini', encoding='utf-8')
    # 从配置文件中获取 'analyse' 部分的 'host' 选项，如果不存在则使用默认值
    try:
        host_config = config.get('analyse', 'host')
    except configparser.NoOptionError:
        host_config = "0.0.0.0"  # 使用默认值
    # 从配置文件中获取 'analyse' 部分的 'port' 选项，如果不存在则使用默认值
    try:
        port_config = int(config.get('analyse', 'port'))
    except configparser.NoOptionError:
        port_config = 5011  # 使用默认值
    # 组装配置信息
    app_config_config = {
        'host': host_config,
        'port': port_config
    }
    # 记录配置信息的日志
    app_logger.info(app_config_config)
    # 返回配置信息
    return app_config_config


def get_app_path():
    """
    获取应用程序配置路径

    通过读取配置文件(app.ini)获取应用程序的安装路径。如果配置文件中没有指定路径，
    则使用当前工作目录作为默认路径。

    Returns:
        str: 应用程序的安装路径
    """
    # 创建配置解析器
    config = configparser.ConfigParser()
    # 读取配置文件
    config.read('./config/app.ini', encoding='utf-8')
    # 尝试从配置文件中获取应用程序路径
    try:
        app_path = config.get('analyse', 'path')
    except configparser.NoOptionError as e:
        # 如果配置文件中没有指定路径，记录警告并使用当前工作目录作为默认路径
        app_logger.warning(e)
        app_path = os.getcwd()
        app_logger.warning(f"未指定安装路径（下载功能接口需要指定安装路径)，使用默认路径:{app_path}")
    # 返回应用程序路径
    return app_path


# 获取数据库配置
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
    # 创建配置解析器
    config = configparser.ConfigParser()
    config.read(filename)

    # 获取数据库连接信息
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
    # 创建配置解析器
    config = configparser.ConfigParser()
    config.read(filename)

    # 获取数据库连接信息
    db_config = {}
    if config.has_section(section):
        items = config.items(section)
        for item in items:
            db_config[item[0]] = item[1]
    else:
        raise Exception(f"Section {section} not found in the {filename} file.")
    return db_config
