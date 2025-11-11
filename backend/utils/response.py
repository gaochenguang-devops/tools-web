"""
统一的API响应格式工具
"""
from flask import jsonify
from datetime import datetime
from enum import IntEnum


class ErrorCode(IntEnum):
    """API错误码定义"""
    # 成功
    SUCCESS = 0
    
    # 客户端错误 (1000-1999)
    INVALID_PARAM = 1001          # 参数错误
    MISSING_PARAM = 1002          # 缺少参数
    PARAM_OUT_OF_RANGE = 1003     # 参数超出范围
    INVALID_FORMAT = 1004         # 格式错误
    RESOURCE_NOT_FOUND = 1005     # 资源不存在
    METHOD_NOT_ALLOWED = 1006     # 方法不允许
    
    # 服务端错误 (5000-5999)
    SERVER_ERROR = 5000           # 服务器内部错误
    EXTERNAL_API_ERROR = 5001     # 外部API错误


def success_response(data=None, message="操作成功"):
    """
    成功响应
    
    Args:
        data: 响应数据
        message: 响应消息
    
    Returns:
        (response, status_code)
    """
    return jsonify({
        'code': ErrorCode.SUCCESS,
        'message': message,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }), 200


def error_response(code, message, data=None, http_status=400):
    """
    错误响应
    
    Args:
        code: 错误码 (ErrorCode枚举)
        message: 错误消息
        data: 额外数据（可选）
        http_status: HTTP状态码
    
    Returns:
        (response, status_code)
    """
    return jsonify({
        'code': int(code),
        'message': message,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }), http_status


# 常用响应快捷方法
def ok(data=None, message="操作成功"):
    """成功响应"""
    return success_response(data=data, message=message)


def bad_request(message, data=None):
    """400 错误 - 请求参数错误"""
    return error_response(
        code=ErrorCode.INVALID_PARAM,
        message=message,
        data=data,
        http_status=400
    )


def not_found(message="资源不存在"):
    """404 错误 - 资源不存在"""
    return error_response(
        code=ErrorCode.RESOURCE_NOT_FOUND,
        message=message,
        http_status=404
    )


def server_error(message="服务器内部错误"):
    """500 错误 - 服务器错误"""
    return error_response(
        code=ErrorCode.SERVER_ERROR,
        message=message,
        http_status=500
    )


def method_not_allowed(message="请求方法不允许"):
    """405 错误 - 方法不允许"""
    return error_response(
        code=ErrorCode.METHOD_NOT_ALLOWED,
        message=message,
        http_status=405
    )
