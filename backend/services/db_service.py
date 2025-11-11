"""
数据库服务
提供查询历史记录和统计分析功能
"""
from datetime import datetime, date, timedelta
from sqlalchemy import func
from models import db, QueryHistory, ApiStatistics, PopularQuery
from utils.logger import app_logger


class DatabaseService:
    """数据库服务类"""
    
    @staticmethod
    def record_query(query_type, query_data, result_summary=None, ip_address=None, 
                    user_agent=None, status='success', error_message=None, 
                    execution_time=None):
        """
        记录查询历史
        
        Args:
            query_type: 查询类型
            query_data: 查询参数
            result_summary: 结果摘要
            ip_address: 客户端IP
            user_agent: 用户代理
            status: 状态
            error_message: 错误信息
            execution_time: 执行时间
        """
        try:
            history = QueryHistory(
                query_type=query_type,
                query_data=query_data,
                result_summary=result_summary,
                ip_address=ip_address,
                user_agent=user_agent,
                status=status,
                error_message=error_message,
                execution_time=execution_time
            )
            db.session.add(history)
            db.session.commit()
            
            # 异步更新统计和热门查询
            DatabaseService._update_statistics(query_type, status, execution_time, ip_address)
            DatabaseService._update_popular_query(query_type, query_data)
            
            return history.id
        except Exception as e:
            db.session.rollback()
            app_logger.error(f"Failed to record query history: {str(e)}", exc_info=True)
            return None
    
    @staticmethod
    def _update_statistics(query_type, status, execution_time, ip_address):
        """更新统计数据"""
        try:
            today = date.today()
            
            # 查找或创建今日统计记录
            stat = ApiStatistics.query.filter_by(
                date=today,
                query_type=query_type
            ).first()
            
            if not stat:
                stat = ApiStatistics(
                    date=today,
                    query_type=query_type,
                    total_count=0,
                    success_count=0,
                    error_count=0,
                    avg_execution_time=0,
                    unique_ips=0
                )
                db.session.add(stat)
            
            # 更新计数
            stat.total_count += 1
            if status == 'success':
                stat.success_count += 1
            else:
                stat.error_count += 1
            
            # 更新平均执行时间
            if execution_time:
                if stat.avg_execution_time:
                    stat.avg_execution_time = (stat.avg_execution_time * (stat.total_count - 1) + execution_time) / stat.total_count
                else:
                    stat.avg_execution_time = execution_time
            
            # 更新唯一IP数（简化统计）
            if ip_address:
                unique_count = db.session.query(func.count(func.distinct(QueryHistory.ip_address))).filter(
                    QueryHistory.query_type == query_type,
                    func.date(QueryHistory.created_at) == today
                ).scalar()
                stat.unique_ips = unique_count or 0
            
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            app_logger.error(f"Failed to update statistics: {str(e)}", exc_info=True)
    
    @staticmethod
    def _update_popular_query(query_type, query_data):
        """更新热门查询"""
        try:
            # 提取查询值（根据不同类型）
            query_value = None
            if isinstance(query_data, dict):
                query_value = query_data.get('host') or query_data.get('ip') or query_data.get('domain') or query_data.get('network')
            
            if not query_value or len(str(query_value)) > 500:
                return
            
            # 查找或创建热门查询记录
            popular = PopularQuery.query.filter_by(
                query_type=query_type,
                query_value=str(query_value)
            ).first()
            
            if popular:
                popular.query_count += 1
                popular.last_queried_at = datetime.utcnow()
            else:
                popular = PopularQuery(
                    query_type=query_type,
                    query_value=str(query_value),
                    query_count=1
                )
                db.session.add(popular)
            
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            app_logger.error(f"Failed to update popular query: {str(e)}", exc_info=True)
    
    @staticmethod
    def get_query_history(limit=100, offset=0, query_type=None, ip_address=None):
        """
        获取查询历史
        
        Args:
            limit: 返回数量
            offset: 偏移量
            query_type: 查询类型过滤
            ip_address: IP地址过滤
        
        Returns:
            历史记录列表和总数
        """
        try:
            query = QueryHistory.query
            
            if query_type:
                query = query.filter_by(query_type=query_type)
            
            if ip_address:
                query = query.filter_by(ip_address=ip_address)
            
            total = query.count()
            records = query.order_by(QueryHistory.created_at.desc()).limit(limit).offset(offset).all()
            
            return {
                'total': total,
                'records': [record.to_dict() for record in records],
                'limit': limit,
                'offset': offset
            }
        except Exception as e:
            app_logger.error(f"Failed to get query history: {str(e)}", exc_info=True)
            return {'total': 0, 'records': [], 'limit': limit, 'offset': offset}
    
    @staticmethod
    def get_statistics(days=7, query_type=None):
        """
        获取统计数据
        
        Args:
            days: 统计天数
            query_type: 查询类型过滤
        
        Returns:
            统计数据
        """
        try:
            end_date = date.today()
            start_date = end_date - timedelta(days=days - 1)
            
            query = ApiStatistics.query.filter(
                ApiStatistics.date >= start_date,
                ApiStatistics.date <= end_date
            )
            
            if query_type:
                query = query.filter_by(query_type=query_type)
            
            stats = query.order_by(ApiStatistics.date.desc()).all()
            
            # 按日期分组
            daily_stats = {}
            for stat in stats:
                date_str = stat.date.isoformat()
                if date_str not in daily_stats:
                    daily_stats[date_str] = []
                daily_stats[date_str].append(stat.to_dict())
            
            # 计算汇总
            total_requests = sum(s.total_count for s in stats)
            total_success = sum(s.success_count for s in stats)
            total_errors = sum(s.error_count for s in stats)
            
            return {
                'period': {
                    'start_date': start_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'days': days
                },
                'summary': {
                    'total_requests': total_requests,
                    'total_success': total_success,
                    'total_errors': total_errors,
                    'success_rate': round(total_success / total_requests * 100, 2) if total_requests > 0 else 0
                },
                'daily_stats': daily_stats
            }
        except Exception as e:
            app_logger.error(f"Failed to get statistics: {str(e)}", exc_info=True)
            return {'summary': {}, 'daily_stats': {}}
    
    @staticmethod
    def get_popular_queries(limit=10, query_type=None):
        """
        获取热门查询
        
        Args:
            limit: 返回数量
            query_type: 查询类型过滤
        
        Returns:
            热门查询列表
        """
        try:
            query = PopularQuery.query
            
            if query_type:
                query = query.filter_by(query_type=query_type)
            
            popular = query.order_by(PopularQuery.query_count.desc()).limit(limit).all()
            
            return [p.to_dict() for p in popular]
        except Exception as e:
            app_logger.error(f"Failed to get popular queries: {str(e)}", exc_info=True)
            return []
    
    @staticmethod
    def clean_old_records(days=30):
        """
        清理旧记录
        
        Args:
            days: 保留天数
        """
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # 删除旧的查询历史
            deleted = QueryHistory.query.filter(
                QueryHistory.created_at < cutoff_date
            ).delete()
            
            db.session.commit()
            app_logger.info(f"Cleaned {deleted} old query history records")
            return deleted
        except Exception as e:
            db.session.rollback()
            app_logger.error(f"Failed to clean old records: {str(e)}", exc_info=True)
            return 0
