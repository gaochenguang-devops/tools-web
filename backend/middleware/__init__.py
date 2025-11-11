"""
Flask中间件和工具函数
"""
from flask import request
from utils.logger import app_logger, api_logger
import time


def get_client_ip():
    """获取真实的客户端IP地址"""
    # 按优先级依次尝试获取
    if request.headers.get('X-Forwarded-For'):
        # 如果有多个IP，取第一个（最原始的客户端IP）
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr


def setup_middleware(app):
    """设置Flask中间件"""
    
    # 请求计时中间件
    @app.before_request
    def before_request():
        request.start_time = time.time()

    @app.after_request
    def after_request(response):
        duration = time.time() - request.start_time
        client_ip = get_client_ip()
        
        # 扩展的请求信息记录
        request_info = {
            "method": request.method,
            "path": request.path,
            "status_code": response.status_code,
            "duration": f"{duration:.3f}s",
            "client_ip": client_ip,
            "x_forwarded_for": request.headers.get('X-Forwarded-For', '-'),
            "x_real_ip": request.headers.get('X-Real-IP', '-'),
            "host": request.headers.get('Host', '-'),
            "user_agent": request.headers.get('User-Agent', '-')[:100],  # 限制长度
            "referer": request.headers.get('Referer', '-')
        }
        
        # 根据状态码选择日志级别
        log_message = " | ".join([f"{k}: {v}" for k, v in request_info.items()])
        
        if response.status_code >= 500:
            api_logger.error(log_message)
        elif response.status_code >= 400:
            api_logger.warning(log_message)
        else:
            api_logger.info(log_message)
        
        return response
