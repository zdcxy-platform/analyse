import copy

from analyse.read_db import read_analyse_db, read_optimization_measure_db, node_data_insert_db
from analyse.read_influxdb2 import *
from task.logmanage import setup_logger

app_logger = setup_logger("analyse_manager", "./logs/app.log")


def update_dict_cpu(tmp, analyse_data, tele_one):
    """
    更新字典中的值，并根据条件添加百分比符号。
    """
    value = analyse_data.get(tele_one)
    if value is not None:
        if 'usage' in tmp.get('指标'):
            tmp['采集值'] = f"{value}%"
            tmp["对比值"] = f"{tmp.get('对比值')}%"
        else:
            tmp['采集值'] = value
        del tmp["对比值"]
        del tmp["对比规则"]
        del tmp["分类"]
        return tmp
    return

def perform_comparison_cpu(tmp, analyse_data, tele_one):
    """
    根据不同的对比规则执行比较操作。
    """
    comparison_value = tmp.get("对比值")
    if comparison_value is not None:
        try:
            float_comparison_value = float(comparison_value)
            value_to_compare = float(analyse_data.get(tele_one))
            # 大于
            if tmp.get("对比规则") == "大于" and value_to_compare > float_comparison_value:
                return update_dict_cpu(tmp, analyse_data, tele_one)
            # 大于等于
            elif tmp.get("对比规则") == "大于等于" and value_to_compare >= float_comparison_value:
                return update_dict_cpu(tmp, analyse_data, tele_one)
            # 小于
            elif tmp.get("对比规则") == "小于" and value_to_compare < float_comparison_value:
                return update_dict_cpu(tmp, analyse_data, tele_one)
            # 小于等于
            elif tmp.get("对比规则") == "小于等于" and value_to_compare <= float_comparison_value:
                return update_dict_cpu(tmp, analyse_data, tele_one)
            # 等于
            elif tmp.get("对比规则") == "等于" and value_to_compare == float_comparison_value:
                return update_dict_cpu(tmp, analyse_data, tele_one)
            # 不等于
            elif tmp.get("对比规则") == "不等于" and value_to_compare != float_comparison_value:
                return update_dict_cpu(tmp, analyse_data, tele_one)
            # 所有
            elif tmp.get("对比规则") == "所有":
                return update_dict_cpu(tmp, analyse_data, tele_one)
            else:
                # 如果对比规则无效，记录错误
                app_logger.error("无效的对比规则")
                return False
        except ValueError:
            # 如果转换为浮点数失败，记录错误
            app_logger.error("数值转换失败")
    return False



def analyse_cpu(ip, start_time, duration, task_name, runtimes):
    """
    分析指定IP地址的CPU使用情况。

    :param ip: 需要分析的节点IP地址。
    :param start_time: 分析的起始时间。
    :param duration: 分析的时间段长度。
    :param task_name: 任务名称，用于日志记录。
    :param runtimes: 运行次数，本函数中未使用。
    :return: 返回一个列表，包含分析结果，如果无结果或发生错误，则返回空列表。
    """
    try:
        # 记录调试信息，说明开始分析指定IP的CPU使用情况
        app_logger.debug(f"分析节点{ip}CPU，时间为：{start_time}")
        
        # 从分析数据库中读取CPU相关的分析配置
        analyse = read_analyse_db("CPU")
        
        # 从InfluxDB中获取指定时间段的CPU使用信息
        cpu_info = cpu_influxdb2(ip, start_time, duration)
        
        # 将获取到的CPU使用信息赋值给analyse_data，用于后续处理
        analyse_data = cpu_info
        
        # 初始化返回结果的列表
        return_result = []
        
        # 如果获取的CPU使用信息中包含错误，则直接返回空列表
        if analyse_data.get('error'):
            return []
        
        # 遍历获取到的CPU使用信息，进行分析和比较
        for tele_one in analyse_data:
            # 从分析配置中获取当前指标的配置信息
            tmp = analyse.get(tele_one)
            
            # 如果当前指标有配置信息，则进行性能比较
            if (tmp):
                # 对当前指标的CPU使用情况进行分析和比较，返回比较结果
                perform_comparison_cpu_value = perform_comparison_cpu(tmp, analyse_data, tele_one)
                
                # 如果比较结果存在，则将其添加到返回结果列表中
                if perform_comparison_cpu_value:
                    return_result.append(perform_comparison_cpu_value)
        
        # 返回分析结果列表
        return return_result
    except Exception as e:
        # 记录异常信息，并返回空列表
        app_logger.error(e)
        return []


def analyse_cpu_data(ip, start_time, duration, task_name, runtimes):
    """
    分析指定节点的CPU使用数据。

    :param ip: 节点IP地址。
    :param start_time: 数据分析的起始时间。
    :param duration: 数据分析的时间跨度。
    :param task_name: 任务名称。
    :param runtimes: 运行次数。
    :return: 分析后的CPU使用数据列表。
    """
    try:
        # 日志记录分析开始
        app_logger.debug(f"分析节点{ip}CPU，时间为：{start_time}")
        
        # 从数据库中读取分析配置
        analyse = read_analyse_db("CPU")
        # 从InfluxDB中获取指定节点的CPU使用数据
        cpu_info = cpu_influxdb2(ip, start_time, duration)
        analyse_data = cpu_info
        
        # 将分析数据插入到数据库中
        node_data_insert_db(ip, 'CPU', start_time, analyse_data, duration, task_name, runtimes)

        # 初始化存储所有分析数据的列表
        analyse_all_data = []
        # 遍历分析配置
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            tmp_all = {}
            if tmp:
                value = analyse_data.get(tele_one)
                if value is None:
                    # 如果未采集到数据，记录为"未采集"
                    tmp.update({'采集值': "未采集"})
                else:
                    # 如果指标包含"usage"，以百分比形式展示采集值，并处理对比值
                    if 'usage' in tmp.get('指标'):
                        tmp.update({'采集值': f"{value}%"})
                        tmp["对比值"] = f"{tmp.get('对比值')}%"
                    else:
                        # 对于其他指标，直接展示采集值
                        tmp.update({'采集值': value})
                tmp_all = copy.deepcopy(tmp)
                # 删除不需要返回的字段
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data.append(tmp_all)
            else:
                # 如果配置中不存在当前项，处理为"未采集"
                tmp.update({'采集值': "未采集"})
                tmp_all = copy.deepcopy(tmp)
                # 删除不需要返回的字段
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data.append(tmp_all)
        return analyse_all_data
    except Exception as e:
        # 记录异常信息
        app_logger.error(e)
        # 返回空列表
        return []




def update_dict_memory(tmp, analyse_data, tele_one):
    """
    更新字典中的值，并根据条件添加百分比符号。
    """
    value = analyse_data.get(tele_one)
    if value is not None:
        if (tmp.get('指标') == "available_percent") | (tmp.get('指标') == "used_percent") | (
                tmp.get('指标') == "available_percent") | (tmp.get('指标') == "swpcad100") | (
                tmp.get('指标') == "swapused"):
            tmp.update({'采集值': f"{value}%"})
            tmp["对比值"] = f"{tmp.get('对比值')}%"

        elif (tmp.get('指标') == "free") | (tmp.get('指标') == "used") | (
                tmp.get('指标') == "swpcad"):
            tmp.update({'采集值': convert_bytes2(value)})
        else:
            tmp.update({'采集值': value})
        del tmp["对比值"]
        del tmp["对比规则"]
        return tmp
    return

def perform_comparison_memory(tmp, analyse_data, tele_one):
    """
    根据不同的对比规则执行比较操作。
    """
    comparison_value = tmp.get("对比值")
    if comparison_value is not None:
        try:
            float_comparison_value = float(comparison_value)
            value_to_compare = float(analyse_data.get(tele_one))
            # 大于
            if tmp.get("对比规则") == "大于" and value_to_compare > float_comparison_value:
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 大于等于
            elif tmp.get("对比规则") == "大于等于" and value_to_compare >= float_comparison_value:
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 小于
            elif tmp.get("对比规则") == "小于" and value_to_compare < float_comparison_value:
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 小于等于
            elif tmp.get("对比规则") == "小于等于" and value_to_compare <= float_comparison_value:
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 等于
            elif tmp.get("对比规则") == "等于" and value_to_compare == float_comparison_value:
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 不等于
            elif tmp.get("对比规则") == "不等于" and value_to_compare != float_comparison_value:
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 所有
            elif tmp.get("对比规则") == "所有":
                return update_dict_memory(tmp, analyse_data, tele_one)
            else:
                # 如果对比规则无效，记录错误
                app_logger.error("对比规则无效")
                return False
        except ValueError:
            # 如果转换为浮点数失败，记录错误
            app_logger.error("数值转换失败")
    return False


def analyse_memory(ip, start_time, duration, task_name, runtimes):
    """
    分析指定IP地址在指定时间范围内的内存使用情况。

    :param ip: 需要分析内存的节点IP地址。
    :param start_time: 开始分析的时间点。
    :param duration: 分析的时间跨度。
    :param task_name: 任务名称，用于日志记录。
    :param runtimes: 运行次数，目前未使用。
    :return: 返回一个列表，包含内存使用情况的分析结果。
    """
    try:
        # 记录开始分析内存的日志信息。
        app_logger.debug(f"分析节点{ip}内存，时间为：{start_time}")
        # 从分析数据库中读取内存分析配置。
        analyse = read_analyse_db("内存")
        # 从InfluxDB中获取指定IP地址和时间范围内的内存使用信息。
        memory_info = memory_influxdb2(ip, start_time, duration)
        # 将获取到的内存使用信息赋值给analyse_data，用于后续处理。
        analyse_data = memory_info
        # 初始化返回结果的列表。
        return_result = []
        # 如果analyse_data中包含错误信息，则直接返回空列表。
        if analyse_data.get('error'):
            return []
        # 遍历analyse_data中的每个数据点，进行分析和比较。
        for tele_one in analyse_data:
            # 从analyse中获取当前数据点对应的配置信息。
            tmp = analyse.get(tele_one)
            # 如果当前数据点有配置信息，则进行性能比较。
            if (tmp):
                # 对当前数据点的内存使用情况进行性能比较，返回比较结果。
                perform_comparison_memory_value = perform_comparison_memory(tmp, analyse_data, tele_one)
                # 如果比较结果存在，则将其添加到返回结果列表中。
                if perform_comparison_memory_value:
                    return_result.append(perform_comparison_memory_value)
        # 返回所有的分析结果。
        return return_result
    except Exception as e:
        # 如果发生异常，则记录错误日志，并返回空列表。
        app_logger.error(e)
        return []


def analyse_memory_data(ip, start_time, duration, task_name, runtimes):
    """
    分析指定节点的内存数据。

    :param ip: 节点IP地址。
    :param start_time: 数据分析的起始时间。
    :param duration: 数据分析的时间跨度。
    :param task_name: 任务名称。
    :param runtimes: 运行时长。
    :return: 分析后的内存数据列表。
    """
    try:
        # 记录调试信息，说明开始分析指定节点的内存数据
        app_logger.debug(f"分析节点{ip}内存，时间为：{start_time}")
        
        # 从数据库中读取内存分析配置
        analyse = read_analyse_db("内存")
        # 从InfluxDB中获取指定节点的内存信息
        memory_info = memory_influxdb2(ip, start_time, duration)
        # 将获取的内存信息用于后续分析
        analyse_data = memory_info
        
        # 将分析数据插入到数据库中
        node_data_insert_db(ip, '内存', start_time, analyse_data, duration, task_name, runtimes)

        # 初始化用于存储全部分析数据和返回结果的列表
        analyse_all_data = []
        return_result = []
        
        # 遍历分析配置，处理每个指标的数据
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            tmp_all = {}
            if (tmp):
                # 尝试获取指标的实际采集值
                value = analyse_data.get(tele_one)
                # 如果采集值为空，则标记为“未采集”
                if value is None:
                    tmp.update({'采集值': "未采集"})
                else:
                    # 根据指标类型，转换和处理采集值
                    if (tmp.get('指标') == "available_percent") | (tmp.get('指标') == "used_percent") | (
                            tmp.get('指标') == "available_percent") | (tmp.get('指标') == "swpcad100") | (
                            tmp.get('指标') == "swapused"):
                        # 对于百分比类型的指标，转换为百分比格式，并处理对比值
                        tmp.update({'采集值': f"{value}%"})
                        tmp["对比值"] = f"{tmp.get('对比值')}%"
                    elif (tmp.get('指标') == "free") | (tmp.get('指标') == "used") | (tmp.get('指标') == "swpcad"):
                        # 对于字节大小类型的指标，转换为易读格式
                        tmp.update({'采集值': convert_bytes2(value)})
                    else:
                        # 对于其他类型指标，直接使用采集值
                        tmp.update({'采集值': value})
                    # 将处理后的指标数据添加到返回结果列表
                    return_result.append(tmp)

                # 复制当前指标数据，去除对比值和优化建议等信息，用于存储全部分析数据
                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data.append(tmp_all)
        
        # 返回处理后的全部分析数据
        return analyse_all_data
    except Exception as e:
        # 记录错误信息
        app_logger.error(e)
        # 在异常情况下返回空列表
        return []



def convert_bytes(num):
    """
    将字节传输速率转换为可读的格式。

    参数:
    num (float): 字节传输速率。

    返回:
    str: 转换后的速率，格式为“数值 单位/s”，单位包括字节、KB、MB、GB和TB。

    该函数通过循环除以1024，将传输速率从字节逐步转换为更高的单位，直到速率小于1024为止，
    然后返回转换后的速率和单位。这样可以将大字节速率转换为更易读的形式。
    """
    # 将输入的参数转换为浮点数，以进行精确的除法运算
    num = float(num)
    # 遍历预定义的单位列表，依次检查是否需要进行单位转换
    for unit in ['bytes/s', 'KB/s', 'MB/s', 'GB/s', 'TB/s']:
        # 如果当前速率小于1024，说明已经找到合适的单位，停止循环
        if num < 1024.0:
            # 返回当前速率和单位，保留两位小数
            return f"{num:.2f} {unit}"
        # 如果当前速率大于或等于1024，将速率除以1024，准备转换为下一个更高的单位
        num /= 1024.0


def convert_bytes2(num):
    """
    将字节大小转换为更易读的格式。

    参数:
    num (int或float): 字节大小。

    返回:
    str: 格式化后的字节大小字符串，单位为字节、KB、MB、GB或TB。

    该函数通过循环除以1024，将字节大小逐步转换为更高的单位，直到大小小于1024为止。
    这样可以确保大小以最合适的单位表示，便于阅读。
    """
    # 将输入转换为浮点数，以支持小数点后的位数
    num = float(num)
    # 遍历单位列表，从字节到TB
    for unit in ['bytes', 'KB', 'MB', 'GB', 'TB']:
        # 如果当前大小小于1024，则格式化并返回当前大小和单位
        if num < 1024.0:
            return f"{num:.2f} {unit}"
        # 否则，将大小除以1024，准备转换为下一个更高的单位
        num /= 1024.0


def analyse_disk(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    try:
        app_logger.debug(f"分析节点{ip}磁盘，时间为：{start_time}")
        analyse = read_analyse_db("存储")
        analyse_data_all_tmp = disk_influxdb2(ip, start_time, duration)
        analyse_data_all = analyse_data_all_tmp.get('io')
        return_result = []
        if analyse_data_all:
            pass
        else:
            return []
        for tele_one in analyse:
            value = {}
            tmp = {}
            for device_name in analyse_data_all:
                analyse_data = analyse_data_all[f'{device_name}']
                tmp = analyse.get(tele_one)
                # print(analyse_data.get(tele_one))
                if analyse_data.get(tele_one) is None:
                    pass
                else:
                    try:
                        if tmp.get("对比规则") == "大于":
                            if float(analyse_data.get(tele_one)) > float(tmp.get("对比值")):
                                if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})
                        elif tmp.get("对比规则") == "大于等于":

                            if float(analyse_data.get(tele_one)) >= float(tmp.get("对比值")):
                                if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "小于":

                            if float(analyse_data.get(tele_one)) < float(tmp.get("对比值")):
                                if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "小于等于":

                            if float(analyse_data.get(tele_one)) <= float(tmp.get("对比值")):
                                if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "等于":

                            if float(analyse_data.get(tele_one)) == float(tmp.get("对比值")):
                                if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "不等于":

                            if float(analyse_data.get(tele_one)) != float(tmp.get("对比值")):
                                if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "所有":

                            if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):
                                value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                            else:
                                value.update({f"{device_name}": analyse_data.get(tele_one)})
                        else:
                            pass
                    except Exception as e:
                        app_logger.error(e)
            if value:
                if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):
                    tmp["对比值"] = convert_bytes(tmp.get("对比值"))
                tmp.update({'采集值': value})
                del tmp["分类"]
                del tmp["对比值"]
                del tmp["对比规则"]
                return_result.append(tmp)
        # print(return_result)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return []


def analyse_disk_data(ip, start_time, duration, task_name, runtimes):
    try:
    # if True:
        app_logger.debug(f"分析节点{ip}磁盘，时间为：{start_time}")
        analyse = read_analyse_db("存储")
        analyse_data_all_tmp = disk_influxdb2(ip, start_time, duration)
        analyse_data_all_io = analyse_data_all_tmp.get('io')

        analyse_data_all_hard = analyse_data_all_tmp.get('hard')

        analyse_data_all_raid = analyse_data_all_tmp.get('raid')
        analyse_data_all_fs = analyse_data_all_tmp.get('fs')
        # print(analyse_data_all)
        node_data_insert_db(ip, '存储', start_time, analyse_data_all_tmp, duration, task_name, runtimes)

        analyse_all_data_all = []
        if analyse_data_all_tmp:
            pass
        else:
            for tele_one in analyse:
                tmp = analyse.get(tele_one)
                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                tmp_all.update({'采集值': "未采集"})
                analyse_all_data_all.append(tmp_all)
            return analyse_all_data_all
        for tele_one in analyse:

            if analyse.get(tele_one).get('分类') == '设备消耗':
                value = {}
                tmp = {}
                tmp_all = {}
                if analyse_data_all_io:
                    for device_name in analyse_data_all_io:
                        analyse_data = analyse_data_all_io[f'{device_name}']
                        # analyse_data.get(tele_one)
                        tmp = analyse.get(tele_one)
                        # print(tmp)
                        # print(analyse_data)
                        # print(tele_one)
                        if analyse_data.get(tele_one) is None:
                            value.update({f"{device_name}": "未采集"})
                        else:
                            if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):
                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                            else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})
                        tmp_all = copy.deepcopy(tmp)
                        del tmp_all["对比值"]
                        del tmp_all["对比规则"]
                        del tmp_all["优化建议"]
                        tmp_all.update({'采集值': value})
                else:
                    tmp = analyse.get(tele_one)
                    tmp_all = copy.deepcopy(tmp)
                    del tmp_all["对比值"]
                    del tmp_all["对比规则"]
                    del tmp_all["优化建议"]
                    tmp_all.update({'采集值': "未采集"})

                analyse_all_data_all.append(tmp_all)
            elif analyse.get(tele_one).get('分类') == '硬盘信息':
                value = {}
                tmp = {}
                tmp_all = {}
                if analyse_data_all_hard:
                    for device_name in analyse_data_all_hard:
                        analyse_data = analyse_data_all_hard[f'{device_name}']
                        # print(analyse_data)
                        # analyse_data.get(tele_one)
                        tmp = analyse.get(tele_one)
                        # print(tmp)
                        # print(analyse_data.get(tele_one))
                        if analyse_data.get(tele_one) is None:
                            value.update({f"{device_name}": "未采集"})
                        else:
                            value.update({f"{device_name}": analyse_data.get(tele_one)})
                        tmp_all = copy.deepcopy(tmp)
                        del tmp_all["对比值"]
                        del tmp_all["对比规则"]
                        del tmp_all["优化建议"]
                        tmp_all.update({'采集值': value})
                else:
                    tmp = analyse.get(tele_one)
                    tmp_all = copy.deepcopy(tmp)
                    del tmp_all["对比值"]
                    del tmp_all["对比规则"]
                    del tmp_all["优化建议"]
                    tmp_all.update({'采集值': "未采集"})

                analyse_all_data_all.append(tmp_all)
            elif analyse.get(tele_one).get('分类') == 'raid卡信息':
                # print(tele_one)
                if analyse_data_all_raid.get(tele_one) is None:
                    value = "未采集"
                else:
                    value = analyse_data_all_raid.get(tele_one)
                tmp_all = copy.deepcopy(analyse.get(tele_one))
                # print(tmp_all)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                tmp_all.update({'采集值': value})
                analyse_all_data_all.append(tmp_all)
            elif analyse.get(tele_one).get('分类') == '文件系统信息':
                value = {}
                tmp = {}
                tmp_all = {}
                if analyse_data_all_fs:
                    for device_name in analyse_data_all_fs:
                        analyse_data = analyse_data_all_fs[f'{device_name}']
                        # print(analyse_data)
                        # analyse_data.get(tele_one)
                        tmp = analyse.get(tele_one)
                        # print(tmp)
                        # print(analyse_data.get(tele_one))
                        if analyse_data.get(tele_one) is None:
                            value.update({f"{device_name}": "未采集"})
                        else:
                            value.update({f"{device_name}": analyse_data.get(tele_one)})
                        tmp_all = copy.deepcopy(tmp)
                        del tmp_all["对比值"]
                        del tmp_all["对比规则"]
                        del tmp_all["优化建议"]
                        tmp_all.update({'采集值': value})
                else:
                    tmp = analyse.get(tele_one)
                    tmp_all = copy.deepcopy(tmp)
                    del tmp_all["对比值"]
                    del tmp_all["对比规则"]
                    del tmp_all["优化建议"]
                    tmp_all.update({'采集值': "未采集"})
                analyse_all_data_all.append(tmp_all)
        # print(analyse_all_data_all)
        return analyse_all_data_all
    except Exception as e:
        app_logger.error(e)
        return []



def analyse_network(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    try:
        # if True:
        app_logger.debug(f"分析节点{ip}网络，时间为：{start_time}")
        analyse = read_analyse_db("网络")
        # print(analyse)
        analyse_data_all_tmp = network_influxdb2(ip, start_time, duration)
        analyse_data_all = analyse_data_all_tmp.get('io')
        # print(analyse_data_all)
        return_result = []
        if analyse_data_all:
            pass
        else:
            return []
        for tele_one in analyse:
            conture = 0
            value = {}
            for device_name in analyse_data_all:
                if device_name == "all":
                    break
                analyse_data = analyse_data_all[f'{device_name}']

                if (tele_one == "bytes_recv_1") | ((conture == 1) & (tele_one == "bytes_recv")):
                    conture = 1
                    tmp = analyse.get("bytes_recv_1")
                    tele_one = "bytes_recv"
                elif (tele_one == "bytes_sent_1") | ((conture == 1) & (tele_one == "bytes_sent")):
                    conture = 1
                    tmp = analyse.get("bytes_sent_1")
                    tele_one = "bytes_sent"
                else:
                    tmp = analyse.get(tele_one)
                if tmp:
                    try:
                        if tmp.get("对比规则") == "大于":

                            if float(analyse_data.get(tele_one)) > float(tmp.get("对比值")):
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})
                        elif tmp.get("对比规则") == "大于等于":
                            if float(analyse_data.get(tele_one)) >= float(tmp.get("对比值")):
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "小于":
                            if float(analyse_data.get(tele_one)) < float(tmp.get("对比值")):
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "小于等于":
                            if float(analyse_data.get(tele_one)) <= float(tmp.get("对比值")):
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "等于":
                            if float(analyse_data.get(tele_one)) == float(tmp.get("对比值")):
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "不等于":
                            if float(analyse_data.get(tele_one)) != float(tmp.get("对比值")):
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):

                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})

                        elif tmp.get("对比规则") == "所有":
                            if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):

                                value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                            else:
                                value.update({f"{device_name}": analyse_data.get(tele_one)})
                        else:
                            pass
                    except Exception as e:
                        app_logger.error(e)
            if value:
                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
                    tmp["对比值"] = convert_bytes(tmp.get("对比值"))
                tmp.update({'采集值': value})
                del tmp["分类"]
                del tmp["对比值"]
                del tmp["对比规则"]
                return_result.append(tmp)

        return return_result
    except Exception as e:
        app_logger.error(e)
        return []


def analyse_network_data(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    try:
    # if True:
        app_logger.debug(f"分析节点{ip}网络，时间为：{start_time}")
        analyse = read_analyse_db("网络")
        # print(analyse)
        analyse_data_all_tmp = network_influxdb2(ip, start_time, duration)
        analyse_data_all_io = analyse_data_all_tmp.get('io')
        analyse_data_all_hard = analyse_data_all_tmp.get('hard')
        # print(analyse_data_all)
        node_data_insert_db(ip, '网络', start_time, analyse_data_all_tmp, duration, task_name, runtimes)
        analyse_all_data_all = []
        return_result = []
        if analyse_data_all_tmp:
            pass
        else:
            for tele_one in analyse:
                tmp = analyse.get(tele_one)
                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                tmp_all.update({'采集值': "未采集"})
                analyse_all_data_all.append(tmp_all)
            return analyse_all_data_all
        # print(analyse)
        for tele_one in analyse:
            conture = 0
            value = {}
            if analyse.get(tele_one).get('分类') == '网络IO消耗':
                if analyse_data_all_io:

                    for device_name in analyse_data_all_io:
                        tmp = {}
                        tmp_all = {}
                        # print(device_name)
                        if device_name == "all":
                            break
                        analyse_data = analyse_data_all_io[f'{device_name}']

                        if (tele_one == "bytes_recv_1") | ((conture == 1) & (tele_one == "bytes_recv")):
                            conture = 1
                            tmp = analyse.get("bytes_recv_1")
                            tele_one = "bytes_recv"
                        elif (tele_one == "bytes_sent_1") | ((conture == 1) & (tele_one == "bytes_sent")):
                            conture = 1
                            tmp = analyse.get("bytes_sent_1")
                            tele_one = "bytes_sent"
                        else:
                            tmp = analyse.get(tele_one)
                        if tmp:
                            # print(tmp)
                            device_value = analyse_data.get(tele_one)
                            if device_value is None:
                                value.update({f"{device_name}": "未采集"})
                            else:
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})
                            # else:
                            #     value.update({f"{device_name}":  "未采集"})
                        else:
                            value.update({f"{device_name}": "未采集"})
                    if value:
                        tmp.update({'采集值': value})
                        return_result.append(tmp)
                        tmp_all = copy.deepcopy(tmp)
                        del tmp_all["对比值"]
                        del tmp_all["对比规则"]
                        del tmp_all["优化建议"]
                        analyse_all_data_all.append(tmp_all)
                    else:
                        tmp_all = copy.deepcopy(tmp)
                        # print(tmp_all)
                        del tmp_all["对比值"]
                        del tmp_all["对比规则"]
                        del tmp_all["优化建议"]
                        tmp_all.update({'采集值': "未采集"})
                        analyse_all_data_all.append(tmp_all)
                else:
                    tmp = analyse.get(tele_one)
                    tmp_all = copy.deepcopy(tmp)
                    del tmp_all["对比值"]
                    del tmp_all["对比规则"]
                    del tmp_all["优化建议"]
                    tmp_all.update({'采集值': "未采集"})
                    analyse_all_data_all.append(tmp_all)
            elif analyse.get(tele_one).get('分类') == '网口信息':
                if analyse_data_all_hard:
                    for device_name in analyse_data_all_hard:
                        analyse_data = analyse_data_all_hard[f'{device_name}']
                        tmp = analyse.get(tele_one)
                        if tmp:
                            # print(tmp)
                            device_value = analyse_data.get(tele_one)
                            if device_value is None:
                                value.update({f"{device_name}": "未采集"})
                            else:
                                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
                                    value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                                else:
                                    value.update({f"{device_name}": analyse_data.get(tele_one)})
                            # else:
                            #     value.update({f"{device_name}":  "未采集"})
                        else:
                            value.update({f"{device_name}": "未采集"})
                    if value:
                        if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
                            tmp["对比值"] = convert_bytes(tmp.get("对比值"))
                        tmp.update({'采集值': value})
                        return_result.append(tmp)
                        tmp_all = copy.deepcopy(tmp)
                        del tmp_all["对比值"]
                        del tmp_all["对比规则"]
                        del tmp_all["优化建议"]
                        analyse_all_data_all.append(tmp_all)
                    else:
                        tmp_all = copy.deepcopy(tmp)

                        del tmp_all["对比值"]
                        del tmp_all["对比规则"]
                        del tmp_all["优化建议"]
                        tmp_all.update({'采集值': "未采集"})
                        analyse_all_data_all.append(tmp_all)
                else:
                    tmp = analyse.get(tele_one)
                    tmp_all = copy.deepcopy(tmp)
                    del tmp_all["对比值"]
                    del tmp_all["对比规则"]
                    del tmp_all["优化建议"]
                    tmp_all.update({'采集值': "未采集"})
                    analyse_all_data_all.append(tmp_all)


        # print(analyse_all_data_all)

        return analyse_all_data_all
    except Exception as e:
        app_logger.error(e)
        return []


def analyse_os(ip, start_time, duration, task_name, runtimes):
    """

    :param ip: 10.10.43.31
    :param start_time: "2024-03-14 09:40:28"
    :return:
    """
    try:
        # if True:
        app_logger.debug(f"分析节点{ip}系统配置，时间为：{start_time}")
        analyse = read_analyse_db("OS配置")
        os_info = os_influxdb2(ip, start_time, duration)
        # print(os_info)
        analyse_data = os_info
        return_result = []
        if analyse_data.get('error'):
            return []
        for tele_one in analyse_data:
            tmp = analyse.get(tele_one)
            if (tmp):
                try:
                    del tmp["分类"]
                    if tmp.get("对比规则") == "大于":
                        if float(analyse_data.get(tele_one)) > float(tmp.get("对比值")):
                            tmp.update({'采集值': analyse_data.get(tele_one)})
                            del tmp["对比值"]
                            del tmp["对比规则"]
                            return_result.append(tmp)
                    elif tmp.get("对比规则") == "大于等于":
                        if float(analyse_data.get(tele_one)) >= float(tmp.get("对比值")):
                            tmp.update({'采集值': analyse_data.get(tele_one)})
                            del tmp["对比值"]
                            del tmp["对比规则"]
                            return_result.append(tmp)
                    elif tmp.get("对比规则") == "小于":
                        if float(analyse_data.get(tele_one)) < float(tmp.get("对比值")):
                            tmp.update({'采集值': analyse_data.get(tele_one)})
                            del tmp["对比值"]
                            del tmp["对比规则"]
                            return_result.append(tmp)
                    elif tmp.get("对比规则") == "小于等于":
                        if float(analyse_data.get(tele_one)) <= float(tmp.get("对比值")):
                            tmp.update({'采集值': analyse_data.get(tele_one)})
                            del tmp["对比值"]
                            del tmp["对比规则"]
                            return_result.append(tmp)
                    elif tmp.get("对比规则") == "等于":
                        if float(analyse_data.get(tele_one)) == float(tmp.get("对比值")):
                            tmp.update({'采集值': analyse_data.get(tele_one)})
                            del tmp["对比值"]
                            del tmp["对比规则"]
                            return_result.append(tmp)
                    elif tmp.get("对比规则") == "不等于":
                        if float(analyse_data.get(tele_one)) != float(tmp.get("对比值")):
                            tmp.update({'采集值': analyse_data.get(tele_one)})
                            del tmp["对比值"]
                            del tmp["对比规则"]
                            return_result.append(tmp)
                    elif tmp.get("对比规则") == "所有":
                        tmp.update({'采集值': analyse_data.get(tele_one)})
                        del tmp["对比值"]
                        del tmp["对比规则"]
                        return_result.append(tmp)

                    else:
                        pass
                except Exception as e:
                    try:
                        if tmp.get("对比规则") == "等于":
                            if analyse_data.get(tele_one) == tmp.get("对比值"):
                                tmp.update({'采集值': analyse_data.get(tele_one)})
                                del tmp["对比值"]
                                del tmp["对比规则"]
                                return_result.append(tmp)

                    except Exception as e:
                        app_logger.error(e)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return []

def analyse_os_data(ip, start_time, duration, task_name, runtimes):
    """

    :param ip: 10.10.43.31
    :param start_time: "2024-03-14 09:40:28"
    :return:
    """
    try:
        # if True:
        app_logger.debug(f"分析节点{ip}系统配置，时间为：{start_time}")
        analyse = read_analyse_db("OS配置")
        os_info = os_influxdb2(ip, start_time, duration)
        # print(os_info)
        analyse_data = os_info
        node_data_insert_db(ip, 'OS配置', start_time, analyse_data, duration, task_name, runtimes)

        analyse_all_data = []
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            if (tmp):
                value = analyse_data.get(tele_one)
                if value is None:
                    tmp.update({'采集值': "未采集"})
                else:
                    tmp.update({'采集值': analyse_data.get(tele_one)})

                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data.append(tmp_all)
            else:
                pass
        # print(analyse_all_data)

        return analyse_all_data
    except Exception as e:
        app_logger.error(e)
        return []




def analyse_pcie_data(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    try:
        # if True:
        app_logger.debug(f"分析节点{ip} PCIe，时间为：{start_time}")
        analyse = read_analyse_db("pcie")
        # print(analyse)
        analyse_data_all_tmp = pcie_influxdb2(ip, start_time, duration)

        analyse_data_all = analyse_data_all_tmp
        # print(analyse_data_all)
        node_data_insert_db(ip, 'PCIe', start_time, analyse_data_all_tmp, duration, task_name, runtimes)
        analyse_all_data_all = []
        return_result = []
        if analyse_data_all:
            pass
        else:
            for tele_one in analyse:
                tmp = analyse.get(tele_one)
                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                tmp_all.update({'采集值': "未采集"})
                analyse_all_data_all.append(tmp_all)
            return analyse_all_data_all
        for tele_one in analyse:
            conture = 0
            value = {}
            tmp = {}
            tmp_all = {}
            for device_name in analyse_data_all:

                analyse_data = analyse_data_all[f'{device_name}']

                tmp = analyse.get(tele_one)
                if tmp:
                    if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
                        value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
                    else:
                        value.update({f"{device_name}": analyse_data.get(tele_one)})
                else:
                    value.update({f"{device_name}": "未采集"})
            if value:
                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
                    tmp["对比值"] = convert_bytes(tmp.get("对比值"))
                tmp.update({'采集值': value})
                return_result.append(tmp)
                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data_all.append(tmp_all)
            else:
                tmp_all = copy.deepcopy(tmp)

                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                tmp_all.update({'采集值': "未采集"})
                analyse_all_data_all.append(tmp_all)


        # print(analyse_all_data_all)

        return analyse_all_data_all
    except Exception as e:
        app_logger.error(e)
        return []




def analyse_all(ip, start_time, duration, task_name, runtimes):
    """
    分析所以的指标
    :param ip: 10.10.43.31
    :param start_time: "2024-03-14 09:40:28"
    :return:{
  "node": "10.10.43.31",
  "result": "{'CPU': [{'模块': 'CPU', '分类': 'CPU利用率', '指标': 'usage_user', '指标描述': 'CPU 在用户态空间运行的时间比例', '对比值': '80', '对比规则': '小于等于', '优化建议': '分析TOP%user的进程', '采集值': 0.81}],
        '内存': [{'模块': '内存', '分类': '分页统计', '指标': 'pgfault', '指标描述': '每秒钟系统产生的缺页数即主缺页与次缺页之和(maior + minor)', '对比值': '10000', '对比规则': '大于等于', '优化建议': '1.建议增大Page Size(65536B)\\r\\n2.建议开启大页内存或透明大页', '采集值': 24673895983.0}]]}",
  "runtimes": "11",
  "task_name": "test12"
}
    """
    try:
        app_logger.debug(f"分析节点{ip} all，时间为：{start_time}")
        cpu_analyse_info = analyse_cpu(ip, start_time, duration, task_name, runtimes)
        memory_analyse_info = analyse_memory(ip, start_time, duration, task_name, runtimes)
        disk_analyse_info = analyse_disk(ip, start_time, duration, task_name, runtimes)
        network_analyse_info = analyse_network(ip, start_time, duration, task_name, runtimes)
        os_info = analyse_os(ip, start_time, duration, task_name, runtimes)
        return {
            'CPU': cpu_analyse_info,
            '内存': memory_analyse_info,
            '存储': disk_analyse_info,
            '网络': network_analyse_info,
            'OS配置': os_info,
        }
    except Exception as e:
        app_logger.error(e)
        return []


def analyse_all_data(ip, start_time, duration, task_name, runtimes):
    """
    分析所以的指标
    :param ip: 10.10.43.31
    :param start_time: "2024-03-14 09:40:28"
    :return:{
  "node": "10.10.43.31",
  "result": "{'CPU': [{'模块': 'CPU', '分类': 'CPU利用率', '指标': 'usage_user', '指标描述': 'CPU 在用户态空间运行的时间比例', '对比值': '80', '对比规则': '小于等于', '优化建议': '分析TOP%user的进程', '采集值': 0.81}],
        '内存': [{'模块': '内存', '分类': '分页统计', '指标': 'pgfault', '指标描述': '每秒钟系统产生的缺页数即主缺页与次缺页之和(maior + minor)', '对比值': '10000', '对比规则': '大于等于', '优化建议': '1.建议增大Page Size(65536B)\\r\\n2.建议开启大页内存或透明大页', '采集值': 24673895983.0}]]}",
  "runtimes": "11",
  "task_name": "test12"
}
    """
    try:
        app_logger.debug(f"分析节点{ip} all，时间为：{start_time}")
        cpu_analyse_info = analyse_cpu_data(ip, start_time, duration, task_name, runtimes)
        memory_analyse_info = analyse_memory_data(ip, start_time, duration, task_name, runtimes)
        disk_analyse_info = analyse_disk_data(ip, start_time, duration, task_name, runtimes)
        network_analyse_info = analyse_network_data(ip, start_time, duration, task_name, runtimes)
        os_info = analyse_os_data(ip, start_time, duration, task_name, runtimes)
        analyse_pcie = analyse_pcie_data(ip, start_time, duration, task_name, runtimes)
        return {
            'CPU': cpu_analyse_info,
            '内存': memory_analyse_info,
            '存储': disk_analyse_info,
            '网络': network_analyse_info,
            'OS配置': os_info,
            'pcie': analyse_pcie
        }
    except Exception as e:
        app_logger.error(e)
        return {}

def read_optimization_measure(metric_name):
    """
    根据指标获取优化措施
    :param metric_name: usage_user
    :return: {'优化措施': '查看TOP%user的进程，确定是哪些进程消耗的CPU资源过高，并分析进程的资源消耗情况，针对消耗资源占比较大的进程进行单独分析及优化'}
    """
    app_logger.debug(f"读取metric_name对应的优化措施和建议")
    return read_optimization_measure_db(metric_name)
