"""
应用配置管理
集中管理所有环境变量和配置项
"""
import os


class Config:
    """基础配置类"""
    
    # ==================== Flask 应用配置 ====================
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', '1').lower() in ['1', 'true', 'yes']
    FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
    
    # 应用信息
    APP_VERSION = '3.4.0'
    APP_NAME = 'NetTools API'
    
    # ==================== CORS 配置 ====================
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
    
    # ==================== 数据库配置 ====================
    # 使用绝对路径，确保数据库文件在data目录中（可挂载为卷）
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:////app/data/nettools.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # 生产环境不打印SQL
    
    # 是否启用历史记录功能
    ENABLE_QUERY_HISTORY = os.getenv('ENABLE_QUERY_HISTORY', 'true').lower() in ['1', 'true', 'yes']
    
    # ==================== 管理员密码配置 ====================
    # 管理员密码（明文）
    # ⚠️ 生产环境请务必修改此密码！
    ADMIN_PASSWORD = 'Szsm@123'
    
    # ==================== 功能限制配置 ====================
    # 端口扫描限制
    MAX_PORT_SCAN = int(os.getenv('MAX_PORT_SCAN', '200'))
    
    # 子网划分限制
    MAX_SUBNETS_TOTAL = int(os.getenv('MAX_SUBNETS_TOTAL', '1000000'))
    
    # IP批量比较限制
    MAX_NETWORKS_BATCH = int(os.getenv('MAX_NETWORKS_BATCH', '50'))
    MAX_IPS_BATCH = int(os.getenv('MAX_IPS_BATCH', '100'))
    
    # 密码生成限制
    MAX_PASSWORD_COUNT = int(os.getenv('MAX_PASSWORD_COUNT', '100'))


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    FLASK_DEBUG = True


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    FLASK_DEBUG = False
    
    # 生产环境密码（从环境变量读取）
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'CHANGE_ME_IN_PRODUCTION')
    
    # 生产环境应该设置更严格的限制
    MAX_PORT_SCAN = int(os.getenv('MAX_PORT_SCAN', '100'))
    MAX_SUBNETS_TOTAL = int(os.getenv('MAX_SUBNETS_TOTAL', '500000'))


class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DEBUG = True
    
    # 测试环境使用更小的限制
    MAX_PORT_SCAN = 50
    MAX_SUBNETS_TOTAL = 10000


# 配置字典
config_dict = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """
    获取配置对象
    
    Args:
        env: 环境名称 (development/production/testing)
        
    Returns:
        配置类对象
    """
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    
    return config_dict.get(env, DevelopmentConfig)


# 导出当前环境的配置
current_config = get_config()
