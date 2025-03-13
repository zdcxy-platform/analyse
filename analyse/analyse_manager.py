import copy

from analyse.read_db import read_analyse_db, read_optimization_measure_db, node_data_insert_db, \
    read_process_optimization_measure_db, read_java_optimization_measure_db
from analyse.read_influxdb2 import cpu_influxdb2, memory_influxdb2, disk_influxdb2, network_influxdb2, os_influxdb2, \
    pcie_influxdb2
from task.logmanage import setup_logger

app_logger = setup_logger("analyse_manager", "./logs/app.log")


def update_dict_cpu(tmp, analyse_data, tele_one):
    """
    更新字典中的值，并根据条件添加百分比符号。

    参数:
    tmp: 一个字典，包含需要更新的键值对。
    analyse_data: 包含电信数据的字典，从这里获取更新值。
    tele_one: 字符串，用于从analyse_data中获取值的键。

    返回:
    更新后的tmp字典，如果包含'usage'则值会带有百分比符号。
    """
    # 输入验证
    if not isinstance(analyse_data, dict) or not isinstance(tele_one, str) or not isinstance(tmp, dict):
        raise ValueError("Invalid input types")

    # 从analyse_data字典中获取值
    value = analyse_data.get(tele_one)

    # 确保值存在
    if value is not None:
        # 如果值是浮点数，检查是否为整数
        if isinstance(value, float):
            if value.is_integer():
                # 将浮点数转换为整数
                value = int(value)

        # 根据指标名称更新采集值和对比值
        if 'usage' in tmp.get('指标', ''):
            # 如果指标包含'usage'，则添加百分比符号
            tmp['采集值'] = f"{value}%"
            if '对比值' in tmp:
                tmp["对比值"] = f"{tmp.get('对比值')}%"
        else:
            # 否则直接赋值
            tmp['采集值'] = value

        # 删除不必要的键
        for key in ["对比值", "对比规则", "分类"]:
            if key in tmp:
                del tmp[key]

        # 返回更新后的字典
        return tmp

    # 如果没有找到值，返回空字典
    return {}


def perform_comparison_cpu(tmp, analyse_data, tele_one):
    """
    根据不同的对比规则执行比较操作。

    参数:
    tmp: 包含对比规则和对比值的字典。
    analyse_data: 包含分析数据的字典。
    tele_one: 需要比较的数据项键。

    返回:
    如果对比规则匹配，则返回更新后的数据字典，否则返回False。
    """
    # 提取对比规则和对比值
    comparison_rule = tmp.get("对比规则")
    comparison_value = tmp.get("对比值")

    if comparison_value is not None:
        try:
            # 将对比值转换为浮点数
            float_comparison_value = float(comparison_value)
            # 获取需要比较的数据项
            value_to_compare = analyse_data.get(tele_one)

            if value_to_compare is None:
                app_logger.error(f"数据项 {tele_one} 不存在: {analyse_data}")
                return False

            # 将数据项转换为浮点数
            float_value_to_compare = float(value_to_compare)

            # 根据不同的对比规则执行相应的比较操作
            if (comparison_rule == "大于" and float_value_to_compare > float_comparison_value) or \
               (comparison_rule == "大于等于" and float_value_to_compare >= float_comparison_value) or \
               (comparison_rule == "小于" and float_value_to_compare < float_comparison_value) or \
               (comparison_rule == "小于等于" and float_value_to_compare <= float_comparison_value) or \
               (comparison_rule == "等于" and float_value_to_compare == float_comparison_value) or \
               (comparison_rule == "不等于" and float_value_to_compare != float_comparison_value) or \
               (comparison_rule == "所有"):
                return update_dict_cpu(tmp, analyse_data, tele_one)
            else:
                # 如果对比规则无效，记录错误
                app_logger.error(f"无效的对比规则: {comparison_rule}, tmp: {tmp}, analyse_data: {analyse_data}")
                return False
        except (ValueError, TypeError) as e:
            # 如果转换为浮点数失败，记录错误
            app_logger.error(f"数值转换失败: {comparison_value}, error: {e}, tmp: {tmp}, analyse_data: {analyse_data}")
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
            if tmp:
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
        print(analyse_data)

        # 将分析数据插入到数据库中
        node_data_insert_db(ip, 'CPU', start_time, analyse_data, duration, task_name, runtimes)

        # 初始化存储所有分析数据的列表
        analyse_all_data_tmp = []
        # 遍历分析配置
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            if tmp:
                value = analyse_data.get(tele_one)
                if value is None:
                    # 如果未采集到数据，记录为"未采集"
                    tmp.update({'采集值': "未采集"})
                else:
                    if isinstance(value, float):
                        if value.is_integer():
                            value = int(value)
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
                analyse_all_data_tmp.append(tmp_all)
            else:
                # 如果配置中不存在当前项，处理为"未采集"
                tmp.update({'采集值': "未采集"})
                tmp_all = copy.deepcopy(tmp)
                # 删除不需要返回的字段
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data_tmp.append(tmp_all)
        return analyse_all_data_tmp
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
        if isinstance(value, float):
            if value.is_integer():
                value = int(value)
        if (tmp.get('指标') == "available_percent") | (tmp.get('指标') == "used_percent") | (
                tmp.get('指标') == "swpcad100") | (tmp.get('指标') == "swapused"):
            tmp.update({'采集值': f"{value}%"})
            tmp["对比值"] = f"{tmp.get('对比值')}%"

        elif (tmp.get('指标') == "free") | (tmp.get('指标') == "used") | (
                tmp.get('指标') == "swpcad") | (tmp.get('指标') == "available") | (
                tmp.get('指标') == "buffered") | (tmp.get('指标') == "cached"):
            tmp.update({'采集值': convert_bytes2(value)})
        else:
            tmp.update({'采集值': value})
        del tmp["分类"]
        del tmp["对比值"]
        del tmp["对比规则"]
        return tmp
    return


def perform_comparison_memory(tmp, analyse_data, tele_one):
    """
    根据不同的对比规则执行比较操作。

    参数:
    tmp (dict): 包含对比值和对比规则的字典。
    analyse_data (dict): 包含要比较的数据的字典。
    tele_one (str): 要比较的数据的键。

    返回:
    dict 或 bool: 如果比较成功，返回更新后的字典；如果比较失败或出现错误，返回 False。
    """
    # 获取对比值
    comparison_value = tmp.get("对比值")
    if comparison_value is not None:
        try:
            # 将对比值转换为浮点数
            float_comparison_value = comparison_value
            # 获取要比较的数据值
            value_to_compare = analyse_data.get(tele_one)
            # 大于
            if tmp.get("对比规则") == "大于" and float(value_to_compare) > float(float_comparison_value):
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 大于等于
            elif tmp.get("对比规则") == "大于等于" and float(value_to_compare) >= float(float_comparison_value):
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 小于
            elif tmp.get("对比规则") == "小于" and float(value_to_compare) < float(float_comparison_value):
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 小于等于
            elif tmp.get("对比规则") == "小于等于" and float(value_to_compare) <= float(float_comparison_value):
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 等于
            elif tmp.get("对比规则") == "等于" and float(value_to_compare) == float(float_comparison_value):
                return update_dict_memory(tmp, analyse_data, tele_one)
            # 不等于
            elif tmp.get("对比规则") == "不等于" and float(value_to_compare) != float(float_comparison_value):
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
            if tmp:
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
        analyse_all_data_tmp = []
        return_result = []

        # 遍历分析配置，处理每个指标的数据
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            if tmp:
                # 尝试获取指标的实际采集值
                value = analyse_data.get(tele_one)
                # 如果采集值为空，则标记为“未采集”
                if value is None:
                    tmp.update({'采集值': "未采集"})
                else:
                    if isinstance(value, float):
                        if value.is_integer():
                            value = int(value)
                    # 根据指标类型，转换和处理采集值
                    if (tmp.get('指标') == "available_percent") | (tmp.get('指标') == "used_percent") | (
                            tmp.get('指标') == "swpcad100") | (tmp.get('指标') == "swapused"):
                        # 对于百分比类型的指标，转换为百分比格式，并处理对比值
                        tmp.update({'采集值': f"{value}%"})
                        # tmp["对比值"] = f"{tmp.get('对比值')}%"
                    elif (tmp.get('指标') == "free") | (tmp.get('指标') == "used") | (
                            tmp.get('指标') == "swpcad") | (tmp.get('指标') == "available") | (
                            tmp.get('指标') == "buffered") | (tmp.get('指标') == "cached"):
                        tmp.update({'采集值': convert_bytes2(value)})
                        # tmp["对比值"] = f"{tmp.get('对比值')}%"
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
                analyse_all_data_tmp.append(tmp_all)

        # 返回处理后的全部分析数据
        return analyse_all_data_tmp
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


def update_dict_disk(tmp, analyse_data, tele_one, device_name, value):
    """
    更新字典中的值，并根据条件添加百分比符号。

    参数:
    tmp: 字典对象，用于存储和更新数据。
    analyse_data: 分析后的数据，用于从其中提取特定设备的数据。
    tele_one: 需要提取的数据在analyse_data中的键。
    device_name: 设备名称，用于在value字典中作为键。
    value: 当前值，可以是整数、浮点数或字典。

    返回:
    更新后的tmp字典对象。
    """
    # 检查value是否为空
    if value is not None:
        # 检查value是否为浮点数
        if isinstance(value, float):
            # 判断浮点数是否为整数
            if value.is_integer():
                value = int(value)
        # print(value)
        # 根据指标类型更新字典中的值
        if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):
            value.update({f"{device_name}": convert_bytes(analyse_data.get(tele_one))})
        else:
            value.update({f"{device_name}": analyse_data.get(tele_one)})
        return tmp
    return


def analyse_disk(ip, start_time, duration, task_name, runtimes):
    """
    分析指定IP节点在给定时间范围内的磁盘使用情况。

    :param ip: 节点IP地址
    :param start_time: 开始分析的时间
    :param duration: 分析的时间段长度
    :param task_name: 任务名称（未使用）
    :param runtimes: 运行次数（未使用）
    :return: 返回分析结果列表
    """
    try:
        # 记录分析开始的日志
        app_logger.debug(f"分析节点{ip}磁盘，时间为：{start_time}")
        # 读取存储分析配置
        analyse = read_analyse_db("存储")
        # 获取指定IP和时间范围的磁盘数据
        analyse_data_all_tmp = disk_influxdb2(ip, start_time, duration)
        analyse_data_all = analyse_data_all_tmp.get('io')
        # print(analyse_data_all)

        # 初始化最大读写字节数
        max_write_bytes = 1
        max_read_bytes = 1
        # 遍历磁盘数据，找出最大读写字节数
        for disk_info in analyse_data_all:
            disk_info_value = analyse_data_all.get(f"{disk_info}")
            # print(disk_info_value)
            if disk_info_value:
                if max_write_bytes < float(disk_info_value.get("write_bytes")):
                    max_write_bytes = float(disk_info_value.get("write_bytes"))
                if max_read_bytes < float(disk_info_value.get("read_bytes")):
                    max_read_bytes = float(disk_info_value.get("read_bytes"))

        # print(max_write_bytes)
        # print(max_read_bytes)
        # 初始化返回结果列表
        return_result = []
        if analyse_data_all:
            pass
        else:
            return []
        # 遍历分析配置，对比磁盘数据
        for tele_one in analyse:
            value = {}
            tmp = {}
            for device_name in analyse_data_all:
                analyse_data = analyse_data_all[f'{device_name}']
                tmp = analyse.get(tele_one)
                # print(analyse_data.get(tele_one))
                if analyse_data.get(tele_one) is not None:
                    try:
                        # 根据指标类型更新对比值
                        if tmp.get("指标") == "read_bytes":
                            tmp.update({"对比值": max_read_bytes})
                        if tmp.get("指标") == "read_bytes":
                            tmp.update({"对比值": max_read_bytes})

                        float_analyse_data_value = analyse_data.get(tele_one)
                        float_tmp_value = tmp.get("对比值")

                        # 根据对比规则更新字典
                        if tmp.get("对比规则") == "大于" and float(float_analyse_data_value) > float(float_tmp_value):
                            update_dict_disk(tmp, analyse_data, tele_one, device_name, value)

                        elif tmp.get("对比规则") == "大于等于" and float(float_analyse_data_value) >= float(
                                float_tmp_value):
                            update_dict_disk(tmp, analyse_data, tele_one, device_name, value)

                        elif tmp.get("对比规则") == "小于" and float(float_analyse_data_value) < float(float_tmp_value):
                            update_dict_disk(tmp, analyse_data, tele_one, device_name, value)

                        elif tmp.get("对比规则") == "小于等于" and float(float_analyse_data_value) <= float(
                                float_tmp_value):
                            update_dict_disk(tmp, analyse_data, tele_one, device_name, value)

                        elif tmp.get("对比规则") == "等于" and float(float_analyse_data_value) == float(
                                float_tmp_value):
                            update_dict_disk(tmp, analyse_data, tele_one, device_name, value)

                        elif tmp.get("对比规则") == "不等于" and float(float_analyse_data_value) != float(
                                float_tmp_value):
                            update_dict_disk(tmp, analyse_data, tele_one, device_name, value)

                        elif tmp.get("对比规则") == "所有":
                            update_dict_disk(tmp, analyse_data, tele_one, device_name, value)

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
    """
    分析指定IP的磁盘数据，并将结果整理成统一格式。

    :param ip: 节点的IP地址
    :param start_time: 数据收集开始时间
    :param duration: 数据收集持续时间
    :param task_name: 任务名称
    :param runtimes: 运行次数

    返回值:
    - 一个列表，其中包含所有分析数据的整合结果
    """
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
                            one_value = analyse_data.get(tele_one)
                            if isinstance(value, float):
                                if one_value.is_integer():
                                    one_value = int(one_value)
                            if (tmp.get('指标') == "read_bytes") | (tmp.get('指标') == "write_bytes"):
                                value.update({f"{device_name}": convert_bytes(one_value)})
                            else:
                                value.update({f"{device_name}": one_value})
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
                tmp_all = {}
                if analyse_data_all_hard:
                    for device_name in analyse_data_all_hard:
                        analyse_data = analyse_data_all_hard[f'{device_name}']
                        tmp = analyse.get(tele_one)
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
            elif analyse.get(tele_one).get('分类') == 'RAID卡信息':
                if analyse_data_all_raid.get(tele_one) is None:
                    value = "未采集"
                else:
                    value = analyse_data_all_raid.get(tele_one)
                tmp_all = copy.deepcopy(analyse.get(tele_one))
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                tmp_all.update({'采集值': value})
                analyse_all_data_all.append(tmp_all)
            elif analyse.get(tele_one).get('分类') == '文件系统信息':
                value = {}
                tmp_all = {}
                if analyse_data_all_fs:
                    for device_name in analyse_data_all_fs:
                        analyse_data = analyse_data_all_fs[f'{device_name}']
                        tmp = analyse.get(tele_one)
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
        return analyse_all_data_all
    except Exception as e:
        app_logger.error(e)
        return []


def update_dict_network(tmp, analyse_data, tele_one, device_name, value):
    """
    更新字典中的值，并根据条件添加百分比符号。

    参数:
    - tmp: 临时字典，用于存储更新后的数据。
    - analyse_data: 包含分析后的数据字典，从中获取值来更新字典。
    - tele_one: 字典中的键，用于指定需要更新的值。
    - device_name: 设备名称，用于在更新的字典中标识数据来源。
    - value: 需要更新的字典对象。

    返回:
    - tmp: 更新后的临时字典。
    """
    # 检查值是否不为空
    if value is not None:
        # 从analyse_data中获取指定键的值
        one_value = analyse_data.get(tele_one)
        # 如果获取到的值是浮点数
        if isinstance(one_value, float):
            # 检查浮点数是否是整数
            if one_value.is_integer():
                # 如果是整数，将其转换为整数类型
                one_value = int(one_value)
        # 判断是否是特定的网络字节传输数据
        if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
            # 如果是，将值转换为更易读的格式，并更新到字典中
            value.update({f"{device_name}": convert_bytes(one_value)})
        else:
            # 如果不是，直接更新到字典中
            value.update({f"{device_name}": one_value})
        # 返回更新后的临时字典
        return tmp
    # 如果值为空，直接返回
    return


def analyse_network(ip, start_time, duration, task_name, runtimes):
    """
    分析网络状况。

    通过给定的IP地址和时间范围，分析网络状态并返回结果。

    参数:
    - ip: 要分析的网络节点的IP地址。
    - start_time: 分析的开始时间。
    - duration: 分析的持续时间。
    - task_name: 任务名称。
    - runtimes: 运行次数。

    返回:
    - 网络分析结果的列表。
    """
    try:
        # 记录分析网络的日志信息
        app_logger.debug(f"分析节点{ip}网络，时间为：{start_time}")
        # 从数据库中读取分析配置
        analyse = read_analyse_db("网络")
        # 从InfluxDB获取网络数据
        analyse_data_all_tmp = network_influxdb2(ip, start_time, duration)
        analyse_data_all = analyse_data_all_tmp.get('io')
        # 初始化返回结果列表
        return_result = []
        # 如果没有获取到网络数据，则直接返回空列表
        if not analyse_data_all:
            return []
        # 遍历分析配置中的每个指标
        for tele_one in analyse:
            # 初始化计数器和值字典
            value = {}
            # 遍历每个设备名称
            for device_name in analyse_data_all:
                # 特殊情况处理，跳过"all"设备名称
                if device_name == "all":
                    break
                # 获取当前设备的网络数据
                analyse_data = analyse_data_all[f'{device_name}']
                # 根据不同指标进行处理
                if tele_one == "bytes_recv_1":
                    break
                    # 处理接收字节数的情况
                    tmp = analyse.get("bytes_recv_1")
                    tmp.update({"指标": "bytes_recv"})
                    tele_one = "bytes_recv"
                elif tele_one == "bytes_sent_1":
                    break
                    # 处理发送字节数的情况
                    tmp = analyse.get("bytes_sent_1")
                    tmp.update({"指标": "bytes_sent"})
                    tele_one = "bytes_sent"
                else:
                    # 处理其他指标
                    tmp = analyse.get(tele_one)
                if tmp:
                    try:
                        # 获取当前指标的分析值和对比值
                        float_analyse_value = analyse_data.get(tele_one)
                        float_tmp_value = tmp.get("对比值")
                        # 根据不同的对比规则进行判断并更新结果
                        if tmp.get("对比规则") == "大于" and float(float_analyse_value) > float(float_tmp_value):
                            update_dict_network(tmp, analyse_data, tele_one, device_name, value)
                        elif tmp.get("对比规则") == "大于等于" and float(float_analyse_value) >= float(float_tmp_value):
                            update_dict_network(tmp, analyse_data, tele_one, device_name, value)
                        elif tmp.get("对比规则") == "小于" and float(float_analyse_value) < float(float_tmp_value):
                            update_dict_network(tmp, analyse_data, tele_one, device_name, value)
                        elif tmp.get("对比规则") == "小于等于" and float(float_analyse_value) <= float(float_tmp_value):
                            update_dict_network(tmp, analyse_data, tele_one, device_name, value)
                        elif tmp.get("对比规则") == "等于" and float(float_analyse_value) == float(float_tmp_value):
                            update_dict_network(tmp, analyse_data, tele_one, device_name, value)
                        elif tmp.get("对比规则") == "不等于" and float(float_analyse_value) != float(float_tmp_value):
                            update_dict_network(tmp, analyse_data, tele_one, device_name, value)
                        elif tmp.get("对比规则") == "所有":
                            update_dict_network(tmp, analyse_data, tele_one, device_name, value)
                        else:
                            pass
                    except Exception as e:
                        # 记录异常错误信息
                        app_logger.error(e)
            # 如果值字典不为空，进行处理并添加到结果列表
            if value:
                if (tele_one == "bytes_sent") | (tele_one == "bytes_recv"):
                    tmp["对比值"] = convert_bytes(tmp.get("对比值"))
                tmp.update({'采集值': value})
                # 删除不需要的键
                del tmp["分类"]
                del tmp["对比值"]
                del tmp["对比规则"]
                # 将处理结果添加到返回结果列表
                return_result.append(tmp)

        # 返回网络分析结果
        return return_result
    except Exception as e:
        # 记录异常错误信息并返回空列表
        app_logger.error(e)
        return []


# 函数：分析网络数据
def analyse_network_data(ip, start_time, duration, task_name, runtimes):
    """
    分析指定IP的网络数据，包括网络IO消耗和网口信息。

    参数:
    - ip: str, 目标主机的IP地址。
    - start_time: datetime, 数据分析开始时间。
    - duration: int, 数据分析持续时间（秒）。
    - task_name: str, 执行任务的名称。
    - runtimes: int, 运行次数。

    返回:
    - list, 包含分析结果的数据列表。
    """

    try:
        # 日志记录：分析网络数据开始
        app_logger.debug(f"分析节点{ip}网络，时间为：{start_time}")

        # 从数据库读取网络分析配置
        analyse = read_analyse_db("网络")

        # 从InfluxDB获取网络数据
        analyse_data_all_tmp = network_influxdb2(ip, start_time, duration)
        analyse_data_all_io = analyse_data_all_tmp.get('io')
        analyse_data_all_hard = analyse_data_all_tmp.get('hard')

        # 将获取的网络数据插入数据库
        node_data_insert_db(ip, '网络', start_time, analyse_data_all_tmp, duration, task_name, runtimes)

        # 初始化最终分析结果列表
        analyse_all_data_all = []
        return_result = []

        # 如果没有获取到网络数据，设置所有指标的采集值为“未采集”
        if not analyse_data_all_tmp:
            for tele_one in analyse:
                tmp = analyse.get(tele_one)
                tmp_all = copy.deepcopy(tmp)
                # 删除对比值、对比规则和优化建议字段
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                # 更新采集值为“未采集”
                tmp_all.update({'采集值': "未采集"})
                # 添加到最终结果列表
                analyse_all_data_all.append(tmp_all)
            return analyse_all_data_all

        # 遍历分析配置中的每一项指标
        for tele_one in analyse:
            if tele_one in ["bytes_recv_1", "bytes_sent_1"]:
                continue

            # 处理网络IO消耗指标
            if analyse.get(tele_one).get('分类') == '网络IO消耗':
                if analyse_data_all_io:
                    value = {}
                    for device_name in analyse_data_all_io:
                        if device_name == "all":
                            break

                        # 获取设备的网络数据
                        analyse_data = analyse_data_all_io[device_name]

                        # 检查当前指标是否存在
                        tmp = analyse.get(tele_one)
                        if tmp:
                            device_value = analyse_data.get(tele_one)
                            if device_value is None:
                                value.update({f"{device_name}": "未采集"})
                            else:

                                one_value = analyse_data.get(tele_one)
                                if isinstance(one_value, float):
                                    if one_value.is_integer():
                                        one_value = int(one_value)

                                if tele_one in ["bytes_sent", "bytes_recv"]:
                                    value.update({f"{device_name}": convert_bytes(one_value)})
                                else:
                                    value.update({f"{device_name}": one_value})
                        else:
                            value.update({f"{device_name}": "未采集"})

                        # 如果有有效的值，更新并添加到结果列表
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

            # 处理网口信息指标
            elif analyse.get(tele_one).get('分类') == '网口信息':
                if analyse_data_all_hard:
                    for device_name in analyse_data_all_hard:
                        analyse_data = analyse_data_all_hard[device_name]
                        tmp = analyse.get(tele_one)
                        if tmp:
                            device_value = analyse_data.get(tele_one)
                            if device_value is None:
                                value = {f"{device_name}": "未采集"}
                            else:
                                one_value = analyse_data.get(tele_one)
                                if isinstance(one_value, float):
                                    if one_value.is_integer():
                                        one_value = int(one_value)
                                if tele_one in ["bytes_sent", "bytes_recv"]:
                                    value = {f"{device_name}": convert_bytes(one_value)}
                                else:
                                    value = {f"{device_name}": one_value}

                            if value:
                                if tele_one in ["bytes_sent", "bytes_recv"]:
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

        # 返回最终分析结果
        return analyse_all_data_all

    # 异常处理
    except Exception as e:
        app_logger.error(e)
        return []


def update_dict_os(tmp, analyse_data, tele_one):
    """
    更新字典中的值，并根据条件添加百分比符号。

    参数:
    tmp: 字典，包含需要更新的原始数据。
    analyse_data: 字典，包含用于更新tmp的新数据。
    tele_one: 字符串，表示特定的键值，用于从analyse_data中获取值来更新tmp。

    返回:
    tmp: 更新后的字典。
    """
    # 检查特定的指标，此指标不需要更新采集值
    if tmp.get("指标") == "dirty_background_ration_1":
        pass
    # 从analyse_data中获取对应的值
    one_value = analyse_data.get(tele_one)
    # 如果获取到的值是浮点数，并且是整数，则将其转换为整数类型
    if isinstance(one_value, float):
        if one_value.is_integer():
            one_value = int(one_value)
    # 更新tmp字典中的采集值
    tmp.update({'采集值': one_value})
    # 删除tmp字典中不再需要的键
    del tmp["对比值"]
    del tmp["对比规则"]
    # 返回更新后的tmp字典
    return tmp


def analyse_os(ip, start_time, duration, task_name, runtimes):
    """
    分析指定IP的系统配置。

    参数:
    - ip: 要分析的系统的IP地址
    - start_time: 开始时间
    - duration: 持续时间
    - task_name: 任务名称
    - runtimes: 运行次数

    返回:
    - 分析结果列表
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
            if tmp:
                try:
                    del tmp["分类"]
                    if tmp.get("指标") == "dirty_background_ration_1":
                        tele_one = "dirty_background_ration"
                        tmp.update({"指标": "dirty_background_ration"})

                    if tmp.get("指标") == "dirty_expire_centiseconds_1":
                        tele_one = "dirty_expire_centiseconds"
                        tmp.update({"指标": "dirty_expire_centiseconds"})

                    if tmp.get("指标") == "dirty_ration_1":
                        tele_one = "dirty_ration"
                        tmp.update({"指标": "dirty_ration"})

                    if tmp.get("指标") == "dirty_writeback_centisecs_1":
                        tele_one = "dirty_writeback_centisecs"
                        tmp.update({"指标": "dirty_writeback_centisecs"})

                    float_analyse_value = analyse_data.get(tele_one)
                    float_tmp_value = tmp.get("对比值")
                    if tmp.get("对比规则") == "大于" and float(float_analyse_value) > float(float_tmp_value):
                        return_result.append(update_dict_os(tmp, analyse_data, tele_one))

                    elif tmp.get("对比规则") == "大于等于" and float(float_analyse_value) >= float(float_tmp_value):
                        return_result.append(update_dict_os(tmp, analyse_data, tele_one))

                    elif tmp.get("对比规则") == "小于" and float(float_analyse_value) < float(float_tmp_value):
                        return_result.append(update_dict_os(tmp, analyse_data, tele_one))

                    elif tmp.get("对比规则") == "小于等于" and float(float_analyse_value) <= float(float_tmp_value):
                        return_result.append(update_dict_os(tmp, analyse_data, tele_one))

                    elif tmp.get("对比规则") == "等于" and float(float_analyse_value) == float(float_tmp_value):
                        return_result.append(update_dict_os(tmp, analyse_data, tele_one))

                    elif tmp.get("对比规则") == "不等于" and float(float_analyse_value) != float(float_tmp_value):
                        return_result.append(update_dict_os(tmp, analyse_data, tele_one))

                    elif tmp.get("对比规则") == "所有":
                        return_result.append(update_dict_os(tmp, analyse_data, tele_one))
                    else:
                        pass
                except Exception as e:
                    app_logger.error(f"{e}")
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
    分析操作系统数据。

    参数:
    - ip: 要分析的节点IP地址。
    - start_time: 数据分析的开始时间。
    - duration: 数据分析的持续时间。
    - task_name: 任务名称。
    - runtimes: 运行次数。

    返回:
    - analyse_all_data_tmp: 分析结果数据列表。
    """
    try:
        # if True:
        app_logger.debug(f"分析节点{ip}系统配置，时间为：{start_time}")
        analyse = read_analyse_db("OS配置")
        os_info = os_influxdb2(ip, start_time, duration)
        # print(os_info)
        analyse_data = os_info
        node_data_insert_db(ip, 'OS配置', start_time, analyse_data, duration, task_name, runtimes)

        analyse_all_data_tmp = []
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            if tmp:
                if tmp.get("指标") == "dirty_background_ration_1" or tmp.get(
                        "指标") == "dirty_expire_centiseconds_1" or tmp.get("指标") == "dirty_ration_1" or tmp.get(
                    "指标") == "dirty_writeback_centisecs_1":
                    continue

                value = analyse_data.get(tele_one)
                if value is None:
                    tmp.update({'采集值': "未采集"})
                else:
                    one_value = analyse_data.get(tele_one)
                    if isinstance(one_value, float):
                        if one_value.is_integer():
                            one_value = int(one_value)
                    tmp.update({'采集值': one_value})

                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data_tmp.append(tmp_all)
            else:
                pass
        # print(analyse_all_data_tmp)

        return analyse_all_data_tmp
    except Exception as e:
        app_logger.error(e)
        return []


def analyse_pcie_data(ip, start_time, duration, task_name, runtimes):
    """
    分析PCIE数据。

    参数:
    - ip: 节点IP地址，字符串类型。
    - start_time: 开始时间，字符串类型。
    - duration: 持续时间，字符串类型。
    - task_name: 任务名称，字符串类型。
    - runtimes: 运行次数，整数类型。

    返回:
    - 分析结果列表，列表类型。
    """
    try:
        # if True:
        app_logger.debug(f"分析节点{ip} PCIe，时间为：{start_time}")
        analyse = read_analyse_db("PCIe")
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
            value = {}
            tmp = {}
            for device_name in analyse_data_all:

                analyse_data = analyse_data_all[f'{device_name}']

                tmp = analyse.get(tele_one)
                if tmp:
                    if analyse_data.get(tele_one) is not None:
                        one_value = analyse_data.get(tele_one)
                        if isinstance(one_value, float):
                            if one_value.is_integer():
                                one_value = int(one_value)
                        value.update({f"{device_name}": one_value})
                    else:
                        value.update({f"{device_name}": "未采集"})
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
    综合分析节点的性能数据。

    该函数将对节点的CPU、内存、存储、网络和OS配置进行全面分析，并返回分析结果。

    参数:
    - ip: 节点的IP地址，字符串类型。
    - start_time: 分析的开始时间，字符串类型。
    - duration: 分析的持续时间，字符串类型。
    - task_name: 任务名称，字符串类型。
    - runtimes: 运行次数，整数类型。

    返回:
    - 一个字典，包含CPU、内存、存储、网络和OS配置的分析结果。
    """
    try:
        # 记录分析开始的日志信息
        app_logger.debug(f"分析节点{ip} all，时间为：{start_time}")
        # 分别调用不同的分析函数获取分析信息
        cpu_analyse_info = analyse_cpu(ip, start_time, duration, task_name, runtimes)
        memory_analyse_info = analyse_memory(ip, start_time, duration, task_name, runtimes)
        disk_analyse_info = analyse_disk(ip, start_time, duration, task_name, runtimes)
        network_analyse_info = analyse_network(ip, start_time, duration, task_name, runtimes)
        os_info = analyse_os(ip, start_time, duration, task_name, runtimes)
        # 返回包含所有分析结果的字典
        return {
            'CPU': cpu_analyse_info,
            '内存': memory_analyse_info,
            '存储': disk_analyse_info,
            '网络': network_analyse_info,
            'OS配置': os_info,
        }
    except Exception as e:
        # 记录异常错误信息
        app_logger.error(e)
        # 在发生异常时，返回空列表
        return []


def analyse_all_data(ip, start_time, duration, task_name, runtimes):
    """
    综合分析节点的多项性能数据。

    该函数负责协调并行分析节点的CPU、内存、存储、网络、OS配置和PCIE数据。它通过调用
    各个专项数据分析函数来实现。目的是为了提供一个全面的性能分析报告，以帮助识别和
    解决潜在的性能问题。

    参数:
    - ip: 节点的IP地址，用于标识具体分析哪一台服务器。
    - start_time: 分析的开始时间，用于从日志或监控数据中筛选分析时间段。
    - duration: 分析的持续时间，与开始时间一起确定分析的时间范围。
    - task_name: 任务名称，用于在分析过程中标识和组织不同的分析任务。
    - runtimes: 运行次数，表示分析过程中需要执行的循环次数或实验次数。

    返回:
    一个字典，包含了各个专项分析的结果信息。如果分析过程中发生异常，则返回空字典。
    """
    try:
        # 记录分析开始的日志信息，包括分析的节点IP和开始时间。
        app_logger.debug(f"分析节点{ip} all，时间为：{start_time}")

        # 分别调用各个专项数据分析函数，收集分析结果。
        cpu_analyse_info = analyse_cpu_data(ip, start_time, duration, task_name, runtimes)
        memory_analyse_info = analyse_memory_data(ip, start_time, duration, task_name, runtimes)
        disk_analyse_info = analyse_disk_data(ip, start_time, duration, task_name, runtimes)
        network_analyse_info = analyse_network_data(ip, start_time, duration, task_name, runtimes)
        os_info = analyse_os_data(ip, start_time, duration, task_name, runtimes)
        analyse_pcie = analyse_pcie_data(ip, start_time, duration, task_name, runtimes)

        # 将所有专项分析结果组织成字典形式返回。
        return {
            'CPU': cpu_analyse_info,
            '内存': memory_analyse_info,
            '存储': disk_analyse_info,
            '网络': network_analyse_info,
            'OS配置': os_info,
            'PCIe': analyse_pcie
        }
    except Exception as e:
        # 异常处理：记录错误日志并返回空字典。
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


def read_optimization_measure_process(metric_name):
    """
    根据指标获取优化措施
    :param metric_name: usage_user
    :return: {'优化措施': '查看TOP%user的进程，确定是哪些进程消耗的CPU资源过高，并分析进程的资源消耗情况，针对消耗资源占比较大的进程进行单独分析及优化'}
    """
    app_logger.debug(f"读取metric_name对应的优化措施和建议")
    return read_process_optimization_measure_db(metric_name)


def read_optimization_measure_java(metric_name):
    """
    根据指标获取优化措施
    :param metric_name: usage_user
    :return: {'优化措施': '查看TOP%user的进程，确定是哪些进程消耗的CPU资源过高，并分析进程的资源消耗情况，针对消耗资源占比较大的进程进行单独分析及优化'}
    """
    app_logger.debug(f"读取metric_name对应的优化措施和建议")
    return read_java_optimization_measure_db(metric_name)
