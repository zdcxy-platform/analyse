from analyse.read_db import read_process_analyse_db, read_process_optimization_measure_db








def analyse_process(data):
    """

    """
    return_result = {}
    print(data)


    cpu_info = {}
    return_result["CPU"] = cpu_info

    # CPU信息格式化
    process_cs = data.get("process_cs")
    if process_cs is None:
        cpu_info['cswch/s'] = '未采集'
        cpu_info['Nvcswch/s'] = '未采集'
    else:
        process_cs_1 = process_cs[0]
        if process_cs_1 is None:
            cpu_info['cswch/s'] = '未采集'
            cpu_info['nvcswch/s'] = '未采集'
        else:
            cpu_info['cswch/s'] = process_cs_1['cswch/s']
            cpu_info['nvcswch/s'] = process_cs_1['nvcswch/s']

    process_cpu = data.get("process_cpu")
    if process_cpu is None:
        cpu_info['%user'] = '未采集'
        cpu_info['%system'] = '未采集'
        cpu_info['%wait'] = '未采集'
    else:
        process_cpu_1 = process_cpu[0]
        if process_cpu_1 is None:
            cpu_info['%user'] = '未采集'
            cpu_info['%system'] = '未采集'
            cpu_info['%wait'] = '未采集'

        else:
            cpu_info['%user'] = process_cpu_1['%user']
            cpu_info['%system'] = process_cpu_1['%system']
            cpu_info['%wait'] = process_cpu_1['%wait']

        mem_info = {}
        return_result["内存"] = mem_info
        process_mem = data.get("process_cpu")
        if process_mem is None:
            cpu_info['%user'] = '未采集'
            cpu_info['%system'] = '未采集'
            cpu_info['%wait'] = '未采集'
        else:
            process_mem_1 = process_mem[0]
            if process_mem_1 is None:
                cpu_info['%user'] = '未采集'
                cpu_info['%system'] = '未采集'
                cpu_info['%wait'] = '未采集'

            else:
                cpu_info['%user'] = process_mem_1['%user']
                cpu_info['%system'] = process_mem_1['%system']
                cpu_info['%wait'] = process_mem_1['%wait']

    print(cpu_info)
    return
    metrics_process = read_process_analyse_db()
    print(metrics_process)
    pass
