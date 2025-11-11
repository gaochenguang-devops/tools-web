"""
数据库模型定义
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class QueryHistory(db.Model):
    """查询历史记录"""
    __tablename__ = 'query_history'
    
    id = db.Column(db.Integer, primary_key=True)
    query_type = db.Column(db.String(50), nullable=False, index=True)  # 查询类型：ping/port_scan/dns等
    query_data = db.Column(db.JSON)  # 查询参数
    result_summary = db.Column(db.JSON)  # 结果摘要
    ip_address = db.Column(db.String(45), index=True)  # 客户端IP
    user_agent = db.Column(db.String(200))  # 用户代理
    status = db.Column(db.String(20))  # success/error
    error_message = db.Column(db.Text)  # 错误信息（如果有）
    execution_time = db.Column(db.Float)  # 执行时间（秒）
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<QueryHistory {self.id} {self.query_type}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'query_type': self.query_type,
            'query_data': self.query_data,
            'result_summary': self.result_summary,
            'ip_address': self.ip_address,
            'status': self.status,
            'error_message': self.error_message,
            'execution_time': self.execution_time,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class ApiStatistics(db.Model):
    """API统计数据（按天汇总）"""
    __tablename__ = 'api_statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, index=True)  # 统计日期
    query_type = db.Column(db.String(50), nullable=False, index=True)  # 查询类型
    total_count = db.Column(db.Integer, default=0)  # 总请求数
    success_count = db.Column(db.Integer, default=0)  # 成功数
    error_count = db.Column(db.Integer, default=0)  # 失败数
    avg_execution_time = db.Column(db.Float)  # 平均执行时间
    unique_ips = db.Column(db.Integer, default=0)  # 唯一IP数
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 唯一约束：每天每种类型只有一条记录
    __table_args__ = (
        db.UniqueConstraint('date', 'query_type', name='uq_date_query_type'),
    )
    
    def __repr__(self):
        return f'<ApiStatistics {self.date} {self.query_type}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'query_type': self.query_type,
            'total_count': self.total_count,
            'success_count': self.success_count,
            'error_count': self.error_count,
            'success_rate': round(self.success_count / self.total_count * 100, 2) if self.total_count > 0 else 0,
            'avg_execution_time': round(self.avg_execution_time, 3) if self.avg_execution_time else 0,
            'unique_ips': self.unique_ips
        }


class PopularQuery(db.Model):
    """热门查询记录"""
    __tablename__ = 'popular_queries'
    
    id = db.Column(db.Integer, primary_key=True)
    query_type = db.Column(db.String(50), nullable=False, index=True)
    query_value = db.Column(db.String(500), nullable=False)  # 查询值（如IP地址、域名等）
    query_count = db.Column(db.Integer, default=1)  # 查询次数
    last_queried_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 唯一约束
    __table_args__ = (
        db.UniqueConstraint('query_type', 'query_value', name='uq_query_type_value'),
    )
    
    def __repr__(self):
        return f'<PopularQuery {self.query_type} {self.query_value}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'query_type': self.query_type,
            'query_value': self.query_value,
            'query_count': self.query_count,
            'last_queried_at': self.last_queried_at.isoformat() if self.last_queried_at else None
        }
