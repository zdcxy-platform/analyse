import logging
import configparser
import os


def setup_logger(name, log_file):
    """设置并返回一个日志记录器"""
    config = configparser.ConfigParser()
    config.read(f'./config/app.ini', encoding='utf-8')
    # 从配置文件中获取 MySQL 连接信息
    log_level = config.get('analyse', 'log_level')
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(levelname)s - %(message)s')
    handler = logging.FileHandler(log_file, encoding='utf-8')
    handler.setFormatter(formatter)
    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    logger.addHandler(handler)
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
    读取app.ini文件中host和port配置
    :return: 配置信息
    """
    # 配置信息获取
    config = configparser.ConfigParser()
    config.read('./config/app.ini', encoding='utf-8')
    # 从配置文件中获取信息
    try:
        host_config = config.get('analyse', 'host')
    except configparser.NoOptionError:
        host_config = "0.0.0.0"  # 使用默认值
    try:
        port_config = int(config.get('analyse', 'port'))
    except configparser.NoOptionError:
        port_config = 5011  # 使用默认值
    app_config_config = {
        'host': host_config,
        'port': port_config
    }
    app_logger.info(app_config_config)
    return app_config_config


def get_app_path():
    """
    读取app.ini文件中host和port配置
    :return: 配置信息
    """
    # 配置信息获取
    config = configparser.ConfigParser()
    config.read('./config/app.ini', encoding='utf-8')
    # 从配置文件中获取信息
    try:
        app_path = config.get('analyse', 'path')
    except configparser.NoOptionError as e:
        app_logger.warning(e)
        app_path = os.getcwd()
        app_logger.warning(f"未指定安装路径（下载功能接口需要指定安装路径)，使用默认路径:{app_path}")
    return app_path


# 获取数据库配置
def read_db_config(filename='./config/app.ini', section='mysql'):
    """
    读取数据库的配置信息
    :param filename:
    :param section:
    :return:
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
    # print(db_config)
    return db_config


def read_influxdb2_config(filename='./config/app.ini', section='influxdb2'):
    """
    读取数据库的配置信息
    :param filename:
    :param section:
    :return:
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
    # print(db_config)
    return db_config
