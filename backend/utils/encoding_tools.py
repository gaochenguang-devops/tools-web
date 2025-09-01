import base64
import urllib.parse
import html
import hashlib
import secrets
import string
import json
import re
from typing import Dict, Any, List

def base64_encode(text: str) -> str:
    """Base64编码"""
    try:
        encoded_bytes = base64.b64encode(text.encode('utf-8'))
        return encoded_bytes.decode('ascii')
    except Exception as e:
        raise ValueError(f"Base64编码失败: {str(e)}")

def base64_decode(encoded_text: str) -> str:
    """Base64解码"""
    try:
        decoded_bytes = base64.b64decode(encoded_text.encode('ascii'))
        return decoded_bytes.decode('utf-8')
    except Exception as e:
        raise ValueError(f"Base64解码失败: {str(e)}")

def url_encode(text: str) -> str:
    """URL编码"""
    try:
        return urllib.parse.quote(text, safe='')
    except Exception as e:
        raise ValueError(f"URL编码失败: {str(e)}")

def url_decode(encoded_text: str) -> str:
    """URL解码"""
    try:
        return urllib.parse.unquote(encoded_text)
    except Exception as e:
        raise ValueError(f"URL解码失败: {str(e)}")

def html_encode(text: str) -> str:
    """HTML实体编码"""
    try:
        return html.escape(text)
    except Exception as e:
        raise ValueError(f"HTML编码失败: {str(e)}")

def html_decode(encoded_text: str) -> str:
    """HTML实体解码"""
    try:
        return html.unescape(encoded_text)
    except Exception as e:
        raise ValueError(f"HTML解码失败: {str(e)}")

def hex_encode(text: str) -> str:
    """十六进制编码"""
    try:
        return text.encode('utf-8').hex()
    except Exception as e:
        raise ValueError(f"十六进制编码失败: {str(e)}")

def hex_decode(hex_text: str) -> str:
    """十六进制解码"""
    try:
        # 移除可能的空格和0x前缀
        hex_text = hex_text.replace(' ', '').replace('0x', '')
        return bytes.fromhex(hex_text).decode('utf-8')
    except Exception as e:
        raise ValueError(f"十六进制解码失败: {str(e)}")

def ascii_to_char(ascii_codes: str) -> str:
    """ASCII码转字符"""
    try:
        codes = [int(code.strip()) for code in ascii_codes.split(',') if code.strip()]
        return ''.join(chr(code) for code in codes)
    except Exception as e:
        raise ValueError(f"ASCII码转换失败: {str(e)}")

def char_to_ascii(text: str) -> str:
    """字符转ASCII码"""
    try:
        return ','.join(str(ord(char)) for char in text)
    except Exception as e:
        raise ValueError(f"字符转ASCII码失败: {str(e)}")

def unicode_encode(text: str) -> str:
    """Unicode编码"""
    try:
        return text.encode('unicode_escape').decode('ascii')
    except Exception as e:
        raise ValueError(f"Unicode编码失败: {str(e)}")

def unicode_decode(encoded_text: str) -> str:
    """Unicode解码"""
    try:
        return encoded_text.encode('ascii').decode('unicode_escape')
    except Exception as e:
        raise ValueError(f"Unicode解码失败: {str(e)}")

def calculate_hash(text: str, hash_type: str) -> str:
    """计算哈希值"""
    try:
        text_bytes = text.encode('utf-8')
        
        hash_functions = {
            'md5': hashlib.md5,
            'sha1': hashlib.sha1,
            'sha224': hashlib.sha224,
            'sha256': hashlib.sha256,
            'sha384': hashlib.sha384,
            'sha512': hashlib.sha512
        }
        
        if hash_type not in hash_functions:
            raise ValueError(f"不支持的哈希类型: {hash_type}")
            
        hash_func = hash_functions[hash_type]()
        hash_func.update(text_bytes)
        return hash_func.hexdigest()
    except Exception as e:
        raise ValueError(f"哈希计算失败: {str(e)}")

def generate_password(length: int = 12, include_uppercase: bool = True, 
                     include_lowercase: bool = True, include_numbers: bool = True, 
                     include_symbols: bool = True) -> str:
    """生成安全密码"""
    try:
        if length < 4 or length > 128:
            raise ValueError("密码长度必须在4-128之间")
            
        characters = ""
        if include_lowercase:
            characters += string.ascii_lowercase
        if include_uppercase:
            characters += string.ascii_uppercase
        if include_numbers:
            characters += string.digits
        if include_symbols:
            characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"
            
        if not characters:
            raise ValueError("至少选择一种字符类型")
            
        password = ''.join(secrets.choice(characters) for _ in range(length))
        return password
    except Exception as e:
        raise ValueError(f"密码生成失败: {str(e)}")

def format_json(json_text: str, indent: int = 2) -> str:
    """JSON格式化"""
    try:
        parsed = json.loads(json_text)
        return json.dumps(parsed, indent=indent, ensure_ascii=False)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON格式错误: {str(e)}")
    except Exception as e:
        raise ValueError(f"JSON格式化失败: {str(e)}")

def compress_json(json_text: str) -> str:
    """JSON压缩"""
    try:
        parsed = json.loads(json_text)
        return json.dumps(parsed, separators=(',', ':'), ensure_ascii=False)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON格式错误: {str(e)}")
    except Exception as e:
        raise ValueError(f"JSON压缩失败: {str(e)}")

def timestamp_to_datetime(timestamp: str, timestamp_type: str = 'seconds') -> str:
    """时间戳转日期时间"""
    try:
        import datetime
        
        timestamp_num = float(timestamp)
        
        if timestamp_type == 'milliseconds':
            timestamp_num = timestamp_num / 1000
        elif timestamp_type == 'microseconds':
            timestamp_num = timestamp_num / 1000000
            
        dt = datetime.datetime.fromtimestamp(timestamp_num)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception as e:
        raise ValueError(f"时间戳转换失败: {str(e)}")

def datetime_to_timestamp(datetime_str: str, timestamp_type: str = 'seconds') -> str:
    """日期时间转时间戳"""
    try:
        import datetime
        
        # 尝试多种日期格式
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d %H:%M',
            '%Y/%m/%d'
        ]
        
        dt = None
        for fmt in formats:
            try:
                dt = datetime.datetime.strptime(datetime_str, fmt)
                break
            except ValueError:
                continue
                
        if dt is None:
            raise ValueError("不支持的日期格式")
            
        timestamp = dt.timestamp()
        
        if timestamp_type == 'milliseconds':
            timestamp = int(timestamp * 1000)
        elif timestamp_type == 'microseconds':
            timestamp = int(timestamp * 1000000)
        else:
            timestamp = int(timestamp)
            
        return str(timestamp)
    except Exception as e:
        raise ValueError(f"日期时间转换失败: {str(e)}")

def color_hex_to_rgb(hex_color: str) -> str:
    """HEX颜色转RGB"""
    try:
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            raise ValueError("HEX颜色格式错误")
            
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        
        return f"rgb({r}, {g}, {b})"
    except Exception as e:
        raise ValueError(f"HEX转RGB失败: {str(e)}")

def color_rgb_to_hex(rgb_color: str) -> str:
    """RGB颜色转HEX"""
    try:
        # 解析RGB值
        rgb_match = re.match(r'rgb\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)', rgb_color)
        if not rgb_match:
            raise ValueError("RGB格式错误")
            
        r, g, b = map(int, rgb_match.groups())
        
        if not all(0 <= val <= 255 for val in [r, g, b]):
            raise ValueError("RGB值必须在0-255之间")
            
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception as e:
        raise ValueError(f"RGB转HEX失败: {str(e)}")

def number_base_convert(number: str, from_base: int, to_base: int) -> str:
    """进制转换"""
    try:
        if from_base < 2 or from_base > 36 or to_base < 2 or to_base > 36:
            raise ValueError("进制必须在2-36之间")
            
        # 转换为十进制
        decimal_value = int(number, from_base)
        
        # 转换为目标进制
        if to_base == 10:
            return str(decimal_value)
        elif to_base == 2:
            return bin(decimal_value)[2:]
        elif to_base == 8:
            return oct(decimal_value)[2:]
        elif to_base == 16:
            return hex(decimal_value)[2:].upper()
        else:
            # 自定义进制转换
            digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            if decimal_value == 0:
                return "0"
                
            result = ""
            while decimal_value > 0:
                result = digits[decimal_value % to_base] + result
                decimal_value //= to_base
            return result
    except Exception as e:
        raise ValueError(f"进制转换失败: {str(e)}")

def batch_encode_decode(texts: List[str], operation: str, encoding_type: str, **kwargs) -> List[Dict[str, Any]]:
    """批量编码/解码处理"""
    try:
        results = []
        
        # 定义操作函数映射
        operations = {
            'base64_encode': base64_encode,
            'base64_decode': base64_decode,
            'url_encode': url_encode,
            'url_decode': url_decode,
            'html_encode': html_encode,
            'html_decode': html_decode,
            'hex_encode': hex_encode,
            'hex_decode': hex_decode,
            'unicode_encode': unicode_encode,
            'unicode_decode': unicode_decode,
            'ascii_to_char': ascii_to_char,
            'char_to_ascii': char_to_ascii
        }
        
        # 特殊处理的操作
        special_operations = {
            'hash': lambda text: calculate_hash(text, kwargs.get('hash_type', 'md5')),
            'timestamp_to_datetime': lambda text: timestamp_to_datetime(text, kwargs.get('timestamp_type', 'seconds')),
            'datetime_to_timestamp': lambda text: datetime_to_timestamp(text, kwargs.get('timestamp_type', 'seconds')),
            'hex_to_rgb': color_hex_to_rgb,
            'rgb_to_hex': color_rgb_to_hex,
            'json_format': lambda text: format_json(text, kwargs.get('indent', 2)),
            'json_compress': compress_json
        }
        
        # 选择操作函数
        if operation in operations:
            func = operations[operation]
        elif operation in special_operations:
            func = special_operations[operation]
        else:
            raise ValueError(f"不支持的操作类型: {operation}")
        
        # 批量处理
        for i, text in enumerate(texts):
            try:
                if not text.strip():
                    continue
                    
                result = func(text.strip())
                results.append({
                    'index': i + 1,
                    'input': text.strip(),
                    'output': result,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'index': i + 1,
                    'input': text.strip(),
                    'output': '',
                    'status': 'error',
                    'error': str(e)
                })
        
        return results
    except Exception as e:
        raise ValueError(f"批量处理失败: {str(e)}")

def get_encoding_info() -> Dict[str, Any]:
    """获取编码工具信息"""
    return {
        'supported_operations': {
            'base64': {
                'name': 'Base64编码/解码',
                'operations': ['base64_encode', 'base64_decode'],
                'description': '常用的Base64编码和解码'
            },
            'url': {
                'name': 'URL编码/解码', 
                'operations': ['url_encode', 'url_decode'],
                'description': 'URL安全字符编码和解码'
            },
            'html': {
                'name': 'HTML实体编码/解码',
                'operations': ['html_encode', 'html_decode'], 
                'description': 'HTML特殊字符实体编码'
            },
            'hex': {
                'name': '十六进制编码/解码',
                'operations': ['hex_encode', 'hex_decode'],
                'description': '文本与十六进制互转'
            },
            'unicode': {
                'name': 'Unicode编码/解码',
                'operations': ['unicode_encode', 'unicode_decode'],
                'description': 'Unicode转义字符处理'
            },
            'ascii': {
                'name': 'ASCII码转换',
                'operations': ['char_to_ascii', 'ascii_to_char'],
                'description': '字符与ASCII码互转'
            },
            'hash': {
                'name': '哈希计算',
                'operations': ['hash'],
                'description': '计算文本的哈希值',
                'hash_types': ['md5', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512']
            },
            'timestamp': {
                'name': '时间戳转换',
                'operations': ['timestamp_to_datetime', 'datetime_to_timestamp'],
                'description': '时间戳与日期时间互转',
                'timestamp_types': ['seconds', 'milliseconds', 'microseconds']
            },
            'color': {
                'name': '颜色代码转换',
                'operations': ['hex_to_rgb', 'rgb_to_hex'],
                'description': 'HEX与RGB颜色代码互转'
            },
            'json': {
                'name': 'JSON处理',
                'operations': ['json_format', 'json_compress'],
                'description': 'JSON格式化和压缩'
            }
        }
    }
