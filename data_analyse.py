import io

from flask import Flask, request, render_template, send_file
from pydantic import BaseModel
from collections import OrderedDict
from flask_siwadoc_jm import SiwaDoc
from task.logmanage import *
from task.task_manager import *
from analyse.analyse_manager import read_optimization_measure

app = Flask(__name__, template_folder=f'{get_app_path()}/templates', static_folder=f'{get_app_path()}/static')

siwa = SiwaDoc(app, title="analyse", description="分析", )
app.config['SIWA_USER'] = "root"
app.config['SIWA_PASSWORD'] = "root"


@app.route("/")
@siwa.doc(tags=["task"], group="task")
def url_analyse():
    return "analyse V1.0.0"


class Task(BaseModel):
    task_name = "test"
    task_type = "system"
    creator = "admin"
    node = "192.168.1.1, 192.168.1.2"


@app.route("/task/create", methods=['POST'])
@siwa.doc(body=Task, tags=["task"], group="task")
def url_task_create():
    data = request.get_json()
    return_result = create_task(data)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/delete/<name>", methods=['GET'])
@siwa.doc(tags=["task"], group="task")
def url_task_delete(name):
    return_result = delete_task(name)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


class TaskEdit(BaseModel):
    task_name = "test"
    task_description = "test describe"
    node = "192.168.1.1, 192.168.1.2"


@app.route("/task/edit", methods=['POST'])
@siwa.doc(body=TaskEdit, tags=["task"], group="task")
def url_task_edit():
    data = request.get_json()
    return_result = update_task(data)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/select/<name>", methods=['GET'])
@siwa.doc(tags=["task"], group="task")
def url_task_select(name):
    return_result = select_task(name)
    if return_result.get("error"):
        return return_result, 400
    else:
        return return_result


@app.route("/task/list", methods=['GET'])
@siwa.doc(tags=["task"], group="task")
def url_task_list():
    return_result = select_task_all()
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/exec/<name>", methods=['GET'])
@siwa.doc(tags=["task"], group="task")
def url_task_exec(name):
    return_result = exec_task(name)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/history/<name>", methods=['GET'])
@siwa.doc(tags=["task"], group="task")
def url_task_history(name):
    return_result = select_task_history(name)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/history/<name>/<number>", methods=['GET'])
@siwa.doc(tags=["task"], group="task")
def url_task_history_number(name, number):
    return_result = select_task_runtimes_history(name, number)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/result/<name>/<number>/<ip>", methods=['GET'])
@siwa.doc(tags=["result"], group="result")
def url_result_get(name, number, ip):
    task_type = task_get_type(name)
    if task_type == "function":
        path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
        with open(path, 'rb') as f:
            svg = f.read()

        return send_file(io.BytesIO(svg),mimetype='image/svg+xml')
    elif task_type == "system":
        return_result1 = result_select(name, number, ip)

        return_result = return_result1

        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result
    else:
        return_result1 = result_select(name, number, ip)

        return_result = return_result1

        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result



@app.route("/data/<name>/<number>/<ip>", methods=['GET'])
@siwa.doc(tags=["result"], group="result")
def url_data_get(name, number, ip):
    task_type = task_get_type(name)
    if task_type == "function":
        path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
        with open(path, 'rb') as f:
            svg = f.read()

        return send_file(io.BytesIO(svg),mimetype='image/svg+xml')
    elif task_type == "system":
        return_result1 = result_data_select(name, number, ip)

        return_result = return_result1

        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result
    else:
        return_result1 = result_data_select(name, number, ip)

        return_result = return_result1

        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result




@app.route("/format/<name>/<number>/<ip>", methods=['GET'])
@siwa.doc(tags=["result"], group="result")
def url_data_get_format(name, number, ip):
    task_type = task_get_type(name)
    if task_type == "function":
        path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
        with open(path, 'rb') as f:
            svg = f.read()

        return send_file(io.BytesIO(svg),mimetype='image/svg+xml')
    elif task_type == "system":
        return_result1 = result_data_select_format(name, number, ip)

        return_result = return_result1

        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result
    else:
        return_result1 = result_data_select_format(name, number, ip)

        return_result = return_result1

        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result





@app.route("/result/<name>", methods=['GET'])
@siwa.doc(tags=["result"], group="result")
def url_read_optimization_measure(name):
    return_result = read_optimization_measure(name)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


if __name__ == '__main__':
    app_config = read_app_config()
    host = app_config.get("host")
    port = app_config.get("port")
    app.config['JSON_AS_ASCII'] = False
    app.run(host=host, port=port, debug=False)
