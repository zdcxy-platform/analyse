from gevent import monkey

monkey.patch_all()
import argparse
import datetime
import io
import os
import shutil
import time
import traceback
from multiprocessing import Process

import jwt
from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, request, send_file, jsonify

from gunicorn.app.base import BaseApplication
from pydantic import BaseModel

from analyse.analyse_manager import read_optimization_measure, analyse_all, analyse_all_data, \
    read_optimization_measure_process, read_optimization_measure_java
from flask_siwadoc_jm import SiwaDoc
from task import sql_execute
from task.input import ip_address
from task.logmanage import get_app_path, read_app_config, setup_logger, read_log_days
from task.task_manager import create_task, update_task, select_task, select_task_all, exec_task, select_task_history, \
    select_task_runtimes_history, result_select, result_data_select, delete_task, result_data_select_format, \
    get_node_running, delete_task_history

app = Flask(__name__, template_folder=f'{get_app_path()}/templates', static_folder=f'{get_app_path()}/static')

siwa = SiwaDoc(app, title="analyse", description="分析", )
app.config['SIWA_USER'] = "root"
app.config['SIWA_PASSWORD'] = "root"
scheduler = BackgroundScheduler()
app_logger = setup_logger("主进程")


class Task(BaseModel):
    task_name = "test"
    task_type = "system"
    creator = "admin"
    node = "192.168.1.1, 192.168.1.2"
    pid = ['1', '2']
    duration = 30


class TaskEdit(BaseModel):
    task_name = "test"
    task_description = "test describe"
    node = "192.168.1.1, 192.168.1.2"
    pid = ['1', '2']
    task_type = "system"


class SelectModel(BaseModel):
    name: str = "test"
    task_type: str = "system"


class SelectHistoryModel(BaseModel):
    name: str = "test"
    task_type: str = "system"
    number: int = 1


class ResultModel(BaseModel):
    name: str = "test"
    task_type: str = "system"
    number: int = 1
    ip: str = "192.168.1.1"


class QuerModel(BaseModel):
    name: str = "test"
    task_type: str = "system"


class Analyse(BaseModel):
    node = "192.168.1.1"
    start_time = "2023-08-01 15:25:26"
    duration = "60"


@app.before_request
def verify_internal_request():
    """ 检验请求中的头部 token """
    # 节点管理共享密钥
    if False:
        pass
    else:
        API_SECRET = "The platform allow token"
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"error": "Missing token"}), 401

        try:
            # 解析 JWT 令牌
            decoded_token = jwt.decode(token, API_SECRET, algorithms=["HS256"])
            # 1. 校验令牌是否过期
            exp = decoded_token.get("exp")
            if exp is None or datetime.datetime.utcnow() > datetime.datetime.utcfromtimestamp(exp):
                return jsonify({"error": "Token expired"}), 403

            # 2. 校验 api_secret 是否为 "api_allow"
            if decoded_token.get("api_secret") != "api_allow":
                return jsonify({"error": "Forbidden"}), 403

        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 403  # 处理其他无效令牌的错误


@app.route("/")
@siwa.doc(summary="获取分析版本信息", tags=["数据分析"], group="数据分析")
def url_analyse():
    """
    该函数用于执行URL分析。

    Returns:
        str: 返回分析的版本信息，此处为硬编码的字符串，表明所使用的分析版本。
    """
    return jsonify("analyse v3.1.0 Build on 202503170942")


@app.route("/task/create", methods=['POST'])
@siwa.doc(body=Task, summary="创建任务", tags=["数据分析"], group="数据分析")
def url_task_create():
    """
    创建任务的函数。

    根据传入的数据创建新任务。首先检查任务名是否已存在，然后验证任务名的格式，最后将任务信息插入数据库。

    参数:
    - data (dict): 包含任务信息的字典，必须包含任务名。

    返回:
    - dict: 创建任务的结果。如果成功，返回包含成功消息的字典；如果失败，返回包含错误消息的字典。
    """
    data = request.get_json()
    return_result = create_task(data)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/delete", methods=['GET'])
@siwa.doc(query=SelectModel, summary="删除任务", tags=["数据分析"], group="数据分析")
def url_task_delete():
    """
    删除指定的任务。

    参数:
    task_name (str): 要删除的任务名称。

    返回:
    dict: 删除操作的结果。如果任务删除成功，返回包含"success"键的消息；
          如果任务删除失败，返回包含"error"键和错误消息的字典。
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    return_result = delete_task(name, task_type)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/delete/history", methods=['GET'])
@siwa.doc(query=SelectHistoryModel, summary="删除任务执行历史", tags=["数据分析"], group="数据分析")
def url_task_history_delete():
    """
    删除指定的任务执行历史。

    参数:
    name (str): 要删除的任务名称。
    number (str): 要删除的任务执行次数。

    返回:
    dict: 删除操作的结果。如果任务删除成功，返回包含"success"键的消息；
          如果任务删除失败，返回包含"error"键和错误消息的字典。
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    return_result = delete_task_history(name, number, task_type)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/edit", methods=['POST'])
@siwa.doc(body=TaskEdit, summary="更新任务信息", tags=["数据分析"], group="数据分析")
def url_task_edit():
    """
    更新任务信息。

    通过传入的任务数据更新数据库中的任务信息。如果任务不存在、任务正在运行、任务名格式不正确或更新操作失败，则返回相应的错误信息。
    
    :return: 更新操作的结果，成功时返回成功信息，失败时返回错误信息。
    """
    data = request.get_json()
    return_result = update_task(data)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/select", methods=['GET'])
@siwa.doc(query=SelectModel, summary="选择任务", tags=["数据分析"], group="数据分析")
def url_task_select():
    """
    根据任务名称选择任务。
    
    从数据库中查询指定任务名称的任务配置，并返回任务相关的JMX列表。如果任务不存在或名称格式不正确，则返回错误信息。
    
    参数:
    - task_name: 任务名称，用于查询数据库中的任务配置。
    
    返回:
    - 如果任务存在且名称格式正确，返回该任务的JMX列表。
    - 如果任务不存在或名称格式不正确，返回包含错误信息的字典。
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    return_result = select_task(name, task_type)
    if return_result.get("error"):
        return return_result, 400
    else:
        return return_result


@app.route("/task/list", methods=['GET'])
@siwa.doc(summary="查询所有任务", tags=["数据分析"], group="数据分析")
def url_task_list():
    """
    从数据库中查询所有任务的信息。
    
    这个函数尝试从数据库中获取所有任务的列表，并返回这个列表。如果发生错误或者没有找到任务，
    它会返回一个包含错误信息的字典。
    
    Returns:
        list or dict: 如果查询成功，返回包含所有任务信息的列表；如果查询失败或没有找到任务，
                      返回一个包含错误信息的字典。
    """
    return_result = select_task_all()
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/exec", methods=['GET'])
@siwa.doc(query=SelectModel, summary="执行任务", tags=["数据分析"], group="数据分析")
def url_task_exec():
    """
    执行指定的任务。
    
    根据任务名称，从数据库中检索任务信息，并根据任务类型执行相应的操作。
    如果任务不存在、任务名格式不正确或任务正在运行，则返回错误信息。
    否则，根据任务类型启动相应的处理线程，并更新任务状态。
    
    参数:
    - task_name: 任务名称，用于识别和检索任务。
    
    返回:
    - 字典对象，包含任务执行的结果信息，成功时为{"success": "success"}，失败时包含错误信息。
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    return_result = exec_task(name, task_type)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/history", methods=['GET'])
@siwa.doc(query=SelectModel, summary="查询任务历史记录", tags=["数据分析"], group="数据分析")
def url_task_history():
    """
    根据任务名称查询任务的历史记录。

    本函数尝试从数据库中检索与给定任务名称匹配的历史记录。
    如果任务名称不存在或格式不正确，则返回错误信息。
    如果成功检索到历史记录，则返回这些记录。

    参数:
    - task_name: 待查询的任务名称。

    返回:
    - 如果任务名称不存在或格式不正确，返回一个包含错误信息的字典。
    - 如果查询成功，返回包含任务历史记录的字典。
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    return_result = select_task_history(name, task_type)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/task/history/number", methods=['GET'])
@siwa.doc(query=SelectHistoryModel, summary="查询任务执行历史", tags=["数据分析"], group="数据分析")
def url_task_history_number():
    """
    根据任务名称和运行次数，从数据库中查询并返回指定任务的历史运行时长数据。
    
    :return: 返回查询结果，如果任务不存在或参数不合法，则返回错误信息。
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    return_result = select_task_runtimes_history(name, number, task_type)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/result", methods=['GET'])
@siwa.doc(query=ResultModel, summary="获取任务结果", tags=["数据分析"], group="数据分析")
def url_result_get():
    """
    根据任务名称、编号和IP地址获取任务结果的URL。
    
    参数:
    - name: 任务名称。
    - number: 执行次数。
    - ip: IP地址。
    
    返回:
    - 如果任务类型为"function"，返回SVG图像的URL。
    - 如果任务类型为"system"，返回任务结果的字典或错误信息。
    """
    # 获取任务类型
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    ip = request.args.get('ip')

    if task_type == "function":
        # 构建SVG结果文件的路径
        path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
        # 以二进制模式打开文件，读取内容
        with open(path, 'rb') as f:
            svg = f.read()
        # 返回SVG内容的URL
        return send_file(io.BytesIO(svg), mimetype='image/svg+xml')
    elif task_type == "system":
        # 获取系统任务的结果
        return_result1 = result_select(name, number, ip, task_type)
        # 直接返回系统任务的结果
        return_result = return_result1
        # 检查结果是否为字典，以及是否包含错误信息
        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result
    elif task_type == "process" or task_type == "java":
        # 对于系统任务，查询并返回结果数据
        return_result1 = result_select(name, number, ip, task_type)
        return_result = return_result1
        # 处理返回结果，如果是字典且包含错误信息，返回错误信息和状态码400
        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
    else:
        # 获取非系统任务的结果
        return_result1 = result_select(name, number, ip, task_type)
        # 直接返回非系统任务的结果
        return_result = return_result1
        # 检查结果是否为字典，以及是否包含错误信息
        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result


@app.route("/result/<name>/<number>/<ip>", methods=['GET'])
@siwa.doc(summary="获取任务结果", tags=["数据分析"], group="数据分析")
def url_result_get_function(name, number, ip):
    """
    根据任务名称、编号和IP地址获取任务结果的URL。

    参数:
    - name: 任务名称。
    - number: 执行次数。
    - ip: IP地址。

    返回:
    - 如果任务类型为"function"，返回SVG图像的URL。
    - 如果任务类型为"system"，返回任务结果的字典或错误信息。
    """
    # 构建SVG结果文件的路径
    path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
    # 以二进制模式打开文件，读取内容
    with open(path, 'rb') as f:
        svg = f.read()
    # 返回SVG内容的URL
    return send_file(io.BytesIO(svg), mimetype='image/svg+xml')


@app.route("/data", methods=['GET'])
@siwa.doc(query=ResultModel, summary="获取数据", tags=["数据分析"], group="数据分析")
def url_data_get():
    """
    根据任务名称、执行次数和IP地址获取数据。
    
    参数:
    - name: 任务名称。
    - number: 执行次数。
    - ip: IP地址或进程分析的进程PID。
    
    返回:
    - 如果任务类型为"function"，返回SVG图像文件。
    - 如果任务类型为"system"或其它类型，返回任务的结果数据。
    """
    # 获取任务类型
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    ip = request.args.get('ip')

    if task_type == "system" or task_type == "function":
        # 对于系统任务，查询并返回结果数据
        return_result1 = result_data_select(name, number, ip, task_type)
        return_result = return_result1
        # 处理返回结果，如果是字典且包含错误信息，返回错误信息和状态码400
        if isinstance(return_result, dict):
            if return_result.get("error"):
                return return_result, 400
            else:
                return_result['result'] = f"{return_result1['result']}"
                return return_result
        else:
            return_result['result'] = f"{return_result1['result']}"
            return return_result
    elif task_type == "process" or task_type == "java":
        # 对于系统任务，查询并返回结果数据
        return_result1 = result_data_select(name, number, ip, task_type)
        return_result = return_result1
        # 处理返回结果，如果是字典且包含错误信息，返回错误信息和状态码400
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
        return {"error": "任务类型错误"}


@app.route("/format", methods=['GET'])
@siwa.doc(query=ResultModel, summary="获取数据格式", tags=["数据分析"], group="数据分析")
def url_data_get_format():
    """
    根据任务类型获取数据并以相应格式返回。
    
    参数:
    - name: 任务名称。
    - number: 任务执行次数。
    - ip: IP地址。
    
    返回:
    - 如果任务类型为"function"，返回SVG图像文件。
    - 如果任务类型为"system"或其它类型，返回处理后的数据结果。
    """
    # 获取任务类型
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    ip = request.args.get('ip')
    if task_type == "function":
        # 构建SVG文件路径并读取文件内容
        path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
        with open(path, 'rb') as f:
            svg = f.read()
        # 返回SVG文件内容
        return send_file(io.BytesIO(svg), mimetype='image/svg+xml')
    elif task_type == "system":
        # 对系统类型任务处理并返回结果
        return_result1 = result_data_select_format(name, number, ip, task_type)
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
        # 对于非系统类型任务处理并返回结果
        return_result1 = result_data_select_format(name, number, ip, task_type)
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


@app.route("/result/all", methods=['GET'])
@siwa.doc(query=QuerModel, summary="获取优化指导", tags=["数据分析"], group="数据分析")
def url_read_optimization_measure():
    """
    根据指标获取优化指导

    该函数通过GET请求接收一个指标名称作为参数，并返回与该指标相关的优化指导。
    主要用于根据特定的性能指标提供优化建议，比如CPU使用率过高时，提供具体的优化指导。

    Parameters:
    - name (str): 指标名称，例如"usage_user"，用于确定需要优化的性能指标。

    Returns:
    - dict: 包含优化指导的字典，例如{'优化指导': '查看TOP%user的进程，确定是哪些进程消耗的CPU资源过高，并分析进程的资源消耗情况，针对消耗资源占比较大的进程进行单独分析及优化'}
    """
    # 调用read_optimization_measure函数获取优化指导
    name = request.args.get('name')
    return_result = read_optimization_measure(name)

    # 根据返回结果的类型和内容，决定如何响应请求
    if isinstance(return_result, dict):
        # 如果返回结果中包含错误信息，则返回400状态码和错误信息
        if return_result.get("error"):
            return return_result, 400
        else:
            # 如果没有错误信息，则直接返回结果
            return return_result
    else:
        # 如果返回结果不是字典类型，直接返回结果
        return return_result


@app.route("/result/process", methods=['GET'])
@siwa.doc(query=QuerModel, summary="获取优化指导处理结果", tags=["数据分析"], group="数据分析")
def url_read_optimization_measure_process():
    """
    根据名称获取优化指导的处理结果。

    该函数是一个Flask路由处理器，用于处理GET请求，获取特定名称的优化指导的处理结果。

    :return: 返回一个包含优化指导处理结果的字典，如果出现错误，字典中将包含错误信息。
    """
    # 调用业务逻辑函数获取优化指导的处理结果
    name = request.args.get('name')
    return_result = read_optimization_measure_process(name)

    # 根据返回结果的类型和内容，决定HTTP响应的内容和状态码
    if isinstance(return_result, dict):
        if return_result.get("error"):
            # 如果存在错误信息，返回400状态码，表示客户端错误
            return return_result, 400
        else:
            # 如果没有错误信息，直接返回结果
            return return_result
    else:
        # 如果返回结果不是字典，直接返回结果
        return return_result


@app.route("/result/java", methods=['GET'])
@siwa.doc(query=QuerModel, summary="获取Java优化指导", tags=["数据分析"], group="数据分析")
def url_read_optimization_measure_java():
    """
    根据提供的名称获取Java环境下的资源优化指导。

    该函数首先会根据输入的名称调用read_optimization_measure_java函数来获取优化指导信息，
    然后根据返回结果的类型及内容决定最终返回给客户端的数据。如果返回结果是字典类型且包含"error"键，
    表示出现了错误，则返回400状态码及错误信息；如果返回结果是字典类型但不包含"error"键，则直接返回结果；
    如果返回结果不是字典类型，则直接返回结果。这种设计允许函数灵活处理不同类型的返回值，并给予客户端明确的响应。

    :return: 根据资源优化指导的查询结果，返回相应的数据或错误信息及状态码
    """
    name = request.args.get('name')
    return_result = read_optimization_measure_java(name)
    if isinstance(return_result, dict):
        if return_result.get("error"):
            return return_result, 400
        else:
            return return_result
    else:
        return return_result


@app.route("/analyse", methods=['POST'])
@siwa.doc(body=Analyse, summary="节点分析", tags=["数据分析"], group="数据分析")
def url_analyse_node():
    """
    直接对节点进行分析，参数为json格式：
    {
    "node": "192.168.1.1",
    "start_time": "2023-08-01 15:25:26",
    "duration": "60"
    }
    """
    try:
        data = request.get_json()
        node = data.get("node")
        start_time = data.get("start_time")
        duration = data.get("duration")
        if (node is None) | (start_time is None) | (duration is None):
            return {'error': "参数错误"}, 400
        sql = f"""SELECT `data` FROM `result_cache` WHERE `node` = :node AND `start_time` = :start_time AND `duration` = :duration AND `type` = 'result'"""
        sql_data = sql_execute(sql, {"node": f"{node}", "start_time": f"{start_time}", "duration": f"{duration}"}).get('fetchone')
        if sql_data:
            return eval(sql_data[0])
        else:
            sql_data = analyse_all(node, start_time, int(duration), "--", "0")
            sql = """INSERT INTO `result_cache` (`node`,`start_time`, `duration`, `data`, `type`)
                                VALUES (:node, :start_time, :duration, :data, 'result')"""
            sql_execute(sql, {"node": f"{node}", "start_time": f"{start_time}", "duration": f"{duration}", "data": f"{sql_data}"})
        return sql_data
    except Exception as ex:
        return {'error': f"参数错误:{ex}"}, 400


@app.route("/analyse/data", methods=['POST'])
@siwa.doc(body=Analyse, summary="节点数据分析", tags=["数据分析"], group="数据分析")
def url_analyse_node_data():
    """
    直接对节点进行分析，参数为json格式：
    {
    "node": "192.168.1.1",
    "start_time": "2023-08-01 15:25:26",
    "duration": "60"
    }
    """
    try:
        data = request.get_json()
        node = data.get("node")
        start_time = data.get("start_time")
        duration = data.get("duration")
        if (node is None) | (start_time is None) | (duration is None):
            return {'error': "参数错误"}, 400
        # return analyse_all_data(node,start_time,int(duration),"--","0")

        sql = f"""SELECT `data` FROM `result_cache` WHERE `node` = %s AND `start_time` = %s AND `duration` = %s AND `type` = 'result_all'"""
        sql_data = sql_execute(sql, {"node": f"{node}", "start_time": f"{start_time}", "duration": f"{duration}"}).get('fetchone')
        if sql_data:
            return eval(sql_data[0])
        else:
            analyse_data = analyse_all_data(node, start_time, int(duration), "--", "0")
            sql = """
            INSERT INTO `result_cache` (`node`,`start_time`, `duration`, `data`, `type`)
            VALUES (:node, :start_time, :duration, :data, 'result_all')"""
            sql_execute(sql, {"node": f"{node}", "start_time": f"{start_time}", "duration": f"{duration}", "data": f"{analyse_data}"})
            return analyse_data
    except Exception as ex:
        return {'error': f"参数错误:{ex}"}, 400


@app.route("/node/status/<ip>", methods=['get'])
@siwa.doc(summary="节点状态", tags=["数据分析"], group="数据分析")
def node_status(ip):
    """
    检查指定IP的节点是否在运行任务。

    参数:
    - ip: 要检查的节点的IP地址。

    返回:
    - 如果IP地址无效，返回包含错误信息的字典和HTTP状态码400。
    - {'status': 'stop'}。
    """
    # 检查IP地址的有效性
    if ip_address(ip):
        pass
    else:
        # 如果IP地址无效，返回错误信息和HTTP状态码
        return {"error": "非法IP地址"}, 400
    # 执行停止节点操作并获取结果
    return_result = get_node_running(ip)
    return return_result


class Application(BaseApplication):
    def load_config(self):
        app_config = read_app_config()
        s = self.cfg.set
        s("bind", f"{app_config.get('host')}:{app_config['port']}")
        s("workers", app_config['process_num'])
        s("threads", app_config['thread_num'])
        s("timeout", 3600)
        s("worker_class", 'gevent')
        s("worker_connections", 10240)
        # s("log_lever", "warning")
        s("accesslog", f"logs/access.log")
        s("errorlog", f"logs/error.log")
        s("access_log_format", '%(t)s "%(r)s" %(s)s %(b)s %(D)s "%(a)s"')

    def load(self):
        return app


class ApplicationLog(BaseApplication):
    def load_config(self):
        s = self.cfg.set
        s("bind", f"unix:/tmp/load_log.sock")
        s("workers", 1)
        s("timeout", 864000)
        s("worker_class", 'gevent')
        s("worker_connections", 10240)
        s("accesslog", f"logs/access.log")
        s("errorlog", f"logs/error.log")
        s("access_log_format", '%(t)s "%(r)s" %(s)s %(b)s %(D)s "%(a)s"')

    def load(self):
        return monitor_processes()


def monitor_processes():
    log_times = 0
    while True:
        time.sleep(90)
        try:
            file_path = 'logs/app.log'
            file_path_access = 'logs/access.log'
            file_path_error = 'logs/error.log'
            now_time = datetime.datetime.now()
            hour = now_time.hour

            if hour == 0 and log_times == 0:
                shutil.copy(file_path, f'logs/app_{datetime.datetime.now().strftime("%Y-%m-%d")}.log')
                shutil.copy(file_path_access, f'logs/access_{datetime.datetime.now().strftime("%Y-%m-%d")}.log')
                shutil.copy(file_path_error, f'logs/error_{datetime.datetime.now().strftime("%Y-%m-%d")}.log')
                # 删除10天前的日志文件
                log_days = read_log_days()
                ten_days_ago = now_time - datetime.timedelta(days=log_days)
                date_str = ten_days_ago.strftime("%Y-%m-%d")

                for old_file in [f'logs/app_{date_str}.log', f'logs/error_{date_str}.log',
                                 f'logs/access_{date_str}.log']:
                    if os.path.exists(old_file):
                        os.remove(old_file)
                        app_logger.info(f"Deleted old log file: {old_file}")
                log_times = 1
                with open(file_path, 'w') as file:
                    pass
                with open(file_path_access, 'w') as file:
                    pass
                with open(file_path_error, 'w') as file:
                    pass
            elif hour == 1:
                log_times = 0
        except Exception as ex:
            traceback.print_exc()
            app_logger.error(f"{ex}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="My Python Application")
    parser.add_argument("--version", action="store_true", help="Show the version and exit")
    args = parser.parse_args()
    if args.version:
        print("analyse v3.1.0 Build on 202503170942")
    else:
        thread1 = Process(target=ApplicationLog().run, name='monitor_processes')
        thread1.start()
        try:
            config_dict = read_app_config()
            print(f" starting up on http://{config_dict['host']}:{config_dict['port']}")
            Application().run()
        except Exception as e:
            print(111111)
            print(f"{e}")
