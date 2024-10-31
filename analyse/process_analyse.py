from analyse.read_db import read_process_analyse_db, read_java_analyse_db
from task.logmanage import setup_logger

app_logger = setup_logger("进程分析", "./logs/app.log")


def compare_value(metrics_process, key, value):
    """

    :param metrics_process:
    :param key:
    :param value:
    :return:
    """
    try:
        if metrics_process[key]['对比规则'] == "大于等于":
            if float(value) >= float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }

        elif metrics_process[key]['指标'] == "大于":
            if float(value) > float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        elif metrics_process[key]['指标'] == "小于等于":
            if float(value) <= float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        elif metrics_process[key]['指标'] == "小于":
            if float(value) < float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        elif metrics_process[key]['指标'] == "等于":
            if float(value) == float(metrics_process[key]['对比值']):
                return {
                    '指标': metrics_process[key]['指标'],
                    '指标描述': metrics_process[key]['指标描述'],
                    '优化建议': metrics_process[key]['优化建议'],
                    '采集值': float(value)
                }
        else:
            return {
                '指标': metrics_process[key]['指标'],
                '指标描述': metrics_process[key]['指标描述'],
                '优化建议': metrics_process[key]['优化建议'],
                '采集值': value
            }
        return {}
    except Exception as e:
        app_logger.error(f"{e}")
        return {
            '指标': metrics_process[key]['指标'],
            '指标描述': metrics_process[key]['指标描述'],
            '优化建议': metrics_process[key]['优化建议'],
            '采集值': value
        }


def analyse_process(data):
    return_result = {
    }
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
    return return_result


def compare_value_all(metrics_process, key, value):
    """

    :param metrics_process:
    :param key:
    :param value:
    :return:
    """
    try:
        return {
            '指标': metrics_process[key]['指标'],
            '指标描述': metrics_process[key]['指标描述'],
            '优化建议': metrics_process[key]['优化建议'],
            '采集值': float(value)
        }
    except Exception as e:
        app_logger.error(f"{e}")
        return {}


def analyse_process_all(data):
    return_result = {
    }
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
    return return_result


def analyse_java(data):
    return_result = {
    }
    if not data:
        return return_result
    metrics_java = read_java_analyse_db()
    # print(metrics_java)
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


def analyse_java_all(data):
    return_result = {
    }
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
                if return_result.get(metrics_java[key]['分类']):
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        '优化建议': metrics_java[key]['优化建议'],
                        '采集值': data[metrics_java[key]['分类']]
                    })
                else:
                    return_result[metrics_java[key]['分类']] = []
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        '优化建议': metrics_java[key]['优化建议'],
                        '采集值': data[metrics_java[key]['分类']]
                    })

        if key in ['读操作次数', '写操作次数', '读IOPS', '写IOPS', '读吞吐率', '写吞吐率']:
            key_value = data[metrics_java[key]['分类']]
            if key_value:
                if return_result.get(metrics_java[key]['分类']):
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        '优化建议': metrics_java[key]['优化建议'],
                        '采集值': data[metrics_java[key]['分类']][key]
                    })
                else:
                    return_result[metrics_java[key]['分类']] = []
                    return_result[metrics_java[key]['分类']].append({
                        '指标': metrics_java[key]['指标'],
                        '指标描述': metrics_java[key]['指标描述'],
                        '优化建议': metrics_java[key]['优化建议'],
                        '采集值': data[metrics_java[key]['分类']][key]
                    })
    return return_result
