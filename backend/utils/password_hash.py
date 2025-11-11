"""
密码哈希工具
用于生成管理员密码的SHA256哈希值
"""
import hashlib
import sys


def hash_password(password):
    """
    生成密码的SHA256哈希
    
    Args:
        password: 明文密码
    
    Returns:
        str: SHA256哈希值
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def main():
    """命令行工具"""
    if len(sys.argv) > 1:
        password = sys.argv[1]
    else:
        password = input("请输入要生成哈希的密码: ")
    
    hash_value = hash_password(password)
    
    print("\n" + "=" * 60)
    print("密码哈希生成器")
    print("=" * 60)
    print(f"\n明文密码: {password}")
    print(f"SHA256哈希: {hash_value}")
    print("\n配置方法:")
    print("-" * 60)
    print("1. 在 .env 文件中添加:")
    print(f"   ADMIN_PASSWORD_HASH={hash_value}")
    print("\n2. 或在 config.py 中直接设置:")
    print(f"   ADMIN_PASSWORD_HASH = '{hash_value}'")
    print("=" * 60 + "\n")


if __name__ == '__main__':
    main()
