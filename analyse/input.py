import re

import re



def str_num(input_str):
    """
    Validate if the input string contains only letters and numbers.

    :param input_str: Input string to be validated.
    :return: True if the string is alphanumeric, False otherwise.
    """
    pattern = re.compile(r'^[0-9a-zA-Z_\u4e00-\u9fa5]+$')
    return bool(pattern.match(input_str))

def num_sub(input_str):
    """
    Validate if the input string contains only letters, numbers, and hyphens.

    :param input_str: Input string to be validated.
    :return: True if the string is alphanumeric with hyphens, False otherwise.
    """
    pattern = re.compile(r'^[0-9-]+$')
    return bool(pattern.match(input_str))



def ip_address(ip_str):
    """
    Validate if the input string is a valid IP address.

    :param ip_str: Input string to be validated.
    :return: True if the string is a valid IP address, False otherwise.
    """
    pattern = re.compile(r'^(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.'
                         r'(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.'
                         r'(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.'
                         r'(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$')
    return bool(pattern.match(ip_str))


def validate_port(port_str):
    """
    Validate if the input string is a valid port number.

    :param port_str: Input string to be validated.
    :return: True if the string is a valid port number, False otherwise.
    """
    if isinstance(port_str, int):
        if port_str >= 1 & port_str <= 65535:
            return True
        else:
            return False
    pattern = re.compile(r'^[1-9]\d{0,4}$|^[1-5]\d{4}$|^[6][0-4]\d{3}$|^[6][5][0-4]\d{2}$|^[6][5][5][0-2]\d{1}$|^[0]$')
    return bool(pattern.match(port_str))


def integer_or_string(input_value):
    """
    Validate if the input value is an integer or a string containing a valid number.

    :param input_value: Input value to be validated.
    :return: True if the value is an integer or a valid numeric string, False otherwise.
    """
    if isinstance(input_value, int):
        if input_value >= 0:
            return True
        else:
            return False
    elif isinstance(input_value, str):
        try:
            # 尝试将字符串转换为整数
            int_value = int(input_value)
            if int_value >= 0:
                return True
            else:
                return False
        except ValueError:
            return False
    else:
        return False


def integer_or_string_1(input_value):
    """
    Validate if the input value is an integer or a string containing a valid number.

    :param input_value: Input value to be validated.
    :return: True if the value is an integer or a valid numeric string, False otherwise.
    """
    if isinstance(input_value, int):
        if input_value > 0:
            return True
        else:
            return False
    elif isinstance(input_value, str):
        try:
            # 尝试将字符串转换为整数
            int_value = int(input_value)
            if int_value > 0:
                return True
            else:
                return False
        except ValueError:
            return False
    else:
        return False