import os
import subprocess

import requests

from task.logmanage import setup_logger, get_app_path

app_logger = setup_logger("perf_analyse", "./logs/app.log")


def perf_g_run(data):
    """
    执行性能测试g运行函数。

    该函数根据提供的数据字典中的信息，向特定的URL发送GET请求以执行性能分析任务。
    如果请求成功（状态码为200），则返回响应的JSON数据，否则返回错误信息。

    :type data: dict
    :param data: 包含任务信息的字典，包括节点(node)、任务名称(task_name)、运行次数(runtimes)和持续时间(duration)。
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """
    try:
        # 记录函数调用参数
        app_logger.debug(f"perf_g_run {data}")

        # 构造请求URL
        url = f"http://{data.get('node')}:8000/analyse/perfg/{data.get('task_name')}/{data.get('runtimes')}/{data.get('duration')}"

        # 发送GET请求
        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            # 如果请求成功，解析并记录响应数据
            result = response.json()
            app_logger.debug(result)
        else:
            # 如果初次请求失败，尝试向另一个URL发送请求
            url2 = f"http://{data.get('node')}:8000/analyse/perfg/{data.get('task_name')}/{data.get('runtimes')}"
            response = requests.get(url2, timeout=10, headers={'Content-Type': 'application/json'})
            result = response.json()
            app_logger.debug(result)
    except Exception as e:
        # 记录并返回错误信息
        app_logger.error(e)
        return {"error": f"{e}"}
    # 返回成功信息
    return {"success": "success"}


def perf_save_data(data):
    """
    保存性能测试数据到指定路径。

    该函数根据输入的数据信息，构造保存路径并下载性能测试数据进行保存。

    :param data: 包含性能测试数据信息的字典，包括任务名称、运行次数、节点等信息。
    :return: 返回一个字典，表示操作的结果。成功时返回{'success': 'success'}，失败时返回{'error': 错误信息}。
    """
    try:
        # 打印输入数据，用于调试和日志记录
        print(data)
        # 记录函数调用的日志，包括输入数据
        app_logger.debug(f"perf_save_data {data}")

        # 构造保存数据的完整路径
        path = f"{get_app_path()}/data/{data.get('task_name')}/{data.get('runtimes')}/{data.get('node')}/perf.data"

        # 确保路径存在，如果不存在则创建路径
        os.makedirs(os.path.dirname(path), exist_ok=True)

        # 构造下载URL
        url = f"http://{data.get('node')}:8000/analyse/download/{data.get('task_name')}/{data.get('runtimes')}"

        # 发起HTTP GET请求，尝试下载性能测试数据
        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})

        # 根据HTTP响应状态码处理结果
        if response.status_code == 200:
            # 如果请求成功，保存数据到本地
            with open(path, 'wb') as f:
                f.write(response.content)
        else:
            # 如果请求失败，返回错误信息
            return {"error": response.json()}

    except Exception as e:
        # 捕获并记录任何异常
        app_logger.error(e)
        # 返回错误信息
        return {"error": f"{e}"}

    # 返回成功信息
    return {"success": "success"}


def perf_analyse_svg(data):
    """
    生成并分析性能火焰图SVG。

    该函数接收包含任务信息的数据字典，根据这些信息生成性能火焰图SVG，
    并将结果保存在指定的路径下。它首先打印数据内容，然后根据数据中的任务名称、
    运行次数和节点信息构建文件路径。接着，它执行一系列命令来处理性能数据并生成SVG文件。

    :param data: 包含任务信息的数据字典，包括任务名称、运行次数和节点等信息。
    :return: 返回一个字典，表示操作的结果。如果操作成功，返回包含"success"键的字典；
             如果操作失败，返回包含"error"键和错误信息的字典。
    """
    try:
        # 打印数据内容，用于调试和日志记录
        print(data)
        # 记录调试信息，包括函数名称和传入的数据
        app_logger.debug(f"perf_analyse_svg {data}")
        # 获取应用程序的根路径
        path = get_app_path()
        # 根据数据中的任务名称、运行次数和节点信息构建文件路径
        path2 = f"{path}/data/{data.get('task_name')}/{data.get('runtimes')}/{data.get('node')}"
        # 构建生成性能火焰图SVG的命令
        command = f"cd {path}/FlameGraph;perf script -i {path2}/perf.data | ./stackcollapse-perf.pl | ./flamegraph.pl > {path2}/out.svg"
        # 执行命令，生成SVG文件
        subprocess.run(command, shell=True, check=True, text=True, capture_output=False)
        # 如果命令执行成功，返回成功信息
        return {"success": "success"}
    except Exception as e:
        # 如果发生异常，记录错误信息并返回错误信息
        app_logger.error(e)
        return {"error": f"{e}"}
