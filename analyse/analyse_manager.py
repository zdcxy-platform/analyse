from analyse.read_influxdb2 import cpu_influxdb2, context_switches_influxdb2, memory_influxdb2, disk_influxdb2,network_influxdb2
from task.logmanage import setup_logger, read_db_config
import pymysql
from analyse.read_db import read_analyse_db

app_logger = setup_logger("analyse_cpu", "./logs/app.log")


def analyse_cpu(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:
    """
    app_logger.debug(f"分析节点{ip}，时间为：{start_time}")
    analyse = read_analyse_db("CPU")
    cpu_info = cpu_influxdb2(ip, start_time)
    context_switches_info = context_switches_influxdb2(ip, start_time)
    analyse_data = cpu_info
    analyse_data.update(context_switches_info)
    return_result = []
    for tele_one in analyse_data:
        tmp = analyse.get(tele_one)
        if (tmp):
            if tmp.get("matching_rule") == "大于":
                if float(analyse_data.get(tele_one)) > float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "大于等于":
                if float(analyse_data.get(tele_one)) >= float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "小于":
                if float(analyse_data.get(tele_one)) < float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "小于等于":
                if float(analyse_data.get(tele_one)) <= float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "等于":
                if float(analyse_data.get(tele_one)) == float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "不等于":
                if float(analyse_data.get(tele_one)) != float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            else:
                tmp.update({'value': analyse_data.get(tele_one)})
                return_result.append(tmp)
    return return_result


def analyse_memory(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:
    """
    app_logger.debug(f"分析节点{ip}，时间为：{start_time}")
    analyse = read_analyse_db("内存")
    analyse_data = memory_influxdb2(ip, start_time)
    return_result = []
    for tele_one in analyse_data:
        tmp = analyse.get(tele_one)
        if (tmp):
            if tmp.get("matching_rule") == "大于":
                if float(analyse_data.get(tele_one)) > float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "大于等于":
                if float(analyse_data.get(tele_one)) >= float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "小于":
                if float(analyse_data.get(tele_one)) < float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "小于等于":
                if float(analyse_data.get(tele_one)) <= float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "等于":
                if float(analyse_data.get(tele_one)) == float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            elif tmp.get("matching_rule") == "不等于":
                if float(analyse_data.get(tele_one)) != float(tmp.get("comparison_value")):
                    tmp.update({'value': analyse_data.get(tele_one)})
                    return_result.append(tmp)
            else:
                tmp.update({'value': analyse_data.get(tele_one)})
                return_result.append(tmp)

    return return_result


def analyse_disk(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:
    """
    app_logger.debug(f"分析节点{ip}，时间为：{start_time}")
    analyse = read_analyse_db("存储")
    analyse_data_all = disk_influxdb2(ip, start_time)
    return_result = []
    for tele_one in analyse:
        value = {}
        for device_name in analyse_data_all:
            analyse_data = analyse_data_all[f'{device_name}']
            analyse_data.get(tele_one)
            tmp = analyse.get(tele_one)
            if analyse_data.get(tele_one):
                if tmp.get("matching_rule") == "大于":
                    if float(analyse_data.get(tele_one)) > float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})
                elif tmp.get("matching_rule") == "大于等于":
                    if float(analyse_data.get(tele_one)) >= float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "小于":
                    if float(analyse_data.get(tele_one)) < float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "小于等于":
                    if float(analyse_data.get(tele_one)) <= float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "等于":
                    if float(analyse_data.get(tele_one)) == float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "不等于":
                    if float(analyse_data.get(tele_one)) != float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                else:
                    value.update({f"{device_name}": analyse_data.get(tele_one)})
        tmp.update({'value': value})
        return_result.append(tmp)

    return return_result


def analyse_network(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:
    """
    app_logger.debug(f"分析节点{ip}，时间为：{start_time}")
    analyse = read_analyse_db("网络")
    analyse_data_all = network_influxdb2(ip, start_time)
    return_result = []
    for tele_one in analyse:
        value = {}
        for device_name in analyse_data_all:
            analyse_data = analyse_data_all[f'{device_name}']
            analyse_data.get(tele_one)
            tmp = analyse.get(tele_one)
            if analyse_data.get(tele_one):
                if tmp.get("matching_rule") == "大于":
                    if float(analyse_data.get(tele_one)) > float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})
                elif tmp.get("matching_rule") == "大于等于":
                    if float(analyse_data.get(tele_one)) >= float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "小于":
                    if float(analyse_data.get(tele_one)) < float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "小于等于":
                    if float(analyse_data.get(tele_one)) <= float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "等于":
                    if float(analyse_data.get(tele_one)) == float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                elif tmp.get("matching_rule") == "不等于":
                    if float(analyse_data.get(tele_one)) != float(tmp.get("comparison_value")):
                        value.update({f"{device_name}": analyse_data.get(tele_one)})

                else:
                    value.update({f"{device_name}": analyse_data.get(tele_one)})
        tmp.update({'value': value})
        return_result.append(tmp)

    return return_result

