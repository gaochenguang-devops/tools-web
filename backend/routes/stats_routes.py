"""
统计和历史记录相关路由
"""
from flask import Blueprint, request
from config import current_config
from services.db_service import DatabaseService
from utils.logger import app_logger, api_logger
from utils.response import ok, bad_request

stats_bp = Blueprint('stats', __name__, url_prefix='/api/stats')


@stats_bp.route('/admin/verify', methods=['POST'])
def admin_verify():
    """管理员密码验证"""
    try:
        data = request.json or {}
        password = data.get('password', '')
        
        if not password:
            return bad_request('密码不能为空')
        
        # 直接比较密码（配置文件中是明文）
        if password == current_config.ADMIN_PASSWORD:
            api_logger.info(f"Admin login successful - IP: {request.remote_addr}")
            return ok(data={'authenticated': True}, message='验证成功')
        else:
            api_logger.warning(f"Admin login failed - IP: {request.remote_addr}")
            return bad_request('密码错误')
        
    except Exception as e:
        app_logger.error("Admin verification failed", exc_info=True)
        return bad_request('验证失败')


@stats_bp.route('/admin/diagnose', methods=['GET'])
def admin_diagnose():
    """系统诊断接口"""
    try:
        from models import db, QueryHistory, ApiStatistics, PopularQuery
        
        diagnosis = {
            'database': {},
            'config': {},
            'tables': {},
            'errors': []
        }
        
        # 配置检查
        diagnosis['config']['history_enabled'] = current_config.ENABLE_QUERY_HISTORY
        diagnosis['config']['database_uri'] = current_config.SQLALCHEMY_DATABASE_URI
        diagnosis['config']['cors_origins'] = current_config.CORS_ORIGINS
        
        # 数据库连接检查
        try:
            db.session.execute('SELECT 1')
            diagnosis['database']['connection'] = 'OK'
        except Exception as e:
            diagnosis['database']['connection'] = 'FAILED'
            diagnosis['errors'].append(f'数据库连接失败: {str(e)}')
        
        # 表检查
        try:
            diagnosis['tables']['query_history'] = db.engine.has_table('query_history')
            diagnosis['tables']['api_statistics'] = db.engine.has_table('api_statistics')
            diagnosis['tables']['popular_query'] = db.engine.has_table('popular_query')
            
            # 记录数统计
            if diagnosis['tables']['query_history']:
                diagnosis['tables']['query_history_count'] = QueryHistory.query.count()
            if diagnosis['tables']['api_statistics']:
                diagnosis['tables']['api_statistics_count'] = ApiStatistics.query.count()
            if diagnosis['tables']['popular_query']:
                diagnosis['tables']['popular_query_count'] = PopularQuery.query.count()
                
        except Exception as e:
            diagnosis['errors'].append(f'表检查失败: {str(e)}')
        
        api_logger.info("Diagnosis completed")
        return ok(data=diagnosis, message='诊断完成')
        
    except Exception as e:
        app_logger.error("Diagnosis failed", exc_info=True)
        return bad_request(f'诊断失败: {str(e)}')


@stats_bp.route('/history', methods=['GET'])
def get_history():
    """获取查询历史"""
    try:
        # 检查是否启用历史记录功能
        if not current_config.ENABLE_QUERY_HISTORY:
            return ok(data={'total': 0, 'records': [], 'limit': 0, 'offset': 0}, message='历史记录功能未启用')
        
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        query_type = request.args.get('type')
        ip_address = request.args.get('ip')
        
        # 限制查询数量
        if limit > 1000:
            limit = 1000
        
        result = DatabaseService.get_query_history(
            limit=limit,
            offset=offset,
            query_type=query_type,
            ip_address=ip_address
        )
        
        api_logger.info(f"Query history retrieved - Total: {result['total']}, Limit: {limit}, Offset: {offset}")
        return ok(data=result, message="查询历史获取成功")
        
    except Exception as e:
        app_logger.error("Failed to get query history", exc_info=True)
        # 返回空数据结构
        return ok(data={'total': 0, 'records': [], 'limit': limit, 'offset': offset}, message="查询历史获取失败")


@stats_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """获取统计数据"""
    try:
        # 检查是否启用历史记录功能
        if not current_config.ENABLE_QUERY_HISTORY:
            return ok(data={'summary': {}, 'daily_stats': {}}, message="历史记录功能未启用")
        
        days = int(request.args.get('days', 7))
        query_type = request.args.get('type')
        
        # 限制统计天数
        if days > 90:
            days = 90
        elif days < 1:
            days = 1
        
        result = DatabaseService.get_statistics(
            days=days,
            query_type=query_type
        )
        
        api_logger.info(f"Statistics retrieved - Days: {days}, Type: {query_type}")
        return ok(data=result, message="统计数据获取成功")
        
    except Exception as e:
        app_logger.error("Failed to get statistics", exc_info=True)
        # 返回空数据结构而不是错误
        return ok(data={'summary': {}, 'daily_stats': {}}, message="统计数据获取失败")


@stats_bp.route('/popular', methods=['GET'])
def get_popular():
    """获取热门查询"""
    try:
        # 检查是否启用历史记录功能
        if not current_config.ENABLE_QUERY_HISTORY:
            return ok(data=[], message="历史记录功能未启用")
        
        limit = int(request.args.get('limit', 10))
        query_type = request.args.get('type')
        
        # 限制返回数量
        if limit > 100:
            limit = 100
        
        result = DatabaseService.get_popular_queries(
            limit=limit,
            query_type=query_type
        )
        
        api_logger.info(f"Popular queries retrieved - Count: {len(result)}, Type: {query_type}")
        return ok(data=result, message="热门查询获取成功")
        
    except Exception as e:
        app_logger.error("Failed to get popular queries", exc_info=True)
        # 返回空数据而不是错误，避免前端崩溃
        return ok(data=[], message="热门查询获取失败")


@stats_bp.route('/summary', methods=['GET'])
def get_summary():
    """获取总体概况"""
    try:
        # 检查是否启用历史记录功能
        if not current_config.ENABLE_QUERY_HISTORY:
            return ok(data={
                'total_queries': 0,
                'today_queries': 0,
                'recent_queries': 0,
                'success_rate': 0,
                'unique_users': 0,
                'popular_types': []
            }, message="历史记录功能未启用")
        
        from models import db, QueryHistory, ApiStatistics, PopularQuery
        from sqlalchemy import func
        from datetime import date, timedelta
        
        # 基础统计
        total_queries = db.session.query(func.count(QueryHistory.id)).scalar() or 0
        today = date.today()
        today_queries = db.session.query(func.count(QueryHistory.id)).filter(
            func.date(QueryHistory.created_at) == today
        ).scalar() or 0
        
        # 最近7天统计
        seven_days_ago = today - timedelta(days=7)
        recent_queries = db.session.query(func.count(QueryHistory.id)).filter(
            func.date(QueryHistory.created_at) >= seven_days_ago
        ).scalar() or 0
        
        # 成功率
        total_success = db.session.query(func.count(QueryHistory.id)).filter(
            QueryHistory.status == 'success'
        ).scalar() or 0
        success_rate = round(total_success / total_queries * 100, 2) if total_queries > 0 else 0
        
        # 热门查询类型
        popular_types = db.session.query(
            QueryHistory.query_type,
            func.count(QueryHistory.id).label('count')
        ).group_by(QueryHistory.query_type).order_by(func.count(QueryHistory.id).desc()).limit(5).all()
        
        # 唯一IP数
        unique_ips = db.session.query(func.count(func.distinct(QueryHistory.ip_address))).scalar() or 0
        
        result = {
            'total_queries': total_queries,
            'today_queries': today_queries,
            'recent_queries': recent_queries,
            'success_rate': success_rate,
            'unique_users': unique_ips,
            'popular_types': [{'type': t[0], 'count': t[1]} for t in popular_types]
        }
        
        api_logger.info("Summary statistics retrieved")
        return ok(data=result, message="概况数据获取成功")
        
    except Exception as e:
        app_logger.error("Failed to get summary", exc_info=True)
        # 返回空数据结构
        return ok(data={
            'total_queries': 0,
            'today_queries': 0,
            'recent_queries': 0,
            'success_rate': 0,
            'unique_users': 0,
            'popular_types': []
        }, message="概况数据获取失败")


@stats_bp.route('/clean', methods=['POST'])
def clean_records():
    """清理旧记录（管理员功能）"""
    try:
        data = request.json or {}
        days = data.get('days', 30)
        
        # 限制清理范围
        if days < 7:
            return bad_request('保留天数不能少于7天')
        if days > 365:
            days = 365
        
        deleted = DatabaseService.clean_old_records(days=days)
        
        api_logger.info(f"Cleaned {deleted} old records - Keep days: {days}")
        return ok(data={'deleted_count': deleted}, message=f"已清理{deleted}条旧记录")
        
    except Exception as e:
        app_logger.error("Failed to clean records", exc_info=True)
        return bad_request(str(e))
