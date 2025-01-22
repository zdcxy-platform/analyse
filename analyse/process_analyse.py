from analyse.read_db import read_process_analyse_db, read_java_analyse_db
from task.logmanage import setup_logger

app_logger = setup_logger("进程分析", "./logs/app.log")


def compare_value(metrics_process, key, value):
    """
    根据给定的键和值对比指标，返回对比结果或优化建议。

    :param metrics_process: 包含指标和对比规则的字典
    :param key: 用于对比的指标键
    :param value: 采集到的值，用于和指标对比
    :return: 如果采集值满足对比规则，则返回包含指标、指标描述、优化建议和采集值的字典，否则返回空字典
    """
    try:
        # 根据对比规则进行值的比较
        if metrics_process[key]['对比规则'] == "大于等于":
            if float(value) >= float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }

        elif metrics_process[key]['对比规则'] == "大于":
            if float(value) > float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        elif metrics_process[key]['对比规则'] == "小于等于":
            if float(value) <= float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        elif metrics_process[key]['对比规则'] == "小于":
            if float(value) < float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        elif metrics_process[key]['对比规则'] == "等于":
            if float(value) == float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        else:
            # 如果对比规则不匹配，返回包含采集值的字典
            if value is None:
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': "未采集"
                }
            else:
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': value
                }
        # 如果没有满足的条件，返回空字典
        return {}
    except Exception as e:
        # 记录错误日志并返回包含采集值的字典
        app_logger.error(f"{e}")
        if value is None:
            return {
                '指标': metrics_process[key]['指标'],
                '指标描述': metrics_process[key]['指标描述'],
                '优化建议': metrics_process[key]['优化建议'],
                '采集值': "未采集"
            }
        else:
            return {
                '指标': metrics_process[key]['指标'],
                '指标描述': metrics_process[key]['指标描述'],
                '优化建议': metrics_process[key]['优化建议'],
                '采集值': value
            }


def analyse_process(data):
    """
    分析进程数据并返回分析结果。

    该函数根据提供的数据和预定义的进程分析指标，对数据进行分析，生成并返回分析结果。

    参数:
    - data: 包含进程数据的字典。

    返回:
    - 一个字典，包含根据进程数据生成的分析结果。
    """
    # 初始化返回结果为空字典
    return_result = {}

    # 如果输入数据为空，则直接返回空结果
    if not data:
        return return_result

    # 从数据库中读取进程分析指标
    metrics_process = read_process_analyse_db()

    # 如果进程分析指标为空，则直接返回空结果
    if not metrics_process:
        return return_result

    # 遍历每个进程分析指标
    for key in metrics_process:
        # 处理特定的进程指标
        if key in ['%wait', '%system', '%user', 'cswch/s', 'nvcswch/s', '%MEM', 'majflt/s', 'minflt/s', 'KB_wr/s',
                   'KB_rd/s']:
            key_value = data[metrics_process[key]['分类']]
            if key_value:
                one_result = compare_value(metrics_process, key, data[metrics_process[key]['分类']][0][key])
                if one_result:
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(one_result)
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(one_result)

        # 处理时间相关的进程指标
        if key in ['%time', 'seconds/s', 'usecs/call', 'call']:
            key_value = data[metrics_process[key]['分类']]
            if key_value:
                if return_result.get(metrics_process[key]['分类']):
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']]
                    })
                else:
                    return_result[metrics_process[key]['分类']] = []
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']]
                    })

        # 处理I/O操作相关的进程指标
        if key in ['读操作次数', '写操作次数', '读IOPS', '写IOPS', '读吞吐率', '写吞吐率']:
            key_value = data[metrics_process[key]['分类']]
            if key_value:
                if return_result.get(metrics_process[key]['分类']):
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']][key]
                    })
                else:
                    return_result[metrics_process[key]['分类']] = []
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']][key]
                    })

        # 处理特定的磁盘I/O指标
        if key in ['Reads_Queued', 'Read_Dispatches', 'Read_Merges', 'Writes_Queued', 'Write_Dispatches',
                   'Write_Merges', 'BLKavg']:
            key_value = data[metrics_process[key]['分类']]
            if key_value:
                i_value = []
                for i in key_value:
                    i_value.append({i['DEV']: i[key]})

                if return_result.get(metrics_process[key]['分类']):
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'],
                        '采集值': i_value
                    })
                else:
                    return_result[metrics_process[key]['分类']] = []
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'],
                        '采集值': i_value
                    })

    # 返回分析结果
    return return_result


def compare_value_all(metrics_process, key, value):
    """
    根据给定的键和值，从metrics_process中构建一个新的字典，并返回。

    :param metrics_process: 包含多个指标及其信息的字典
    :param key: 指标在metrics_process中的键
    :param value: 需要比较或记录的值
    :return: 包含指标、指标描述、优化建议和采集值的新字典，或者在发生错误时返回空字典
    """
    try:
        # 从metrics_process中提取与key对应的信息，并结合提供的value构建新的字典
        return {
            '指标': metrics_process[key]['指标'],
            '指标描述': metrics_process[key]['指标描述'],
            # '优化建议': metrics_process[key]['优化建议'],
            '采集值': float(value)
        }
    except Exception as e:
        # 在发生异常时记录错误信息，并返回空字典
        app_logger.error(f"{e}")
        return {}


def analyse_process_all(data):
    """
    分析并处理所有数据，根据给定的指标进行比较和优化建议的生成。

    参数:
    data (dict): 包含各种指标数据的字典。

    返回:
    dict: 包含分析结果和优化建议的字典。
    """
    # 初始化返回结果为空字典
    return_result = {}

    # 如果输入数据为空，则直接返回空结果
    if not data:
        return return_result

    # 从数据库中读取进程分析指标
    metrics_process = read_process_analyse_db()

    # 如果指标数据为空，则直接返回空结果
    if not metrics_process:
        return return_result

    # 遍历每个指标进行分析
    for key in metrics_process:
        # 处理特定的指标类别
        if key in ['%wait', '%system', '%user', 'cswch/s', 'nvcswch/s', '%MEM', 'majflt/s', 'minflt/s', 'KB_wr/s',
                   'KB_rd/s']:
            key_value = data[metrics_process[key]['分类']]
            # 如果当前指标的数据存在，则进行比较分析
            if key_value:
                one_result = compare_value_all(metrics_process, key, data[metrics_process[key]['分类']][0][key])
                # 如果比较结果存在，则添加到返回结果中
                if one_result:
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(one_result)
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(one_result)

        # 处理另一类指标
        if key in ['%time', 'seconds/s', 'usecs/call', 'call']:
            key_value = data[metrics_process[key]['分类']]
            if key_value:
                # 根据指标类别添加结果到返回结果中
                if return_result.get(metrics_process[key]['分类']):
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        # '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']]
                    })
                else:
                    return_result[metrics_process[key]['分类']] = []
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        # '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']]
                    })

        # 处理存储操作类指标
        if key in ['读操作次数', '写操作次数', '读IOPS', '写IOPS', '读吞吐率', '写吞吐率']:
            key_value = data[metrics_process[key]['分类']]
            if key_value:
                # 根据指标类别添加结果到返回结果中
                if return_result.get(metrics_process[key]['分类']):
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        # '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']][key]
                    })
                else:
                    return_result[metrics_process[key]['分类']] = []
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        # '优化建议': metrics_process[key]['优化建议'],
                        '采集值': data[metrics_process[key]['分类']][key]
                    })

        # 处理与磁盘操作相关的指标
        if key in ['Reads_Queued', 'Read_Dispatches', 'Read_Merges', 'Writes_Queued', 'Write_Dispatches',
                   'Write_Merges', 'BLKavg']:
            key_value = data[metrics_process[key]['分类']]
            if key_value:
                i_value = []
                for i in key_value:
                    i_value.append({i['DEV']: i[key]})

                # 根据指标类别添加结果到返回结果中
                if return_result.get(metrics_process[key]['分类']):
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        # '优化建议': metrics_process[key]['优化建议'],
                        '采集值': i_value
                    })
                else:
                    return_result[metrics_process[key]['分类']] = []
                    return_result[metrics_process[key]['分类']].append({
                        '指标': metrics_process[key]['指标'],
                        '指标描述': metrics_process[key]['指标描述'],
                        # '优化建议': metrics_process[key]['优化建议'],
                        '采集值': i_value
                    })

    # 返回最终的分析结果
    return return_result


def analyse_java(data):
    """
    分析Java性能数据并返回分析结果。

    该函数根据提供的数据和预定义的Java性能指标，对比分析数据中的值，并返回满足条件的分析结果。

    参数:
    - data: 包含性能数据的字典，用于分析。

    返回:
    - return_result: 分析结果的字典，包含满足条件的性能指标。
    """
    # 初始化返回结果为空字典
    return_result = {
    }

    # 如果输入数据为空，则直接返回空的分析结果
    if not data:
        return return_result

    # 读取Java性能分析的指标数据
    metrics_java = read_java_analyse_db()

    # 如果Java性能指标数据为空，则直接返回空的分析结果
    if not metrics_java:
        return return_result

    # 遍历每个Java性能指标
    for key in metrics_java:
        # 对于特定的性能指标（如'%user'），进行特殊的处理逻辑
        if key in ['%user']:
            # 从数据中获取当前性能指标的值
            key_value = data[metrics_java[key]['分类']]
            # 如果当前性能指标的值存在
            if key_value:
                # 比较性能指标的值与预定义的阈值，生成比较结果
                one_result = compare_value(metrics_java, key, data[metrics_java[key]['分类']][0].get(key))
                # 如果比较结果满足条件
                if one_result:
                    # 如果当前分类已经存在于返回结果中，则追加比较结果
                    if return_result.get(metrics_java[key]['分类']):
                        return_result[metrics_java[key]['分类']].append(one_result)
                    # 否则，创建新的列表存储比较结果
                    else:
                        return_result[metrics_java[key]['分类']] = []
                        return_result[metrics_java[key]['分类']].append(one_result)
        # 对于其他性能指标，执行通用的处理逻辑
        else:
            # 从数据中获取当前性能指标的值
            key_value = data[metrics_java[key]['分类']]
            # 如果当前性能指标的值存在
            if key_value:
                # 比较性能指标的值与预定义的阈值，生成比较结果
                one_result = compare_value(metrics_java, key, data[metrics_java[key]['分类']].get(key))
                # 如果比较结果满足条件
                if one_result:
                    # 如果当前分类已经存在于返回结果中，则追加比较结果
                    if return_result.get(metrics_java[key]['分类']):
                        return_result[metrics_java[key]['分类']].append(one_result)
                    # 否则，创建新的列表存储比较结果
                    else:
                        return_result[metrics_java[key]['分类']] = []
                        return_result[metrics_java[key]['分类']].append(one_result)

    # 返回最终的分析结果
    return return_result


def analyse_java_all(data):
    """
    分析Java性能指标数据并返回分析结果。

    该函数根据提供的数据和预定义的Java性能指标进行匹配和分析，生成并返回一个包含性能指标分析结果的字典。
    如果输入数据为空或没有匹配的性能指标，则返回一个空字典。

    参数:
    data (dict): 包含性能指标数据的字典。

    返回:
    dict: 包含分析结果的字典，格式根据匹配到的指标动态生成。
    """
    # 初始化返回结果为空字典
    return_result = {}

    # 如果输入数据为空，则直接返回空的分析结果
    if not data:
        return return_result

    # 从数据库中读取Java性能指标配置
    metrics_java = read_java_analyse_db()

    # 如果没有从数据库中读取到任何指标配置，则直接返回空的分析结果
    if not metrics_java:
        return return_result

    # 遍历所有指标配置，对输入数据进行分析
    for key in metrics_java:
        # 处理用户百分比指标
        if key in ['%user']:
            key_value = data[metrics_java[key]['分类']]
            if key_value:
                one_result = compare_value_all(metrics_java, key, data[metrics_java[key]['分类']][0][key])
                if one_result:
                    if return_result.get(metrics_java[key]['分类']):
                        return_result[metrics_java[key]['分类']].append(one_result)
                    else:
                        return_result[metrics_java[key]['分类']] = []
                        return_result[metrics_java[key]['分类']].append(one_result)
        else:
            key_value = data[metrics_java[key]['分类']]
            if key_value:
                tmp_value = data[metrics_java[key]['分类']].get(key)
                if tmp_value is None:
                    tmp_value = "未采集"
                if return_result.get(metrics_java[key]['分类']):
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        # '优化建议': metrics_java[key]['优化建议'],
                        '采集值': tmp_value
                    })
                else:
                    return_result[metrics_java[key]['分类']] = []
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        # '优化建议': metrics_java[key]['优化建议'],
                        '采集值': tmp_value
                    })

        # 处理特定的读写操作性能指标
        if key in ['读操作次数', '写操作次数', '读IOPS', '写IOPS', '读吞吐率', '写吞吐率']:
            key_value = data[metrics_java[key]['分类']]
            if key_value:
                if return_result.get(metrics_java[key]['分类']):
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        # '优化建议': metrics_java[key]['优化建议'],
                        '采集值': data[metrics_java[key]['分类']][key]
                    })
                else:
                    return_result[metrics_java[key]['分类']] = []
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        # '优化建议': metrics_java[key]['优化建议'],
                        '采集值': data[metrics_java[key]['分类']][key]
                    })

    # 返回分析结果
    return return_result
