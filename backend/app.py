from flask import Flask, request
from flask_cors import CORS
from config import current_config
from models import db
from middleware import setup_middleware
from middleware.auto_record import setup_auto_record
from routes.ip_routes import ip_bp
from routes.network_routes import network_bp
from routes.encoding_routes import encoding_bp
from routes.stats_routes import stats_bp
from utils.logger import app_logger
from utils.response import ok, error_response, ErrorCode

app = Flask(__name__)

# 从配置对象加载配置
app.config.from_object(current_config)

# 初始化数据库
db.init_app(app)

# 配置CORS
CORS(app, 
     origins=current_config.CORS_ORIGINS.split(',') if current_config.CORS_ORIGINS != '*' else '*',
     supports_credentials=True,
     allow_headers=['Content-Type', 'Authorization', 'X-Requested-With'],
     methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])

# 设置中间件
setup_middleware(app)

# 设置自动记录中间件
setup_auto_record(app)

# 注册蓝图
app.register_blueprint(ip_bp)
app.register_blueprint(network_bp)
app.register_blueprint(encoding_bp)
app.register_blueprint(stats_bp)

# 创建数据库表
with app.app_context():
    try:
        db.create_all()
        app_logger.info("Database tables created successfully")
    except Exception as e:
        app_logger.error(f"Failed to create database tables: {str(e)}", exc_info=True)

# 健康检查接口
@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口，用于Docker Compose健康检查"""
    return ok(data={
        'status': 'healthy',
        'service': current_config.APP_NAME,
        'version': current_config.APP_VERSION,
        'environment': current_config.FLASK_ENV
    }, message='服务运行正常')


# 错误处理器
@app.errorhandler(404)
def not_found_error(error):
    """处理404错误 - API路径不存在"""
    app_logger.warning(f"404 Not Found: {request.method} {request.path}")
    return error_response(
        code=ErrorCode.RESOURCE_NOT_FOUND,
        message=f'请求的API路径不存在: {request.path}',
        data={'path': request.path, 'method': request.method},
        http_status=404
    )


@app.errorhandler(405)
def method_not_allowed_error(error):
    """处理405错误 - HTTP方法不允许"""
    app_logger.warning(f"405 Method Not Allowed: {request.method} {request.path}")
    return error_response(
        code=ErrorCode.METHOD_NOT_ALLOWED,
        message=f'该路径不支持 {request.method} 方法',
        data={'path': request.path, 'method': request.method},
        http_status=405
    )


@app.errorhandler(500)
def internal_server_error(error):
    """处理500错误 - 服务器内部错误"""
    app_logger.error(f"500 Internal Server Error: {str(error)}", exc_info=True)
    return error_response(
        code=ErrorCode.SERVER_ERROR,
        message='服务器内部错误，请稍后重试',
        http_status=500
    )


if __name__ == '__main__':
    # 使用配置对象
    app_logger.info(f"Application starting in {current_config.FLASK_ENV} mode...")
    app_logger.info(f"Debug mode: {current_config.FLASK_DEBUG}")
    app_logger.info(f"Listening on {current_config.FLASK_HOST}:{current_config.FLASK_PORT}")
    app_logger.info(f"Version: {current_config.APP_VERSION}")
    
    # 启动应用
    app.run(
        host=current_config.FLASK_HOST,
        port=current_config.FLASK_PORT,
        debug=current_config.FLASK_DEBUG,
        threaded=True
    )