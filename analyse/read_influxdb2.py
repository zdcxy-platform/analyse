from task.logmanage import read_influxdb2_config, setup_logger
from datetime import datetime, timedelta
from influxdb_client import InfluxDBClient

app_logger = setup_logger("read_influxdb2", "./logs/app.log")


def cpu_influxdb2(ip, start_time, duration):
    """

    :param ip:
    :param start_time:
    :return:{
        'usage_guest': 0.0,
        'usage_guest_nice': 0.0,
        'usage_idle': 95.35,
        'usage_iowait': 0.01,
        'usage_irq': 0.0,
        'usage_nice': 0.0,
        'usage_softirq': 0.03,
        'usage_steal': 0.0,
        'usage_system': 2.12,
        'usage_user': 2.49}
    """
    # 获取influxdb2配置
    try:
        app_logger.debug(f"cpu_influxdb2")
        influxdb_conf = read_influxdb2_config()
        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        # time_utc_end = time_utc + timedelta(seconds=duration)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()
        bucket = influxdb_conf.get('bucket')
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "cpu")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["cpu"] == "cpu-total")
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def cpu_influxdb2_test(ip, start_time, duration):
    """

    :param ip:
    :param start_time:
    :return:{
        'usage_guest': 0.0,
        'usage_guest_nice': 0.0,
        'usage_idle': 95.35,
        'usage_iowait': 0.01,
        'usage_irq': 0.0,
        'usage_nice': 0.0,
        'usage_softirq': 0.03,
        'usage_steal': 0.0,
        'usage_system': 2.12,
        'usage_user': 2.49}
    """
    # 获取influxdb2配置
    try:
        app_logger.debug(f"cpu_influxdb2")
        influxdb_conf = read_influxdb2_config()
        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        # time_utc_end = time_utc + timedelta(seconds=duration)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()
        bucket = influxdb_conf.get('bucket')
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "cpu")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["_field"] == "cpu_model")
                      |> distinct()
                            """
            print(query)
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    print(record.get_value())
                    return_result[f'{record.get_field()}'] = record.get_value()
            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}



def context_switches_influxdb2(ip, start_time, duration):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    try:
        app_logger.debug(f"context_switches_influxdb2")
        # 获取influxdb2配置
        influxdb_conf = read_influxdb2_config()

        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()
        bucket = influxdb_conf.get('bucket')
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "kernel")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["_field"] == "context_switches")
                      |> derivative(unit: 1s, nonNegative: true)
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def memory_influxdb2(ip, start_time, duration):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    try:
        app_logger.debug(f"memory_influxdb2")
        # 获取influxdb2配置
        influxdb_conf = read_influxdb2_config()

        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()
        bucket = influxdb_conf.get('bucket')
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "context" or r["_measurement"] == "kernel_vmstat")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> derivative(unit: 1s, nonNegative: false)
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """
            # print(query)
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    # print(record)
                    return_result[f'{record.get_field()}'] = round(record.get_value(), 2)

            query2 = f"""
                            from(bucket: "{bucket}")
                              |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                                  |> filter(fn: (r) => r["_measurement"] == "swap" or r["_measurement"] == "swap100" or r["_measurement"] == "mem")
                                  |> filter(fn: (r) => r["IP"] == "{ip}")
                                  |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                                  |> yield(name: "mean")
                                        """
            tables2 = client.query_api().query(org=influxdb_conf.get('orange'), query=query2)
            for table in tables2:

                for record in table.records:
                    return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
            # 关闭连接
            client.close()
        # print(return_result)
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def disk_influxdb2(ip, start_time, duration):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    try:
        app_logger.debug(f"disk_influxdb2")
        # 获取influxdb2配置
        influxdb_conf = read_influxdb2_config()

        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()
        bucket = influxdb_conf.get('bucket')
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "diskio" or r["_measurement"] == "io")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> derivative(unit: 1s, nonNegative: false)
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            name = ""
            for table in tables:
                for record in table.records:
                    # print(record)
                    name = record["name"]
                    if return_result.get(f"{name}"):
                        return_result[f"{name}"][f'{record.get_field()}'] = round(record.get_value(), 2)
                    else:
                        return_result[f"{name}"] = {}
                        return_result[f"{name}"][f'{record.get_field()}'] = round(record.get_value(), 2)
            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def network_influxdb2(ip, start_time, duration):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    try:
        app_logger.debug(f"network_influxdb2")
        # 获取influxdb2配置
        influxdb_conf = read_influxdb2_config()

        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()
        bucket = influxdb_conf.get('bucket')
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "net")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> derivative(unit: 1s, nonNegative: true)
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            interface = ""
            for table in tables:
                for record in table.records:
                    interface = record["interface"]
                    if return_result.get(interface):
                        return_result[f"{interface}"][f'{record.get_field()}'] = round(record.get_value(), 2)
                    else:
                        return_result[f"{interface}"] = {}
                        return_result[f"{interface}"][f'{record.get_field()}'] = round(record.get_value(), 2)

            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}


def os_influxdb2(ip, start_time, duration):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    try:
        # if True:
        app_logger.debug(f"os_influxdb2")
        # 获取influxdb2配置
        influxdb_conf = read_influxdb2_config()

        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()
        bucket = influxdb_conf.get('bucket')
        # print(bucket)
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "os")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> limit(n: 1)
                            """
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            # print(tables)
            interface = ""
            for table in tables:
                for record in table.records:
                    interface = record["_field"]
                    return_result[f"{interface}"] = record.get_value()

            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}
