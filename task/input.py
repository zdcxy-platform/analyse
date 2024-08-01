import re


def str_num(input_str):
    """
    验证输入字符串是否仅包含字母和数字。

    :param input_str: 需要验证的输入字符串。
    :return: 如果字符串是字母数字的，返回True；否则返回False。
    """
    # 定义一个正则表达式模式，该模式包括数字、字母、下划线及中文字符
    pattern = re.compile(r'^[0-9a-zA-Z_\u4e00-\u9fa5]+$')
    # 使用正则表达式匹配输入字符串，如果匹配成功，则返回True；否则返回False
    return bool(pattern.match(input_str))


def num_sub(input_str):
    """
    验证输入字符串是否仅由字母、数字和连字符组成。

    :param input_str: 需要验证的输入字符串。
    :return: 如果字符串为字母数字混合且包含连字符则返回True，否则返回False。
    """
    # 使用正则表达式匹配仅由数字和连字符组成的字符串
    pattern = re.compile(r'^[0-9-]+$')
    # 返回匹配结果的布尔值，用于指示是否匹配成功
    return bool(pattern.match(input_str))


def ip_address(ip_str):
    """
    验证输入字符串是否为有效的IP地址。

    :param ip_str: 待验证的输入字符串。
    :return: 如果字符串是有效的IP地址则返回True，否则返回False。
    """
    # 编译正则表达式模式以匹配IP地址格式
    pattern = re.compile(r'^(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.' 
                         r'(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.' 
                         r'(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.' 
                         r'(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$')
    # 使用编译后的正则表达式匹配输入字符串，并将结果作为布尔值返回
    return bool(pattern.match(ip_str))


def validate_port(port_str):
    """
    验证输入字符串是否为有效的端口号。

    参数:
    port_str (str): 待验证的输入字符串。

    返回:
    bool: 如果字符串是有效的端口号则返回True，否则返回False。
    """
    # 检查输入是否为整数类型，并判断其是否在端口号的有效范围内
    if isinstance(port_str, int):
        if 1 <= port_str <= 65535:
            return True
        else:
            return False

    # 使用正则表达式匹配合法的端口号字符串
    pattern = re.compile(r'^[1-9]\d{0,4}$|^[1-5]\d{4}$|^[6][0-4]\d{3}$|^[6][5][0-4]\d{2}$|^[6][5][5][0-2]\d{1}$|^[0]$')
    return bool(pattern.match(port_str))


def integer_or_string(input_value):
    """
    验证输入值是否为整数或包含有效数字的字符串。

    参数:
    input_value: 要验证的输入值。

    返回:
    如果值是整数或有效的数字字符串，则返回True，否则返回False。
    """
    # 检查输入值是否为整数
    if isinstance(input_value, int):
        # 只有非负整数被认为是有效的
        return input_value >= 0
    # 检查输入值是否为字符串
    elif isinstance(input_value, str):
        try:
            # 尝试将字符串转换为整数
            int_value = int(input_value)
            # 只有非负整数被认为是有效的
            return int_value >= 0
        except ValueError:
            # 如果转换失败，返回False
            return False
    # 如果输入值既不是整数也不是字符串，返回False
    else:
        return False


def integer_or_string_1(input_value):
    """
    验证输入值是否为正整数或包含有效正数的字符串。

    参数:
    input_value: 需要验证的输入值。

    返回:
    如果值是正整数或有效的正数字符串则返回True，否则返回False。
    """
    if isinstance(input_value, int):
        # 检查输入值是否为正整数
        return input_value > 0
    elif isinstance(input_value, str):
        try:
            # 尝试将字符串转换为整数
            int_value = int(input_value)
            # 检查转换后的整数值是否为正数
            return int_value > 0
        except ValueError:
            # 如果转换失败，返回False
            return False
    else:
        # 如果输入值既不是整数也不是字符串，返回False
        return False
