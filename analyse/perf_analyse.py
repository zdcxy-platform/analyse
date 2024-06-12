import os
import subprocess

import requests

from task.logmanage import setup_logger, get_app_path

app_logger = setup_logger("perf_analyse", "./logs/app.log")


def perf_g_run(data):
    """
    :type data: dict
    :return: 成功返回{'success': 'success'}，失败返回错误信息{'error': 'error'}
    """

    try:
        app_logger.debug(f"perf_g_run {data}")

        url = f"http://{data.get('node')}:8000/analyse/perfg/{data.get('task_name')}/{data.get('runtimes')}/{data.get('duration')}"

        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            result = response.json()
            app_logger.debug(result)
        else:
            url2 = f"http://{data.get('node')}:8000/analyse/perfg/{data.get('task_name')}/{data.get('runtimes')}"
            response = requests.get(url2, timeout=10, headers={'Content-Type': 'application/json'})
            result = response.json()
            app_logger.debug(result)
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}
    return {"success": "success"}


def perf_save_data(data):
    """

    :param data:
    :return:
    """
    try:
        print(data)
        app_logger.debug(f"perf_save_data {data}")
        path = f"{get_app_path()}/data/{data.get('task_name')}/{data.get('runtimes')}/{data.get('node')}/perf.data"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        url = f"http://{data.get('node')}:8000/analyse/download/{data.get('task_name')}/{data.get('runtimes')}"
        response = requests.get(url, timeout=10, headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            with open(path, 'wb') as f:
                f.write(response.content)

        else:
            return {"error": response.json()}

    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}
    return {"success": "success"}


def perf_analyse_svg(data):
    """

    :param data:
    :return:
    """
    try:
        # if True:
        print(data)
        app_logger.debug(f"perf_analyse_svg {data}")
        path = get_app_path()
        path2 = f"{path}/data/{data.get('task_name')}/{data.get('runtimes')}/{data.get('node')}"
        command = f"cd {path}/FlameGraph;perf script -i {path2}/perf.data | ./stackcollapse-perf.pl | ./flamegraph.pl > {path2}/out.svg"
        subprocess.run(command, shell=True, check=True, text=True, capture_output=False)
        return {"success": "success"}
    except Exception as e:
        app_logger.error(e)
        return {"error": f"{e}"}
