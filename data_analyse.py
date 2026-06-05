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

siwa = SiwaDoc(app, title="analyse", description="数据分析服务")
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
            if token.startswith('Bearer '):
                token = token[7:]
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
@siwa.doc(summary="获取分析服务版本信息", tags=["数据分析"], group="数据分析")
def url_analyse():
    """
    获取分析服务版本信息

    【返回数据】
        服务版本和构建信息
    """
    return jsonify("analyse v3.1.0 Build on 202503170942")


@app.route("/task/create", methods=['POST'])
@siwa.doc(body=Task, summary="创建分析任务", tags=["数据分析"], group="数据分析")
def url_task_create():
    """
    创建分析任务

    【请求参数】
        task_name       : 任务名称（必填）
        task_type       : 任务类型（system/function/process/java）
        creator         : 创建人
        node            : 目标节点
        pid             : 进程ID列表
        duration        : 采集时长

    【返回数据】
        创建结果

    【异常处理】
        失败时返回错误信息，HTTP状态码400
    """
    data = request.get_json()
    result = create_task(data)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/task/delete", methods=['GET'])
@siwa.doc(query=SelectModel, summary="删除分析任务", tags=["数据分析"], group="数据分析")
def url_task_delete():
    """
    删除分析任务

    【请求参数】
        name      : 任务名称
        task_type : 任务类型

    【返回数据】
        删除结果
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    result = delete_task(name, task_type)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/task/delete/history", methods=['GET'])
@siwa.doc(query=SelectHistoryModel, summary="删除任务执行历史", tags=["数据分析"], group="数据分析")
def url_task_history_delete():
    """
    删除任务执行历史记录

    【请求参数】
        name      : 任务名称
        task_type : 任务类型
        number    : 执行次数

    【返回数据】
        删除结果
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    result = delete_task_history(name, number, task_type)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/task/edit", methods=['POST'])
@siwa.doc(body=TaskEdit, summary="更新任务信息", tags=["数据分析"], group="数据分析")
def url_task_edit():
    """
    更新分析任务信息

    【请求参数】
        task_name       : 任务名称（必填）
        task_description: 任务描述
        node            : 目标节点
        pid             : 进程ID列表
        task_type       : 任务类型

    【返回数据】
        更新结果
    """
    data = request.get_json()
    result = update_task(data)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/task/select", methods=['GET'])
@siwa.doc(query=SelectModel, summary="查询任务详情", tags=["数据分析"], group="数据分析")
def url_task_select():
    """
    查询任务详情

    【请求参数】
        name      : 任务名称
        task_type : 任务类型

    【返回数据】
        任务配置信息
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    result = select_task(name, task_type)

    if result.get("error"):
        return result, 400
    return result


@app.route("/task/list", methods=['GET'])
@siwa.doc(summary="查询所有任务", tags=["数据分析"], group="数据分析")
def url_task_list():
    """
    查询所有分析任务列表

    【返回数据】
        任务列表
    """
    result = select_task_all()

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/task/exec", methods=['GET'])
@siwa.doc(query=SelectModel, summary="执行分析任务", tags=["数据分析"], group="数据分析")
def url_task_exec():
    """
    执行分析任务

    【请求参数】
        name      : 任务名称
        task_type : 任务类型

    【返回数据】
        执行结果

    【业务说明】
        异步执行任务，返回执行状态
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    result = exec_task(name, task_type)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/task/history", methods=['GET'])
@siwa.doc(query=SelectModel, summary="查询任务历史记录", tags=["数据分析"], group="数据分析")
def url_task_history():
    """
    查询任务执行历史记录

    【请求参数】
        name      : 任务名称
        task_type : 任务类型

    【返回数据】
        历史执行记录列表
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    result = select_task_history(name, task_type)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/task/history/number", methods=['GET'])
@siwa.doc(query=SelectHistoryModel, summary="查询指定次数执行历史", tags=["数据分析"], group="数据分析")
def url_task_history_number():
    """
    查询指定执行次数的历史记录

    【请求参数】
        name      : 任务名称
        task_type : 任务类型
        number    : 执行次数

    【返回数据】
        指定次数的执行记录详情
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    result = select_task_runtimes_history(name, number, task_type)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/result", methods=['GET'])
@siwa.doc(query=ResultModel, summary="获取任务结果", tags=["数据分析"], group="数据分析")
def url_result_get():
    """
    获取任务执行结果

    【请求参数】
        name      : 任务名称
        task_type : 任务类型
        number    : 执行次数
        ip        : 节点IP

    【返回数据】
        - function类型：返回SVG图表
        - system/process/java类型：返回结果数据

    【业务说明】
        根据任务类型返回不同格式的结果数据
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    ip = request.args.get('ip')

    if task_type == "function":
        path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
        with open(path, 'rb') as f:
            svg = f.read()
        return send_file(io.BytesIO(svg), mimetype='image/svg+xml')

    elif task_type in ["system", "process", "java"]:
        result = result_select(name, number, ip, task_type)
        if isinstance(result, dict):
            if result.get("error"):
                return result, 400
            result['result'] = str(result.get('result', ''))
            return result
        return result

    else:
        result = result_select(name, number, ip, task_type)
        if isinstance(result, dict):
            if result.get("error"):
                return result, 400
            result['result'] = str(result.get('result', ''))
            return result
        return result


@app.route("/result/<name>/<number>/<ip>", methods=['GET'])
@siwa.doc(summary="获取功能任务SVG结果", tags=["数据分析"], group="数据分析")
def url_result_get_function(name, number, ip):
    """
    获取功能任务的SVG结果图表

    【请求参数】
        name   : 任务名称（路径参数）
        number : 执行次数（路径参数）
        ip     : 节点IP（路径参数）

    【返回数据】
        SVG格式的图表文件
    """
    path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
    with open(path, 'rb') as f:
        svg = f.read()
    return send_file(io.BytesIO(svg), mimetype='image/svg+xml')


@app.route("/data", methods=['GET'])
@siwa.doc(query=ResultModel, summary="获取原始数据", tags=["数据分析"], group="数据分析")
def url_data_get():
    """
    获取任务执行的原始数据

    【请求参数】
        name      : 任务名称
        task_type : 任务类型
        number    : 执行次数
        ip        : 节点IP

    【返回数据】
        原始监控数据
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    ip = request.args.get('ip')

    if task_type in ["system", "function", "process", "java"]:
        result = result_data_select(name, number, ip, task_type)
        if isinstance(result, dict):
            if result.get("error"):
                return result, 400
            result['result'] = str(result.get('result', ''))
            return result
        return result
    else:
        return {"error": "任务类型错误"}, 400


@app.route("/format", methods=['GET'])
@siwa.doc(query=ResultModel, summary="获取格式化数据", tags=["数据分析"], group="数据分析")
def url_data_get_format():
    """
    获取格式化后的数据

    【请求参数】
        name      : 任务名称
        task_type : 任务类型
        number    : 执行次数
        ip        : 节点IP

    【返回数据】
        格式化后的结果数据

    【业务说明】
        function类型返回SVG图表
        其他类型返回格式化的JSON数据
    """
    name = request.args.get('name')
    task_type = request.args.get('task_type')
    number = request.args.get('number')
    ip = request.args.get('ip')

    if task_type == "function":
        path = f"{get_app_path()}/data/{name}/{number}/{ip}/out.svg"
        with open(path, 'rb') as f:
            svg = f.read()
        return send_file(io.BytesIO(svg), mimetype='image/svg+xml')

    else:
        result = result_data_select_format(name, number, ip, task_type)
        if isinstance(result, dict):
            if result.get("error"):
                return result, 400
            result['result'] = str(result.get('result', ''))
            return result
        return result


@app.route("/result/all", methods=['GET'])
@siwa.doc(query=QuerModel, summary="获取优化指导", tags=["数据分析"], group="数据分析")
def url_read_optimization_measure():
    """
    获取性能指标优化指导

    【请求参数】
        name : 指标名称（如usage_user）

    【返回数据】
        优化建议文本

    【业务说明】
        根据性能指标名称返回对应的优化指导建议
    """
    name = request.args.get('name')
    result = read_optimization_measure(name)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/result/process", methods=['GET'])
@siwa.doc(query=QuerModel, summary="获取进程优化指导", tags=["数据分析"], group="数据分析")
def url_read_optimization_measure_process():
    """获取进程相关的优化指导"""
    name = request.args.get('name')
    result = read_optimization_measure_process(name)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/result/java", methods=['GET'])
@siwa.doc(query=QuerModel, summary="获取Java优化指导", tags=["数据分析"], group="数据分析")
def url_read_optimization_measure_java():
    """获取Java应用相关的优化指导"""
    name = request.args.get('name')
    result = read_optimization_measure_java(name)

    if isinstance(result, dict):
        if result.get("error"):
            return result, 400
        return result
    return result


@app.route("/analyse", methods=['POST'])
@siwa.doc(body=Analyse, summary="节点性能分析", tags=["数据分析"], group="数据分析")
def url_analyse_node():
    """
    节点性能分析

    【请求参数】
        node       : 节点IP地址
        start_time : 分析开始时间（格式：YYYY-MM-DD HH:MM:SS）
        duration   : 分析时长（秒）

    【返回数据】
        性能分析结果，包含资源使用、瓶颈分析等

    【缓存机制】
        分析结果会缓存到数据库，相同参数请求直接返回缓存结果
    """
    try:
        data = request.get_json()
        node = data.get("node")
        start_time = data.get("start_time")
        duration = data.get("duration")

        if None in (node, start_time, duration):
            return {'error': "参数错误"}, 400

        # 查询缓存
        sql = """SELECT `data` FROM `result_cache` 
                 WHERE `node` = :node AND `start_time` = :start_time 
                 AND `duration` = :duration AND `type` = 'result'"""
        cached = sql_execute(sql, {"node": node, "start_time": start_time, "duration": duration}).get('fetchone')

        if cached:
            return eval(cached[0])

        # 执行分析
        result = analyse_all(node, start_time, int(duration), "--", "0")

        # 缓存结果
        sql = """INSERT INTO `result_cache` (`node`,`start_time`, `duration`, `data`, `type`)
                 VALUES (:node, :start_time, :duration, :data, 'result')"""
        sql_execute(sql, {"node": node, "start_time": start_time, "duration": duration, "data": str(result)})

        return result

    except Exception as ex:
        return {'error': f"参数错误:{ex}"}, 400


@app.route("/analyse/data", methods=['POST'])
@siwa.doc(body=Analyse, summary="节点性能数据分析", tags=["数据分析"], group="数据分析")
def url_analyse_node_data():
    """
    获取节点性能分析数据（详细版）

    【请求参数】
        node       : 节点IP地址
        start_time : 分析开始时间
        duration   : 分析时长（秒）

    【返回数据】
        详细的性能分析数据

    【缓存机制】
        分析结果会缓存到数据库
    """
    try:
        data = request.get_json()
        node = data.get("node")
        start_time = data.get("start_time")
        duration = data.get("duration")

        if None in (node, start_time, duration):
            return {'error': "参数错误"}, 400

        # 查询缓存
        sql = """SELECT `data` FROM `result_cache` 
                 WHERE `node` = :node AND `start_time` = :start_time 
                 AND `duration` = :duration AND `type` = 'result_all'"""
        cached = sql_execute(sql, {"node": node, "start_time": start_time, "duration": duration}).get('fetchone')

        if cached:
            return eval(cached[0])

        # 执行分析
        result = analyse_all_data(node, start_time, int(duration), "--", "0")

        # 缓存结果
        sql = """INSERT INTO `result_cache` (`node`,`start_time`, `duration`, `data`, `type`)
                 VALUES (:node, :start_time, :duration, :data, 'result_all')"""
        sql_execute(sql, {"node": node, "start_time": start_time, "duration": duration, "data": str(result)})

        return result

    except Exception as ex:
        return {'error': f"参数错误:{ex}"}, 400


@app.route("/node/status/<ip>", methods=['get'])
@siwa.doc(summary="获取节点任务状态", tags=["数据分析"], group="数据分析")
def node_status(ip):
    """
    获取节点任务运行状态

    【请求参数】
        ip : 节点IP地址（路径参数）

    【返回数据】
        {'status': 'stop'} 或 {'status': 'running'}

    【业务说明】
        检查指定节点是否有任务正在运行
    """
    if not ip_address(ip):
        return {"error": "非法IP地址"}, 400

    return get_node_running(ip)


class Application(BaseApplication):
    """Flask应用Gunicorn启动配置"""

    def load_config(self):
        app_config = read_app_config()
        s = self.cfg.set
        s("bind", f"{app_config.get('host')}:{app_config['port']}")
        s("workers", app_config['process_num'])
        s("threads", app_config['thread_num'])
        s("timeout", 3600)
        s("worker_class", 'gevent')
        s("worker_connections", 10240)
        s("accesslog", f"logs/access.log")
        s("errorlog", f"logs/error.log")
        s("access_log_format", '%(t)s "%(r)s" %(s)s %(b)s %(D)s "%(a)s"')

    def load(self):
        return app


class ApplicationLog(BaseApplication):
    """日志守护进程Gunicorn配置"""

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
    """
    日志轮转守护进程

    【业务说明】
        每90秒检查一次，在每天0点时执行日志轮转：
        1. 备份当前日志文件（添加日期后缀）
        2. 清空原日志文件
        3. 删除超过指定天数的旧日志文件

    【配置说明】
        日志保留天数通过 read_log_days() 配置
    """
    log_times = 0

    while True:
        time.sleep(90)

        try:
            log_files = ['logs/app.log', 'logs/access.log', 'logs/error.log']
            now_time = datetime.datetime.now()
            hour = now_time.hour

            if hour == 0 and log_times == 0:
                # 备份日志文件
                for file_path in log_files:
                    if os.path.exists(file_path):
                        backup_path = f'{file_path}_{now_time.strftime("%Y-%m-%d")}'
                        shutil.copy(file_path, backup_path)

                # 删除过期日志
                log_days = read_log_days()
                expire_date = now_time - datetime.timedelta(days=log_days)
                date_str = expire_date.strftime("%Y-%m-%d")

                for file_path in log_files:
                    old_file = f'{file_path}_{date_str}'
                    if os.path.exists(old_file):
                        os.remove(old_file)
                        app_logger.info(f"Deleted old log file: {old_file}")

                # 清空原日志文件
                for file_path in log_files:
                    if os.path.exists(file_path):
                        with open(file_path, 'w') as f:
                            pass

                log_times = 1

            elif hour == 1:
                log_times = 0

        except Exception as ex:
            traceback.print_exc()
            app_logger.error(f"{ex}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="数据分析服务")
    parser.add_argument("--version", action="store_true", help="显示版本信息")
    args = parser.parse_args()

    if args.version:
        print("analyse v3.1.0 Build on 202503170942")
    else:
        # 启动日志守护进程
        thread1 = Process(target=ApplicationLog().run, name='monitor_processes')
        thread1.start()

        try:
            config_dict = read_app_config()
            print(f"Starting up on http://{config_dict['host']}:{config_dict['port']}")
            Application().run()
        except Exception as e:
            print(f"{e}")
