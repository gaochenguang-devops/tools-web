#!/bin/bash
# Docker 容器启动脚本
# 确保数据库初始化后再启动Flask应用

set -e

echo "========================================="
echo "Starting NetTools Backend"
echo "========================================="

# 初始化数据库
echo "Initializing database..."
python3 << 'EOF'
from app import app
from models import db
from utils.logger import app_logger

with app.app_context():
    try:
        # 创建所有数据库表
        db.create_all()
        app_logger.info("✓ Database tables created successfully")
        print("✓ Database initialized")
    except Exception as e:
        app_logger.error(f"✗ Failed to create database tables: {str(e)}", exc_info=True)
        print(f"✗ Database initialization failed: {str(e)}")
        # 继续启动，即使数据库初始化失败
EOF

echo "========================================="
echo "Starting Flask application..."
echo "========================================="

# 启动Flask应用
exec python3 app.py
