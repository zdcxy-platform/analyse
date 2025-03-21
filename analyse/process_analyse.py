import traceback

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
        if metrics_process[key]['对比规则'] == "大于等于":
            if float(value) >= float(metrics_process[key]['对比值']):
                return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'], '采集值': float(value)}
        elif metrics_process[key]['对比规则'] == "大于":
            if float(value) > float(metrics_process[key]['对比值']):
                return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'], '采集值': float(value)}
        elif metrics_process[key]['对比规则'] == "小于等于":
            if float(value) <= float(metrics_process[key]['对比值']):
                return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'], '采集值': float(value)}
        elif metrics_process[key]['对比规则'] == "小于":
            if float(value) < float(metrics_process[key]['对比值']):
                return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'], '采集值': float(value)}
        elif metrics_process[key]['对比规则'] == "等于":
            if float(value) == float(metrics_process[key]['对比值']):
                return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'], '采集值': float(value)}
        else:
            if value is None:
                return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'], '采集值': "未采集"}
            else:
                return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                        '优化建议': metrics_process[key]['优化建议'], '采集值': value}
        return {}
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"{e}")
        if value is None:
            return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'], '采集值': "未采集"}
        else:
            return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'], '采集值': value}


def analyse_process(data):
    """
    分析进程数据并返回分析结果。
    该函数根据提供的数据和预定义的进程分析指标，对数据进行分析，生成并返回分析结果。
    参数:
    - data: 包含进程数据的字典。
    返回:
    - 一个字典，包含根据进程数据生成的分析结果。
    """
    try:
        return_result = {}
        if not data:
            return return_result
        metrics_process = read_process_analyse_db()
        if not metrics_process:
            return return_result
        for key in metrics_process:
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
            if key in ['%time', 'seconds/s', 'usecs/call', 'call']:
                key_value = data[metrics_process[key]['分类']]
                if key_value:
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '优化建议': metrics_process[key]['优化建议'],
                             '采集值': data[metrics_process[key]['分类']]})
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '优化建议': metrics_process[key]['优化建议'],
                             '采集值': data[metrics_process[key]['分类']]})
            if key in ['读操作次数', '写操作次数', '读IOPS', '写IOPS', '读吞吐率', '写吞吐率']:
                key_value = data[metrics_process[key]['分类']]
                if key_value:
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '优化建议': metrics_process[key]['优化建议'],
                             '采集值': data[metrics_process[key]['分类']][key]})
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '优化建议': metrics_process[key]['优化建议'],
                             '采集值': data[metrics_process[key]['分类']][key]})
            if key in ['Reads_Queued', 'Read_Dispatches', 'Read_Merges', 'Writes_Queued', 'Write_Dispatches',
                       'Write_Merges', 'BLKavg']:
                key_value = data[metrics_process[key]['分类']]
                if key_value:
                    i_value = []
                    for i in key_value:
                        i_value.append({i['DEV']: i[key]})
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '优化建议': metrics_process[key]['优化建议'], '采集值': i_value})
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '优化建议': metrics_process[key]['优化建议'], '采集值': i_value})
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(str(e))
        return {}


def compare_value_all(metrics_process, key, value):
    """
    根据给定的键和值，从metrics_process中构建一个新的字典，并返回。
    :param metrics_process: 包含多个指标及其信息的字典
    :param key: 指标在metrics_process中的键
    :param value: 需要比较或记录的值
    :return: 包含指标、指标描述、优化建议和采集值的新字典，或者在发生错误时返回空字典
    """
    try:
        return {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                '采集值': float(value)}
    except Exception as e:
        traceback.print_exc()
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
    try:
        return_result = {}
        if not data:
            return return_result
        metrics_process = read_process_analyse_db()
        if not metrics_process:
            return return_result
        for key in metrics_process:
            if key in ['%wait', '%system', '%user', 'cswch/s', 'nvcswch/s', '%MEM', 'majflt/s', 'minflt/s', 'KB_wr/s',
                       'KB_rd/s']:
                key_value = data[metrics_process[key]['分类']]
                if key_value:
                    one_result = compare_value_all(metrics_process, key, data[metrics_process[key]['分类']][0][key])
                    if one_result:
                        if return_result.get(metrics_process[key]['分类']):
                            return_result[metrics_process[key]['分类']].append(one_result)
                        else:
                            return_result[metrics_process[key]['分类']] = []
                            return_result[metrics_process[key]['分类']].append(one_result)
            if key in ['%time', 'seconds/s', 'usecs/call', 'call']:
                key_value = data[metrics_process[key]['分类']]
                if key_value:
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '采集值': data[metrics_process[key]['分类']]})
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '采集值': data[metrics_process[key]['分类']]})
            if key in ['读操作次数', '写操作次数', '读IOPS', '写IOPS', '读吞吐率', '写吞吐率']:
                key_value = data[metrics_process[key]['分类']]
                if key_value:
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '采集值': data[metrics_process[key]['分类']][key]})
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '采集值': data[metrics_process[key]['分类']][key]})
            if key in ['Reads_Queued', 'Read_Dispatches', 'Read_Merges', 'Writes_Queued', 'Write_Dispatches',
                       'Write_Merges', 'BLKavg']:
                key_value = data[metrics_process[key]['分类']]
                if key_value:
                    i_value = []
                    for i in key_value:
                        i_value.append({i['DEV']: i[key]})
                    if return_result.get(metrics_process[key]['分类']):
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '采集值': i_value})
                    else:
                        return_result[metrics_process[key]['分类']] = []
                        return_result[metrics_process[key]['分类']].append(
                            {'指标': metrics_process[key]['指标'], '指标描述': metrics_process[key]['指标描述'],
                             '采集值': i_value})
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"{e}")
        return {}


def analyse_java(data):
    """
    分析Java性能数据并返回分析结果。
    该函数根据提供的数据和预定义的Java性能指标，对比分析数据中的值，并返回满足条件的分析结果。
    参数:
    - data: 包含性能数据的字典，用于分析。
    返回:
    - return_result: 分析结果的字典，包含满足条件的性能指标。
    """
    try:
        return_result = {}
        if not data:
            return return_result
        metrics_java = read_java_analyse_db()
        if not metrics_java:
            return return_result
        for key in metrics_java:
            if key in ['%user']:
                key_value = data[metrics_java[key]['分类']]
                if key_value:
                    one_result = compare_value(metrics_java, key, data[metrics_java[key]['分类']][0].get(key))
                    if one_result:
                        if return_result.get(metrics_java[key]['分类']):
                            return_result[metrics_java[key]['分类']].append(one_result)
                        else:
                            return_result[metrics_java[key]['分类']] = []
                            return_result[metrics_java[key]['分类']].append(one_result)
            else:
                key_value = data[metrics_java[key]['分类']]
                if key_value:
                    one_result = compare_value(metrics_java, key, data[metrics_java[key]['分类']].get(key))
                    if one_result:
                        if return_result.get(metrics_java[key]['分类']):
                            return_result[metrics_java[key]['分类']].append(one_result)
                        else:
                            return_result[metrics_java[key]['分类']] = []
                            return_result[metrics_java[key]['分类']].append(one_result)
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(f"An error occurred: {str(e)}")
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
    try:
        return_result = {}
        if not data:
            return return_result
        metrics_java = read_java_analyse_db()
        if not metrics_java:
            return return_result
        for key in metrics_java:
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
                        return_result[metrics_java[key]['分类']].append(
                            {'指标': metrics_java[key]['指标'], '指标描述': metrics_java[key]['指标描述'],
                             '采集值': tmp_value})
                    else:
                        return_result[metrics_java[key]['分类']] = []
                        return_result[metrics_java[key]['分类']].append(
                            {'指标': metrics_java[key]['指标'], '指标描述': metrics_java[key]['指标描述'],
                             '采集值': tmp_value})
            if key in ['读操作次数', '写操作次数', '读IOPS', '写IOPS', '读吞吐率', '写吞吐率']:
                key_value = data[metrics_java[key]['分类']]
                if key_value:
                    if return_result.get(metrics_java[key]['分类']):
                        return_result[metrics_java[key]['分类']].append(
                            {'指标': metrics_java[key]['指标'], '指标描述': metrics_java[key]['指标描述'],
                             '采集值': data[metrics_java[key]['分类']][key]})
                    else:
                        return_result[metrics_java[key]['分类']] = []
                        return_result[metrics_java[key]['分类']].append(
                            {'指标': metrics_java[key]['指标'], '指标描述': metrics_java[key]['指标描述'],
                             '采集值': data[metrics_java[key]['分类']][key]})
        return return_result
    except Exception as e:
        traceback.print_exc()
        # 记录其他异常错误
        app_logger.error(f"analyse_java_all: {str(e)}")
        return []
