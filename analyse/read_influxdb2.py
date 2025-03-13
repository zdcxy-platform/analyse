import traceback
from datetime import datetime, timedelta

from influxdb_client import InfluxDBClient

from task.logmanage import read_influxdb2_config, setup_logger

app_logger = setup_logger("read_influxdb2", "./logs/app.log")


def cpu_influxdb2(ip, start_time, duration):
    """
    从InfluxDB2获取指定IP和时间范围内的CPU使用情况。

    :param ip: 设备IP地址，用于查询特定设备的CPU数据。
    :param start_time: 开始时间，格式为"%Y-%m-%d %H:%M:%S"，用于指定查询的起始时间。
    :param duration: 持续时间（秒），用于指定从开始时间起查询的数据持续时间。
    :return: 包含CPU使用情况的字典，包括各种CPU使用率、负载、内存页等信息。
    """
    # 获取influxdb2配置
    try:
        # if True:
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

            return_result = {}

            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "c_inter")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> distinct()

                            """
            tmp_var = []
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        field = record.get_field()
                        if field not in tmp_var:
                            # print(field)
                            tmp_var.append(field)
                            return_result[f'{field}'] = []
                        if record.get_value() is None:
                            return_result[f'{field}'].append({f'{record["cpu_interrupt_number"]}': '未采集'})
                        else:
                            return_result[f'{field}'].append({f'{record["cpu_interrupt_number"]}': record.get_value()})
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "cpu")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["cpu"] == "cpu-total")
                          |> filter(fn: (r) => r["_field"] == "usage_user" or r["_field"] == "usage_nice" 
                            or r["_field"] == "usage_system" or r["_field"] == "usage_iowait" 
                            or r["_field"] == "usage_irq"
                            or r["_field"] == "usage_softirq" or r["_field"] == "usage_guest" 
                            or r["_field"] == "usage_guest_nice"
                            or r["_field"] == "usage_steal" or r["_field"] == "usage_idle" 
                           )
                          |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                          |> yield(name: "mean")

                                """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    # print(record)
                    try:
                        return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)
            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "system" 
                          or r["_measurement"] == "processes" or r["_measurement"] == "cpu" 
                          or r["_measurement"] == "kernel")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "runq-sz" 
                            or r["_field"] == "runq" 
                            or r["_field"] == "plist" 
                            or r["_field"] == "load1" 
                            or r["_field"] == "load5" 
                            or r["_field"] == "load15" 
                            or r["_field"] == "n_cpus" 
                            or r["_field"] == "blocked" 
                            or r["_field"] == "paging" 
                            or r["_field"] == "sleeping" 
                            or r["_field"] == "unknown" 
                            or r["_field"] == "zombies"
                            or r["_field"] == "processes_forked"
                           )
                          |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                          |> yield(name: "mean")

                                            """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        # print(record)
                        return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            query = f"""
                                from(bucket: "{bucket}")
                                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                                      |> filter(fn: (r) => r["_measurement"] == "system" 
                                      or r["_measurement"] == "processes" or r["_measurement"] == "cpu" 
                                      or r["_measurement"] == "kernel")
                                      |> filter(fn: (r) => r["IP"] == "{ip}")
                                      |> filter(fn: (r) => r["_field"] == "context_switches"
                                       )
                                      |> derivative(unit: 1s, nonNegative: false)
                                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                                      |> yield(name: "mean")

                                                        """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        # print(record)
                        return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "cpu")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "cpu_type" or r["_field"] == "MHz"
                          or r["_field"] == "core_sum")
                          |> distinct()
                                """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            cpu_info = {}
            for table in tables:
                for record in table.records:
                    try:
                        return_result[f'{record.get_field()}'] = {}
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)
            for table in tables:
                # print(table)
                for record in table.records:
                    try:
                        return_result[f'{record.get_field()}'][f"{record['cpu_name']}"] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            # 关闭连接
            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "c_inter" or r["_measurement"] == "cpu" 
                          or r["_measurement"] == "ana" or r["_measurement"] == "numa"  or r["_measurement"] == "ana")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "blocked" 
                          or r["_field"] == "paging" 
                          or r["_field"] == "sleeping" 
                          or r["_field"] == "unknown" 
                          or r["_field"] == "zombies" 
                          or r["_field"] == "cpu_model" 
                          or r["_field"] == "core_sum" 
                          or r["_field"] == "numa"
                          or r["_field"] == "numa_count" 
                          or r["_field"] == "microarchitecture_cycles" 
                          or r["_field"] == "microarchitecture_introduction" 
                          or r["_field"] == "microarchitecture_ipc" 
                          or r["_field"] == "microarchitecture_ipc" 
                          or r["_field"] == "branch" 
                          or r["_field"] == "branch_misses" 
                          or r["_field"] == "L1-dcache_loads"
                          or r["_field"] == "L1-dcache_load_misses"
                          or r["_field"] == "L1-icache_loads"
                          or r["_field"] == "L1-icache_load_misses"
                          or r["_field"] == "dTLB_loads"
                          or r["_field"] == "dTLB_load_misses"
                          or r["_field"] == "iTLB_loads"
                          or r["_field"] == "iTLB_loads_misses"
                          or r["_field"] == "L1d"  
                          or r["_field"] == "L1i"  
                          or r["_field"] == "L2"  
                          or r["_field"] == "L3"  
                          )
                          |> distinct()
                                """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        if record.get_value():
                            return_result[f'{record.get_field()}'] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            query = f"""
                                from(bucket: "{bucket}")
                                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                                      |> filter(fn: (r) => r["_measurement"] == "numa" )
                                      |> filter(fn: (r) => r["IP"] == "{ip}")
                                      |> filter(fn: (r) => r["_field"] == "cpu_core" 
                                      or r["_field"] == "mem_total" 
                                      or r["_field"] == "mem_free" 
                                      )
                                      |> distinct()
                                            """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)

            for table in tables:
                for record in table.records:
                    try:
                        return_result[f'{record.get_field()}'] = {}
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            for table in tables:
                for record in table.records:
                    try:
                        record["node_name"] = record["node_name"].replace("\"", "")
                        if record["node_name"]:
                            return_result[f'{record.get_field()}'][str(record["node_name"])] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            client.close()
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def memory_influxdb2(ip, start_time, duration):
    """
    根据指定的IP和时间范围，从InfluxDB2中查询内存相关数据。

    :param ip: 设备IP地址，用于标识数据来源。
    :param start_time: 开始时间，格式为"%Y-%m-%d %H:%M:%S"，表示查询的起始时间。
    :param duration: 持续时间，以秒为单位，表示查询的时间范围长度。
    :return: 包含内存数据的字典，例如{'context_switches': 34814.35}。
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

            return_result = {}

            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "mem")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["_field"] == "DIMM" 
                          or r["_field"] == "bandwidth"
                          or r["_field"] == "channel" 
                          or r["_field"] == "datawidth"
                          or r["_field"] == "gb" 
                          or r["_field"] == "man" 
                          or r["_field"] == "socket" 
                          or r["_field"] == "speed" 
                          )
                      |> distinct()

                            """
            tmp_var = []
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        field = record.get_field()
                        if field not in tmp_var:
                            tmp_var.append(field)
                            return_result[f'{field}'] = []

                        if record.get_value() is None:
                            return_result[f'{field}'].append({f'{record["id"]}': '未采集'})
                        else:
                            return_result[f'{field}'].append({f'{record["id"]}': record.get_value()})
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)
            # return return_result
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "context" or r["_measurement"] == "kernel_vmstat"
                      or r["_measurement"] == "swap100" or r["_measurement"] == "mem"
                      )
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["_field"] == "total"
                      or r["_field"] == "free" 
                      or r["_field"] == "used"
                      or r["_field"] == "used_percent" 
                      or r["_field"] == "available"
                      or r["_field"] == "available_percent"
                      or r["_field"] == "buffered" 
                      or r["_field"] == "cached"
                      or r["_field"] == "huge_pages_free" 
                      or r["_field"] == "huge_page_size"
                      or r["_field"] == "hugused" 
                      or r["_field"] == "pgfault" 
                      or r["_field"] == "majflt" 
                      or r["_field"] == "pgpgin" 
                      or r["_field"] == "pgpgout"
                      or r["_field"] == "swap_cached"  
                      or r["_field"] == "swap_total"  
                      or r["_field"] == "swap_free"  
                      or r["_field"] == "swap_used"  
                      or r["_field"] == "swpcad" 
                      or r["_field"] == "swpcad100" 
                      or r["_field"] == "pswpin" 
                      or r["_field"] == "pswpout"
                      )
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """

            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)
            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "kernel_vmstat"
                          )
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "numa_hit" 
                          or r["_field"] == "numa_miss"
                          or r["_field"] == "numa_foreign" 
                          or r["_field"] == "numa_interleave"
                          or r["_field"] == "numa_local" 
                          or r["_field"] == "numa_other"

                          )
                          |> derivative(unit: 1s, nonNegative: false)
                          |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                          |> yield(name: "mean")
                                """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        return_result[f'{record.get_field()}'] = round(record.get_value(), 2)
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def disk_influxdb2(ip, start_time, duration):
    """
    根据指定的IP和时间范围，从InfluxDB2中查询磁盘相关数据。

    :param ip: 设备IP地址，用于定位设备。
    :param start_time: 开始时间，以字符串形式给出，格式为"YYYY-MM-DD HH:MM:SS"。
    :param duration: 持续时间，以秒为单位，用于确定查询的时间范围。
    :return: 包含磁盘数据的结果字典，例如{'context_switches': 34814.35}。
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
            return_result = {}
            result_io = {}
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "diskio" or r["_measurement"] == "io")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["_field"] == "read_bytes" 
                      or r["_field"] == "write_bytes"
                      or r["_field"] == "weighted_io_time" 
                      or r["_field"] == "io_time"
                      or r["_field"] == "device_util"
                      )
                      |> derivative(unit: 1s, nonNegative: false)
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """

            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            name = ""
            for table in tables:
                for record in table.records:
                    try:
                        name = record["name"]
                        if result_io.get(f"{name}"):
                            result_io[f"{name}"][f'{record.get_field()}'] = round(record.get_value(), 2)
                        else:
                            result_io[f"{name}"] = {}
                            result_io[f"{name}"][f'{record.get_field()}'] = round(record.get_value(), 2)
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)
            result_hard = {}
            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "harddisk")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "disk_size" 
                          or r["_field"] == "disk_type"
                          or r["_field"] == "disk_product" 
                          or r["_field"] == "read_ahead_kb"
                          or r["_field"] == "scheduler" 
                          or r["_field"] == "rq_affinity"
                          or r["_field"] == "nr_requests" 
                          or r["_field"] == "queue_depth"
                          )
                          |> distinct()
                                        """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            name = ""
            for table in tables:
                for record in table.records:
                    try:
                        # print(record)
                        name = record["disk_name"]
                        if result_hard.get(f"{name}"):
                            result_hard[f"{name}"][f'{record.get_field()}'] = record.get_value()
                        else:
                            result_hard[f"{name}"] = {}
                            result_hard[f"{name}"][f'{record.get_field()}'] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            result_raid = {}
            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "raid")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "vendor_model" 
                          or r["_field"] == "cache"
                          or r["_field"] == "firmware" 
                          or r["_field"] == "driver_name"
                          or r["_field"] == "driver_version" 
                          or r["_field"] == "pci_address"
                          or r["_field"] == "SN"
                          )
                          |> distinct()
                                        """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        # print(record)
                        result_raid[f'{record.get_field()}'] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)
            result_fs = {}
            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "fs")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "mount" 
                          or r["_field"] == "Mount_Parameter"
                          or r["_field"] == "file_type" 
                          or r["_field"] == "name"
                          or r["_field"] == "lvm" 
                          )
                          |> distinct()
                                        """
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            for table in tables:
                for record in table.records:
                    try:
                        # print(record)
                        name = record["filesystem"]
                        if result_fs.get(f"{name}"):
                            result_fs[f"{name}"][f'{record.get_field()}'] = record.get_value()
                        else:
                            result_fs[f"{name}"] = {}
                            result_fs[f"{name}"][f'{record.get_field()}'] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)
            # 关闭连接
            client.close()
        return_result = {'hard': result_hard, 'io': result_io, 'raid': result_raid, 'fs': result_fs,

        }
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def network_influxdb2(ip, start_time, duration):
    """
    从InfluxDB2中获取指定时间范围内特定IP地址的网络统计信息。

    :param ip: 需要查询网络数据的IP地址。
    :param start_time: 查询的起始时间，格式为"%Y-%m-%d %H:%M:%S"。
    :param duration: 查询的时间跨度，单位为秒。
    :return: 包含网络IO和硬件信息的字典，如果发生错误，则返回包含错误信息的字典。
    """
    """
    :param ip:
    :param start_time:
    :return:{'context_switches': 34814.35}
    """
    try:
        # 初始化日志记录器
        app_logger.debug(f"network_influxdb2")
        # 从配置文件中读取InfluxDB2的连接信息
        # 获取influxdb2配置
        influxdb_conf = read_influxdb2_config()

        # 将起始时间转换为UTC时间，并计算查询的结束时间
        # 格式化时间
        time_obj = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        time_utc = time_obj - timedelta(hours=8)
        time_utc_end = time_utc + timedelta(seconds=duration)
        start_iso_time = time_utc.isoformat()
        end_iso_time = time_utc_end.isoformat()

        # 从配置中获取数据库桶名称
        bucket = influxdb_conf.get('bucket')

        # 使用InfluxDB客户端连接数据库
        # 建立连接
        with InfluxDBClient(url=influxdb_conf.get('url'), token=influxdb_conf.get('token'),
                            org=influxdb_conf.get('orange')) as client:
            # 初始化返回结果的字典
            return_result = {}

            # 分别存储网络IO和硬件信息
            result_io = {}
            result_hard = {}

            # 构建查询网络IO数据的QL查询语句
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "net")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["_field"] == "packets_recv" 
                      or r["_field"] == "packets_sent"
                      or r["_field"] == "bytes_recv" 
                      or r["_field"] == "bytes_sent"
                      or r["_field"] == "err_in" 
                      or r["_field"] == "err_out"
                      or r["_field"] == "drop_in" 
                      or r["_field"] == "drop_out"
                      or r["_field"] == "rxfifo"
                      or r["_field"] == "txfifo"
                      )
                      |> derivative(unit: 1s, nonNegative: true)
                      |> aggregateWindow(every: 1d, fn: mean, createEmpty: false)
                      |> yield(name: "mean")
                            """
            # 执行查询并处理结果
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            interface = ""
            for table in tables:
                for record in table.records:
                    try:
                        interface = record["interface"]
                        field = record.get_field()
                        value = round(record.get_value(), 2)
                        if interface not in result_io:
                            result_io[interface] = {}
                        result_io[interface][field] = value
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            # 构建查询硬件信息的QL查询语句
            query = f"""
                    from(bucket: "{bucket}")
                      |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                          |> filter(fn: (r) => r["_measurement"] == "netzz")
                          |> filter(fn: (r) => r["IP"] == "{ip}")
                          |> filter(fn: (r) => r["_field"] == "status" or r["_field"] == "ipv4"
                          or r["_field"] == "ipv6" 
                          or r["_field"] == "Supported_Ports"
                          or r["_field"] == "Speed" 
                          or r["_field"] == "Duplex"
                          or r["_field"] == "driver" 
                          or r["_field"] == "adaptive-rx"
                          or r["_field"] == "adaptive-tx" 
                          or r["_field"] == "rx-usecs"
                          or r["_field"] == "tx-usecs" 
                          or r["_field"] == "rx-framcs"
                          or r["_field"] == "tx_framcs" 
                          or r["_field"] == "rx-checksuming"
                          or r["_field"] == "tx-checksuming" 
                          or r["_field"] == "scatter-gatter"
                          or r["_field"] == "TSO" 
                          or r["_field"] == "LRO"
                          or r["_field"] == "GSO" 
                          or r["_field"] == "GRO"
                          or r["_field"] == "cmobined_channels" 
                          or r["_field"] == "ring_buffer_tx"
                          or r["_field"] == "ring_buffer_rx" 
                          )
                          |> distinct()
                                """
            # 执行查询并处理硬件信息结果
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            interface = ""
            for table in tables:
                for record in table.records:
                    try:
                        interface = record["ethernet"]
                        field = record.get_field()
                        value = record.get_value()
                        if interface not in result_hard:
                            result_hard[interface] = {}
                        result_hard[interface][field] = value
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            # 关闭数据库连接
            # 关闭连接
            client.close()

            # 组装最终返回的结果字典
            return_result = {'io': result_io, 'hard': result_hard, }
            return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def os_influxdb2(ip, start_time, duration):
    """
    根据指定的IP和时间范围，从InfluxDB2中查询操作系统的上下文切换次数。

    :param ip: 设备IP地址，用于定位数据源。
    :param start_time: 开始时间，以字符串形式给出，格式为"%Y-%m-%d %H:%M:%S"。
    :param duration: 查询的时间段长度，以秒为单位。
    :return: 包含上下文切换次数的字典，如{'context_switches': 34814.35}。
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
                      |> filter(fn: (r) => r["_field"] == "Glibc_version"
                      or r["_field"] == "hz"
                      or r["_field"] == "nohz_value"
                      or r["_field"] == "pagesize" 
                      or r["_field"] == "smmu_value"
                      or r["_field"] == "pagesize" 
                      or r["_field"] == "hugepage"
                      or r["_field"] == "dirty_writeback_centisecs"
                      or r["_field"] == "swappiness"                       
                      or r["_field"] == "tcp_wmem"
                      or r["_field"] == "tcp_rmem" 
                      or r["_field"] == "rmem_max"
                      or r["_field"] == "wmem_max" 
                      or r["_field"] == "somaxconn"
                      or r["_field"] == "tcp_rmem_max" 
                      or r["_field"] == "tcp_max_syn_backlog" 
                      or r["_field"] == "tcp_rmem_min" 
                      or r["_field"] == "dirty_background_ratio"
                      or r["_field"] == "dirty_expire_centisecs" 
                      or r["_field"] == "dirty_ratio"
                      or r["_field"] == "tcp_rmem_usual"
                      or r["_field"] == "tcp_wmem_max" 
                      or r["_field"] == "tcp_wmem_min"
                      or r["_field"] == "tcp_wmem_usual" 
                     
                      )
                      |> limit(n: 1)
                            """
            return_result = {}
            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            # print(tables)
            interface = ""
            for table in tables:
                for record in table.records:
                    try:
                        interface = record["_field"]
                        return_result[f"{interface}"] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

            # 关闭连接
            client.close()
        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}


def pcie_influxdb2(ip, start_time, duration):
    """
    根据给定的IP和时间参数，从InfluxDB2中查询PCIE相关数据。

    :param ip: 设备IP地址，用于定位设备。
    :param start_time: 开始时间，用于指定查询的起始时间。
    :param duration: 持续时间，用于指定查询的时间范围。
    :return: 包含上下文切换次数的字典，如{'context_switches': 34814.35}。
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
            return_result = {}
            query = f"""
                from(bucket: "{bucket}")
                  |> range(start: {start_iso_time}Z, stop: {end_iso_time}Z)
                      |> filter(fn: (r) => r["_measurement"] == "pcie" or r["_measurement"] == "io")
                      |> filter(fn: (r) => r["IP"] == "{ip}")
                      |> filter(fn: (r) => r["_field"] == "device_name" 
                      or r["_field"] == "device_speed"
                      or r["_field"] == "device_width" 
                      or r["_field"] == "timeout"
                      or r["_field"] == "prefetch_off" 
                      )
                      |>  distinct()
                            """

            tables = client.query_api().query(org=influxdb_conf.get('orange'), query=query)
            name = ""
            for table in tables:
                for record in table.records:
                    try:
                        # print(record)
                        name = record["pcie_id"]
                        if return_result.get(f"{name}"):
                            return_result[f"{name}"][f'{record.get_field()}'] = record.get_value()
                        else:
                            return_result[f"{name}"] = {}
                            return_result[f"{name}"][f'{record.get_field()}'] = record.get_value()
                    except Exception as e:
                        traceback.print_exc()
                        app_logger.error(e)

        return return_result
    except Exception as e:
        traceback.print_exc()
        app_logger.error(e)
        return {"error": f"{e}"}
