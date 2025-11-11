import os
import logging
from logging.handlers import TimedRotatingFileHandler

# 创建日志目录
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# 统一的日志文件路径
LOG_FILE = os.path.join(LOG_DIR, 'app.log')

def setup_unified_logger():
    """配置统一的日志系统 - 所有日志记录在一个文件中"""
    
    # 获取根日志记录器
    logger = logging.getLogger('nettools')
    logger.setLevel(logging.DEBUG)
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    # 统一的日志格式
    log_format = logging.Formatter(
        '[%(asctime)s] %(levelname)-8s [%(name)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(log_format)
    logger.addHandler(console_handler)
    
    # 文件处理器 - 按天切割，保留30天
    file_handler = TimedRotatingFileHandler(
        filename=LOG_FILE,
        when='midnight',
        interval=1,
        backupCount=30,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_format)
    logger.addHandler(file_handler)
    
    return logger

def get_logger(name):
    """获取指定名称的日志记录器"""
    # 确保主logger已初始化
    setup_unified_logger()
    # 返回子logger
    return logging.getLogger(f'nettools.{name}')

# 创建各模块的日志记录器
app_logger = get_logger('app')
api_logger = get_logger('api')
ip_logger = get_logger('ip')
network_logger = get_logger('network')
encoding_logger = get_logger('encoding')