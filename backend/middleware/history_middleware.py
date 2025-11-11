"""
查询历史记录中间件
自动记录API查询历史
"""
import time
from flask import request, g
from functools import wraps
from config import current_config
from services.db_service import DatabaseService
from utils.logger import app_logger


def record_query_history(query_type):
    """
    记录查询历史的装饰器
    
    Args:
        query_type: 查询类型（如 'ping', 'port_scan', 'dns_query'等）
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 检查是否启用历史记录
            if not current_config.ENABLE_QUERY_HISTORY:
                return func(*args, **kwargs)
            
            # 记录开始时间
            start_time = time.time()
            
            # 获取请求信息
            ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
            if ip_address and ',' in ip_address:
                ip_address = ip_address.split(',')[0].strip()
            
            user_agent = request.headers.get('User-Agent', '')[:200]
            query_data = None
            
            # 提取查询参数
            if request.method == 'POST':
                query_data = request.get_json(silent=True) or {}
            elif request.method == 'GET':
                query_data = dict(request.args)
            
            # 执行原函数
            try:
                response = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                # 解析响应
                status = 'success'
                result_summary = None
                error_message = None
                
                if hasattr(response, 'get_json'):
                    try:
                        response_data = response.get_json()
                        if response_data:
                            # 检查响应码
                            if response_data.get('code') != 0:
                                status = 'error'
                                error_message = response_data.get('message')
                            else:
                                # 提取结果摘要（简化）
                                data = response_data.get('data')
                                if isinstance(data, dict):
                                    result_summary = {
                                        k: v for k, v in list(data.items())[:3]
                                        if not isinstance(v, (list, dict)) or len(str(v)) < 100
                                    }
                                elif isinstance(data, list):
                                    result_summary = {'count': len(data)}
                    except:
                        pass
                
                # 异步记录历史（不影响响应）
                try:
                    DatabaseService.record_query(
                        query_type=query_type,
                        query_data=query_data,
                        result_summary=result_summary,
                        ip_address=ip_address,
                        user_agent=user_agent,
                        status=status,
                        error_message=error_message,
                        execution_time=execution_time
                    )
                except Exception as e:
                    app_logger.error(f"Failed to record query history: {str(e)}")
                
                return response
                
            except Exception as e:
                execution_time = time.time() - start_time
                
                # 记录错误
                try:
                    DatabaseService.record_query(
                        query_type=query_type,
                        query_data=query_data,
                        ip_address=ip_address,
                        user_agent=user_agent,
                        status='error',
                        error_message=str(e),
                        execution_time=execution_time
                    )
                except:
                    pass
                
                raise
        
        return wrapper
    return decorator


def get_query_type_from_endpoint(endpoint):
    """从endpoint获取查询类型"""
    type_mapping = {
        'ping': 'ping',
        'port': 'port_scan',
        'dns': 'dns_query',
        'traceroute': 'traceroute',
        'tcping': 'tcping',
        'calculate': 'network_calc',
        'summary': 'ip_summary',
        'convert': 'ip_convert',
        'format': 'ip_format',
        'divide': 'subnet_division',
        'location': 'ip_location',
        'contains': 'ip_contains',
        'compare': 'ip_compare',
        'encoding': 'encoding',
        'password': 'password_gen',
    }
    
    for key, value in type_mapping.items():
        if key in endpoint.lower():
            return value
    
    return 'unknown'
