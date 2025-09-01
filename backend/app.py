from flask import Flask
from flask_cors import CORS
from middleware import setup_middleware
from routes.ip_routes import ip_bp
from routes.network_routes import network_bp
from routes.encoding_routes import encoding_bp
from utils.logger import app_logger

app = Flask(__name__)
CORS(app)

# 设置中间件
setup_middleware(app)

# 注册蓝图
app.register_blueprint(ip_bp)
app.register_blueprint(network_bp)
app.register_blueprint(encoding_bp)

# 健康检查接口
@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口，用于Docker Compose健康检查"""
    return {
        'status': 'healthy',
        'message': 'Service is running normally',
        'timestamp': __import__('datetime').datetime.now().isoformat()
    }, 200


if __name__ == '__main__':
    import os
    
    # 从环境变量获取配置
    flask_env = os.getenv('FLASK_ENV', 'development')
    flask_debug = os.getenv('FLASK_DEBUG', '1').lower() in ['1', 'true', 'yes']
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', '5000'))
    
    app_logger.info(f"Application starting in {flask_env} mode...")
    app_logger.info(f"Debug mode: {flask_debug}")
    app_logger.info(f"Listening on {host}:{port}")
    
    if flask_env == 'production':
        # 生产环境配置
        app.run(
            host=host,
            port=port,
            debug=False,
            threaded=True
        )
    else:
        # 开发环境配置
        app.run(
            host=host,
            port=port,
            debug=flask_debug,
            threaded=True
        )