from task.logmanage import read_influxdb2_config, setup_logger
from datetime import datetime, timedelta
from influxdb_client import InfluxDBClient

app_logger = setup_logger("influxdb2_cpu", "./logs/app.log")


def cpu_influxdb2(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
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
    influxdb_conf = read_influxdb2_config()
    # 格式化时间
    time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
    time_utc = time_obj + timedelta(hours=8)
    time_utc_end = time_utc + timedelta(minutes=5)
    start_iso_time = time_utc.isoformat()
    end_iso_time = time_utc_end.isoformat()

    # 建立连接
    with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                        org=influxdb_conf.get('orange')) as client:
        query = f"""
            from(bucket: "telegraf")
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


def context_switches_influxdb2(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    # 获取influxdb2配置
    influxdb_conf = read_influxdb2_config()

    # 格式化时间
    time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
    time_utc = time_obj + timedelta(hours=8)
    time_utc_end = time_utc + timedelta(minutes=5)
    start_iso_time = time_utc.isoformat()
    end_iso_time = time_utc_end.isoformat()

    # 建立连接
    with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                        org=influxdb_conf.get('orange')) as client:
        query = f"""
            from(bucket: "telegraf")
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


def memory_influxdb2(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    # 获取influxdb2配置
    influxdb_conf = read_influxdb2_config()

    # 格式化时间
    time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
    time_utc = time_obj + timedelta(hours=8)
    time_utc_end = time_utc + timedelta(minutes=5)
    start_iso_time = time_utc.isoformat()
    end_iso_time = time_utc_end.isoformat()

    # 建立连接
    with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                        org=influxdb_conf.get('orange')) as client:
        query = f"""
            from(bucket: "telegraf")
              |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                  |> filter(fn: (r) => r["_measurement"] == "mem")
                  |> filter(fn: (r) => r["IP"] == "{ip}")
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


def disk_influxdb2(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    # 获取influxdb2配置
    influxdb_conf = read_influxdb2_config()

    # 格式化时间
    time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
    time_utc = time_obj + timedelta(hours=8)
    time_utc_end = time_utc + timedelta(minutes=5)
    start_iso_time = time_utc.isoformat()
    end_iso_time = time_utc_end.isoformat()

    # 建立连接
    with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                        org=influxdb_conf.get('orange')) as client:
        query = f"""
            from(bucket: "telegraf")
              |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                  |> filter(fn: (r) => r["_measurement"] == "diskio")
                  |> filter(fn: (r) => r["IP"] == "{ip}")
                  |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                  |> yield(name: "mean")
                        """
        return_result = {}
        tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
        name = ""
        for table in tables:
            for record in table.records:
                if name == record["name"]:
                    return_result[f"{name}"][f'{record.get_field()}'] = round(record.get_value(),2)
                else:

                    name = record["name"]
                    return_result[f"{name}"] = {}

        # 关闭连接
        client.close()
    return return_result



def network_influxdb2(ip='10.10.30.68', start_time="2024-03-12 17:00:28"):
    """

    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    # 获取influxdb2配置
    influxdb_conf = read_influxdb2_config()

    # 格式化时间
    time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
    time_utc = time_obj + timedelta(hours=8)
    time_utc_end = time_utc + timedelta(minutes=5)
    start_iso_time = time_utc.isoformat()
    end_iso_time = time_utc_end.isoformat()

    # 建立连接
    with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                        org=influxdb_conf.get('orange')) as client:
        query = f"""
            from(bucket: "telegraf")
              |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                  |> filter(fn: (r) => r["_measurement"] == "net")
                  |> filter(fn: (r) => r["IP"] == "{ip}")
                  |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                  |> yield(name: "mean")
                        """
        return_result = {}
        tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
        interface = ""
        for table in tables:
            for record in table.records:
                if interface == record["interface"]:
                    return_result[f"{interface}"][f'{record.get_field()}'] = round(record.get_value(),2)
                else:

                    interface = record["interface"]
                    return_result[f"{interface}"] = {}

        # 关闭连接
        client.close()
    return return_result
