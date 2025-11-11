"""
数据库初始化脚本
"""
from app import app, db
from models import QueryHistory, ApiStatistics, PopularQuery
from utils.logger import app_logger


def init_database():
    """初始化数据库"""
    with app.app_context():
        try:
            # 创建所有表
            db.create_all()
            app_logger.info("✓ 数据库表创建成功")
            
            # 验证表是否存在
            tables = db.metadata.tables.keys()
            print(f"\n创建的表:")
            for table in tables:
                print(f"  - {table}")
            
            print(f"\n✓ 数据库初始化完成!")
            print(f"数据库位置: {app.config['SQLALCHEMY_DATABASE_URI']}")
            
        except Exception as e:
            app_logger.error(f"✗ 数据库初始化失败: {str(e)}", exc_info=True)
            print(f"\n✗ 数据库初始化失败: {str(e)}")


def reset_database():
    """重置数据库（删除所有表并重新创建）"""
    with app.app_context():
        try:
            # 删除所有表
            db.drop_all()
            app_logger.info("✓ 已删除所有表")
            
            # 重新创建
            db.create_all()
            app_logger.info("✓ 数据库表重新创建成功")
            
            print("\n✓ 数据库重置完成!")
            
        except Exception as e:
            app_logger.error(f"✗ 数据库重置失败: {str(e)}", exc_info=True)
            print(f"\n✗ 数据库重置失败: {str(e)}")


def show_database_info():
    """显示数据库信息"""
    with app.app_context():
        try:
            # 统计信息
            total_queries = QueryHistory.query.count()
            total_stats = ApiStatistics.query.count()
            total_popular = PopularQuery.query.count()
            
            print("\n数据库统计信息:")
            print(f"  查询历史记录: {total_queries} 条")
            print(f"  统计数据: {total_stats} 条")
            print(f"  热门查询: {total_popular} 条")
            
            # 最近的查询
            if total_queries > 0:
                recent = QueryHistory.query.order_by(QueryHistory.created_at.desc()).limit(5).all()
                print(f"\n最近的查询:")
                for q in recent:
                    print(f"  - {q.query_type}: {q.status} ({q.created_at.strftime('%Y-%m-%d %H:%M:%S')})")
            
        except Exception as e:
            app_logger.error(f"✗ 获取数据库信息失败: {str(e)}", exc_info=True)
            print(f"\n✗ 获取数据库信息失败: {str(e)}")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'init':
            print("正在初始化数据库...")
            init_database()
        elif command == 'reset':
            confirm = input("⚠️  确定要重置数据库吗？所有数据将被删除！(yes/no): ")
            if confirm.lower() == 'yes':
                print("正在重置数据库...")
                reset_database()
            else:
                print("操作已取消")
        elif command == 'info':
            show_database_info()
        else:
            print(f"未知命令: {command}")
            print("\n可用命令:")
            print("  python init_db.py init   - 初始化数据库")
            print("  python init_db.py reset  - 重置数据库")
            print("  python init_db.py info   - 查看数据库信息")
    else:
        # 默认执行初始化
        init_database()
