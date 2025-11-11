"""
自动记录API调用的全局中间件
"""
import time
import json
from flask import request, g
from config import current_config
from services.db_service import DatabaseService
from utils.logger import app_logger


def setup_auto_record(app):
    """
    设置自动记录中间件
    
    Args:
        app: Flask应用实例
    """
    
    @app.before_request
    def before_request():
        """请求前记录开始时间"""
        g.start_time = time.time()
        g.should_record = should_record_request()
    
    @app.after_request
    def after_request(response):
        """请求后自动记录"""
        # 检查是否需要记录
        if not g.get('should_record', False):
            return response
        
        # 检查是否启用历史记录
        if not current_config.ENABLE_QUERY_HISTORY:
            return response
        
        try:
            # 计算执行时间
            execution_time = time.time() - g.get('start_time', time.time())
            
            # 获取请求信息
            ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
            if ip_address and ',' in ip_address:
                ip_address = ip_address.split(',')[0].strip()
            
            user_agent = request.headers.get('User-Agent', '')[:200]
            
            # 提取查询数据
            query_data = extract_query_data()
            
            # 提取查询类型
            query_type = extract_query_type()
            
            # 解析响应状态
            status = 'success' if response.status_code == 200 else 'error'
            error_message = None
            result_summary = None
            
            # 尝试解析响应数据
            if response.is_json:
                try:
                    response_data = response.get_json()
                    if response_data:
                        # 检查响应码
                        if response_data.get('code') != 0:
                            status = 'error'
                            error_message = response_data.get('message')
                        else:
                            # 提取结果摘要
                            result_summary = extract_result_summary(response_data.get('data'))
                except:
                    pass
            
            # 异步记录（不阻塞响应）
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
                app_logger.error(f"Failed to record query: {str(e)}")
        
        except Exception as e:
            app_logger.error(f"Auto record middleware error: {str(e)}")
        
        return response


def should_record_request():
    """
    判断是否应该记录此请求
    
    Returns:
        bool: 是否记录
    """
    # 只记录API请求
    if not request.path.startswith('/api/'):
        return False
    
    # 排除统计接口本身
    if request.path.startswith('/api/stats/'):
        return False
    
    # 排除健康检查
    if request.path == '/api/health':
        return False
    
    # 只记录POST和GET请求
    if request.method not in ['POST', 'GET']:
        return False
    
    return True


def extract_query_data():
    """
    提取查询数据
    
    Returns:
        dict: 查询参数
    """
    try:
        if request.method == 'POST':
            data = request.get_json(silent=True) or {}
            # 限制数据大小，避免存储过大数据
            if len(str(data)) > 1000:
                # 只保留关键字段
                return {k: v for k, v in list(data.items())[:5] if not isinstance(v, (list, dict)) or len(str(v)) < 200}
            return data
        elif request.method == 'GET':
            return dict(request.args)
    except:
        return {}
    return {}


def extract_query_type():
    """
    从请求路径提取查询类型
    
    Returns:
        str: 查询类型
    """
    path = request.path
    
    # 路径到查询类型的映射
    type_mapping = {
        '/api/network/ping': 'ping',
        '/api/network/port-scan': 'port_scan',
        '/api/network/dns': 'dns_query',
        '/api/network/traceroute': 'traceroute',
        '/api/network/tcping': 'tcping',
        '/api/network/calculate': 'network_calc',
        '/api/ip/summary': 'ip_summary',
        '/api/ip/convert': 'ip_convert',
        '/api/ip/format': 'ip_format',
        '/api/ip/divide': 'subnet_division',
        '/api/ip/location': 'ip_location',
        '/api/ip/contains': 'ip_contains',
        '/api/ip/compare': 'ip_compare',
        '/api/ip/network-compare': 'network_compare',
        '/api/encoding/convert': 'encoding',
        '/api/encoding/password': 'password_gen',
        '/api/encoding/base-convert': 'base_convert',
    }
    
    # 精确匹配
    if path in type_mapping:
        return type_mapping[path]
    
    # 模糊匹配（用于流式接口等）
    for pattern, query_type in type_mapping.items():
        if pattern in path:
            return query_type
    
    # 从路径中提取
    parts = path.split('/')
    if len(parts) >= 3:
        return f"{parts[2]}_{parts[3]}" if len(parts) > 3 else parts[2]
    
    return 'unknown'


def extract_result_summary(data):
    """
    提取结果摘要
    
    Args:
        data: 响应数据
    
    Returns:
        dict: 结果摘要
    """
    try:
        if data is None:
            return None
        
        if isinstance(data, dict):
            # 只保留简单类型的前几个字段
            summary = {}
            count = 0
            for k, v in data.items():
                if count >= 5:
                    break
                if not isinstance(v, (list, dict)):
                    summary[k] = v
                    count += 1
                elif isinstance(v, list):
                    summary[f"{k}_count"] = len(v)
                    count += 1
            return summary if summary else None
        elif isinstance(data, list):
            return {'count': len(data), 'type': 'list'}
    except:
        return None
    
    return None
