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


def perf_analyse_top30(data):
    """
    执行性能分析的顶级函数，负责协调不同组件以完成性能分析任务。

    参数:
    data (dict): 包含性能分析任务相关信息的字典，如任务名称、运行次数和节点信息。

    返回:
    data_children (list): 读取并处理性能分析数据后的结果列表，用于进一步处理或展示。
    """
    try:
        # 记录输入数据以调试信息级别记录日志
        app_logger.debug(f"perf_analyse_svg {data}")

        # 获取应用程序的路径
        path = get_app_path()

        # 构造性能分析数据的路径
        path2 = f"{path}/data/{data.get('task_name')}/{data.get('runtimes')}/{data.get('node')}"

        # 构造执行性能分析命令的字符串
        command = f"cd {path}/FlameGraph;perf script -i {path2}/perf.data | ./stackcollapse-perf.pl > {path2}/out.txt"

        # 执行性能分析命令
        subprocess.run(command, shell=True, check=True, text=True, capture_output=False)

        # 读取并处理性能分析数据
        data_children = read_file_and_split_lines(f"{path2}/out.txt")

        # 返回处理后的数据
        return data_children
    except Exception as e:
        # 记录错误信息
        app_logger.error(e)
        # 返回错误信息作为字典
        return {"error": f"{e}"}


def merge_trees(trees):
    """
    合并多个行为树为一个行为树。

    参数:
    trees (list): 包含多个行为树的列表。

    返回:
    list: 合并后的行为树。
    """

    def merge(node_list, depth=0):
        """
        递归合并行为树节点。

        参数:
        node_list (list): 待合并的节点列表。
        depth (int): 当前递归深度，默认为0。

        返回:
        list: 合并后的节点列表。
        """
        # 超过最大递归深度时返回空列表
        if depth > 10:
            return []
        children = {}
        for node in node_list:
            # 忽略非字典或空节点
            if not isinstance(node, dict) or not node:
                continue
            key = (node['function'],)
            if key not in children:
                children[key] = node
            else:
                existing_node = children[key]
                # 合并节点的数字值
                existing_node['numbers'] = existing_node.get('numbers', 0) + node.get('numbers', 0)
                # 递归合并子节点
                existing_node['children'] = merge(existing_node.get('children', []) + node.get('children', []),
                                                  depth + 1)
        return list(children.values())

    # 过滤掉空树
    filtered_trees = [tree for tree in trees if tree]
    # 合并过滤后的树
    merged_tree = merge(filtered_trees)
    return merged_tree


def convert_to_percentage(tree, total=2678970678):
    """
    将树结构中的数字转换为占总数的百分比。

    遍历树结构，将每个节点中的数字转换为占总数的百分比，并保留两位小数。
    参数:
    - tree: 树结构数据，其中包含需要转换的数字。
    - total: 总数，用于计算百分比，默认值为2678970678。

    返回:
    - 转换后的树结构数据。
    """

    def dfs(node, depth=0):
        """
        深度优先搜索遍历树节点，递归地将节点中的数字转换为百分比。

        参数:
        - node: 当前遍历的树节点。
        - depth: 当前节点的深度，用于控制递归深度，默认为0。
        """
        # 控制递归深度，避免过深导致的性能问题
        if depth > 5:
            return
        # 如果节点中包含'numbers'，则计算其占总数的百分比
        if 'numbers' in node:
            node['percentage'] = round((node['numbers'] / total) * 100, 2)
        # 递归处理子节点
        for child in node.get('children', []):
            dfs(child, depth + 1)

    # 遍历树的每个根节点，开始深度优先搜索
    for root in tree:
        dfs(root)
    return tree


def get_top_n_nodes(tree, n=3):
    """
    获取树结构中比例最高的n个节点。

    :param tree: 树结构列表，每个元素是一个包含'children'键的字典
    :param n: 要获取的节点数量，默认为3
    :return: 比例最高的n个节点的列表
    """

    # 深度优先搜索函数，用于遍历树结构并收集节点
    def dfs(node, depth=0):
        # 如果深度超过5，则停止递归，防止栈溢出
        if depth > 10:
            return
        # 将当前节点添加到节点列表中
        nodes.append(node)
        # 递归遍历当前节点的所有子节点
        for child in node.get('children', []):
            dfs(child, depth + 1)

    # 初始化节点列表
    nodes = []
    # 遍历树中的每个根节点并调用深度优先搜索
    for root in tree:
        dfs(root)

    # 按 percentage 降序排序，确保每个节点都有 'percentage' 键
    sorted_nodes = sorted(nodes, key=lambda x: x.get('percentage', 0), reverse=True)

    # 取前 n 个节点
    top_n_nodes = sorted_nodes[:n]
    return top_n_nodes


def read_file_and_split_lines(file_path):
    """
    打开文件并逐行读取内容，使用分号分割每行数据，并存储到数组中。

    :param file_path: 文件路径。
    :return: 包含每行数据分割后的列表的列表。
    """
    try:
        # 打开文件
        with open(file_path, 'r') as file:
            # 存储分割后的数据
            data = []
            # 逐行读取文件内容
            for line in file:
                # 初始化一个字典来存储每行数据
                data_child = {}
                # 使用分号分割每行数据，并去除首尾空白字符
                split_data = [item.strip() for item in line.strip().split(';')]
                # 提取最后一个元素中的数字
                numbers = int(split_data[-1].strip().split(' ')[-1])
                # 更新最后一个元素，移除提取的数字
                split_data[-1] = split_data[-1].strip().split(' ')[0]
                # 遍历分割后的数据，构建数据结构
                for i in range(1, len(split_data) + 1):
                    if data_child:
                        # 如果data_child已有内容，则将其作为子节点添加到新节点中
                        data_child = {'function': split_data[len(split_data) - i], 'numbers': numbers,
                                      'children': [data_child]}
                    else:
                        # 如果data_child为空，则直接构建一个新的节点
                        data_child = {'function': split_data[len(split_data) - i], 'numbers': numbers}
                # 将构建的数据添加到data列表中
                data.append(data_child)

        # 初始化总数变量
        number_all = 0
        # 计算所有numbers的总和
        for i in data:
            if i.get('numbers'):
                number_all = number_all + i.get('numbers')
        # print(number_all)
        # 合并树结构
        data_tmp = merge_trees(data)
        # 转换为百分比
        data_tmp_per = convert_to_percentage(data_tmp, number_all)
        # 获取百分比最高的30个节点
        data_children = get_top_n_nodes(data_tmp_per, 30)
        # data_all = {'function': 'all', 'numbers': number_all, 'children': data_children}
        # 记录日志
        app_logger.error(data_children)
        # print(len(data_children))
        # 返回结果
        return data_children
    except FileNotFoundError:
        # 文件未找到时的错误处理
        app_logger.error(f"文件未找到: {file_path}")
        return []
    except IOError:
        # 读取文件错误时的错误处理
        app_logger.error(f"读取文件时发生错误: {file_path}")
        return []
