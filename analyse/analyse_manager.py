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
        return True
    return False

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
        except ValueError:
            # 如果转换为浮点数失败，记录错误
            app_logger.error("数值转换失败")
    return False



def analyse_cpu(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    # print(start_time)
    # print(type(start_time))
    try:
        app_logger.debug(f"分析节点{ip}CPU，时间为：{start_time}")
        analyse = read_analyse_db("CPU")
        cpu_info = cpu_influxdb2(ip, start_time,duration)
        analyse_data = cpu_info

        return_result = []
        if analyse_data.get('error'):
            return []
        for tele_one in analyse_data:
            tmp = analyse.get(tele_one)
            if (tmp):
                perform_comparison_cpu_value = perform_comparison_cpu(tmp, analyse_data, tele_one)
                if perform_comparison_cpu_value:
                    return_result.append(perform_comparison_cpu_value)
            # if (tmp):
            #     try:
            #         del tmp["分类"]
            #         if tmp.get("对比规则") == "大于":
            #             if float(analyse_data.get(tele_one)) > float(tmp.get("对比值")):
            #                 value = analyse_data.get(tele_one)
            #                 if value is None:
            #                     pass
            #                 else:
            #                     if 'usage' in tmp.get('指标'):
            #                         tmp.update({'采集值': f"{value}%"})
            #                         tmp["对比值"] = f"{tmp.get('对比值')}%"
            #                     else:
            #                         tmp.update({'采集值': value})
            #                     del tmp["对比值"]
            #                     del tmp["对比规则"]
            #                     return_result.append(tmp)
            #         elif tmp.get("对比规则") == "大于等于":
            #             if float(analyse_data.get(tele_one)) >= float(tmp.get("对比值")):
            #                 value = analyse_data.get(tele_one)
            #                 if value is None:
            #                     pass
            #                 else:
            #                     if 'usage' in tmp.get('指标'):
            #                         tmp.update({'采集值': f"{value}%"})
            #                         tmp["对比值"] = f"{tmp.get('对比值')}%"
            #                     else:
            #                         tmp.update({'采集值': value})
            #                     del tmp["对比值"]
            #                     del tmp["对比规则"]
            #                     return_result.append(tmp)
            #         elif tmp.get("对比规则") == "小于":
            #             if float(analyse_data.get(tele_one)) < float(tmp.get("对比值")):
            #                 value = analyse_data.get(tele_one)
            #                 if value is None:
            #                     pass
            #                 else:
            #                     if 'usage' in tmp.get('指标'):
            #                         tmp.update({'采集值': f"{value}%"})
            #                         tmp["对比值"] = f"{tmp.get('对比值')}%"
            #                     else:
            #                         tmp.update({'采集值': value})
            #                     del tmp["对比值"]
            #                     del tmp["对比规则"]
            #                     return_result.append(tmp)
            #         elif tmp.get("对比规则") == "小于等于":
            #             if float(analyse_data.get(tele_one)) <= float(tmp.get("对比值")):
            #                 value = analyse_data.get(tele_one)
            #                 if value is None:
            #                     pass
            #                 else:
            #                     if 'usage' in tmp.get('指标'):
            #                         tmp.update({'采集值': f"{value}%"})
            #                         tmp["对比值"] = f"{tmp.get('对比值')}%"
            #                     else:
            #                         tmp.update({'采集值': value})
            #                     del tmp["对比值"]
            #                     del tmp["对比规则"]
            #                     return_result.append(tmp)
            #         elif tmp.get("对比规则") == "等于":
            #             if float(analyse_data.get(tele_one)) == float(tmp.get("对比值")):
            #                 value = analyse_data.get(tele_one)
            #                 if value is None:
            #                     pass
            #                 else:
            #                     if 'usage' in tmp.get('指标'):
            #                         tmp.update({'采集值': f"{value}%"})
            #                         tmp["对比值"] = f"{tmp.get('对比值')}%"
            #                     else:
            #                         tmp.update({'采集值': value})
            #                     del tmp["对比值"]
            #                     del tmp["对比规则"]
            #                     return_result.append(tmp)
            #         elif tmp.get("对比规则") == "不等于":
            #             if float(analyse_data.get(tele_one)) != float(tmp.get("对比值")):
            #                 value = analyse_data.get(tele_one)
            #                 if value is None:
            #                     pass
            #                 else:
            #                     if 'usage' in tmp.get('指标'):
            #                         tmp.update({'采集值': f"{value}%"})
            #                         tmp["对比值"] = f"{tmp.get('对比值')}%"
            #                     else:
            #                         tmp.update({'采集值': value})
            #         elif tmp.get("对比规则") == "所有":

            #             value = analyse_data.get(tele_one)
            #             if value is None:
            #                 pass
            #             else:
            #                 if 'usage' in tmp.get('指标'):
            #                     tmp.update({'采集值': f"{value}%"})
            #                     tmp["对比值"] = f"{tmp.get('对比值')}%"
            #                 else:
            #                     tmp.update({'采集值': value})
            #                 del tmp["对比值"]
            #                 del tmp["对比规则"]
            #                 return_result.append(tmp)
            #         else:
            #             pass
            #     except Exception as e:
            #         app_logger.error(e)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return []


def analyse_cpu_data(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    # print(start_time)
    # print(type(start_time))
    try:
        app_logger.debug(f"分析节点{ip}CPU，时间为：{start_time}")
        analyse = read_analyse_db("CPU")
        cpu_info = cpu_influxdb2(ip, start_time, duration)
        analyse_data = cpu_info
        node_data_insert_db(ip, 'CPU', start_time, analyse_data, duration, task_name, runtimes)


        analyse_all_data = []
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            tmp_all = {}
            if (tmp):
                value = analyse_data.get(tele_one)
                if value is None:
                    tmp.update({'采集值': "未采集"})
                else:
                    if 'usage' in tmp.get('指标'):
                        tmp.update({'采集值': f"{value}%"})
                        tmp["对比值"] = f"{tmp.get('对比值')}%"
                    else:
                        tmp.update({'采集值': value})
                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data.append(tmp_all)
            else:
                tmp.update({'采集值': "未采集"})
                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data.append(tmp_all)
        # print(analyse_all_data)
        return analyse_all_data
    except Exception as e:
        app_logger.error(e)
        return []



def analyse_memory(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    # print(start_time)
    # print(type(start_time))
    try:
        app_logger.debug(f"分析节点{ip}内存，时间为：{start_time}")
        analyse = read_analyse_db("内存")
        memory_info = memory_influxdb2(ip, start_time, duration)
        analyse_data = memory_info
        return_result = []
        if analyse_data.get('error'):
            return []
        for tele_one in analyse_data:
            tmp = analyse.get(tele_one)
            if (tmp):
                del tmp["分类"]
                value = analyse_data.get(tele_one)
                if value is None:
                    pass
                else:
                    try:
                        if tmp.get("对比规则") == "大于":
                            if float(analyse_data.get(tele_one)) > float(tmp.get("对比值")):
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
                                return_result.append(tmp)
                        elif tmp.get("对比规则") == "大于等于":
                            if float(analyse_data.get(tele_one)) >= float(tmp.get("对比值")):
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
                                return_result.append(tmp)
                        elif tmp.get("对比规则") == "小于":
                            if float(analyse_data.get(tele_one)) < float(tmp.get("对比值")):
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
                                return_result.append(tmp)
                        elif tmp.get("对比规则") == "小于等于":
                            if float(analyse_data.get(tele_one)) <= float(tmp.get("对比值")):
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
                                return_result.append(tmp)
                        elif tmp.get("对比规则") == "等于":
                            if float(analyse_data.get(tele_one)) == float(tmp.get("对比值")):
                                # value = analyse_data.get(tele_one)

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
                                return_result.append(tmp)
                        elif tmp.get("对比规则") == "不等于":
                            if float(analyse_data.get(tele_one)) != float(tmp.get("对比值")):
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
                                return_result.append(tmp)
                        elif tmp.get("对比规则") == "所有":
                            # value = analyse_data.get(tele_one)

                            if (tmp.get('指标') == "available_percent") | (tmp.get('指标') == "used_percent") | (
                                    tmp.get('指标') == "available_percent") | (tmp.get('指标') == "swpcad100") | (
                                    tmp.get('指标') == "swapused"):

                                tmp.update({'采集值': f"{value}%"})
                                tmp["对比值"] = f"{tmp.get('对比值')}%"

                            elif (tmp.get('指标') == "free") | (tmp.get('指标') == "used") | (tmp.get('指标') == "swpcad"):
                                tmp.update({'采集值': convert_bytes2(value)})
                            else:
                                tmp.update({'采集值': value})
                            del tmp["对比值"]
                            del tmp["对比规则"]
                            return_result.append(tmp)
                        else:
                            pass
                    except Exception as e:
                        app_logger.error(e)

        return return_result
    except Exception as e:
        app_logger.error(e)
        return []


def analyse_memory_data(ip, start_time, duration, task_name, runtimes):
    """

    :param ip:
    :param start_time:
    :return:
    """
    # print(start_time)
    # print(type(start_time))
    try:
        app_logger.debug(f"分析节点{ip}内存，时间为：{start_time}")
        analyse = read_analyse_db("内存")
        memory_info = memory_influxdb2(ip, start_time, duration)
        analyse_data = memory_info
        node_data_insert_db(ip, '内存', start_time, analyse_data, duration, task_name, runtimes)

        analyse_all_data = []
        return_result = []
        for tele_one in analyse:
            tmp = analyse.get(tele_one)
            tmp_all = {}
            if (tmp):
                value = analyse_data.get(tele_one)
                if value is None:
                    tmp.update({'采集值': "未采集"})
                else:

                    if (tmp.get('指标') == "available_percent") | (tmp.get('指标') == "used_percent") | (
                            tmp.get('指标') == "available_percent") | (tmp.get('指标') == "swpcad100") | (
                            tmp.get('指标') == "swapused"):

                        tmp.update({'采集值': f"{value}%"})
                        tmp["对比值"] = f"{tmp.get('对比值')}%"

                    elif (tmp.get('指标') == "free") | (tmp.get('指标') == "used") | (tmp.get('指标') == "swpcad"):
                        tmp.update({'采集值': convert_bytes2(value)})
                    else:
                        tmp.update({'采集值': value})
                    return_result.append(tmp)

                tmp_all = copy.deepcopy(tmp)
                del tmp_all["对比值"]
                del tmp_all["对比规则"]
                del tmp_all["优化建议"]
                analyse_all_data.append(tmp_all)
        # print(analyse_all_data)
        return analyse_all_data
    except Exception as e:
        app_logger.error(e)
        return []



def convert_bytes(num):
    num = float(num)
    for unit in ['bytes/s', 'KB/s', 'MB/s', 'GB/s', 'TB/s']:
        if num < 1024.0:
            return f"{num:.2f} {unit}"
        num /= 1024.0


def convert_bytes2(num):
    num = float(num)
    for unit in ['bytes', 'KB', 'MB', 'GB', 'TB']:
        if num < 1024.0:
            return f"{num:.2f} {unit}"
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
    """

    :param ip:
    :param start_time:
    :return:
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
