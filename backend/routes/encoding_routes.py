"""
编码工具相关路由
"""
from flask import Blueprint, request, jsonify
from utils.encoding_tools import batch_encode_decode, generate_password, get_encoding_info, number_base_convert
from utils.logger import app_logger, api_logger

encoding_bp = Blueprint('encoding', __name__, url_prefix='/api')


@encoding_bp.route('/encoding/convert', methods=['POST'])
def encoding_convert():
    try:
        data = request.json
        texts = data.get('texts', [])
        operation = data.get('operation')
        encoding_type = data.get('encodingType')
        options = data.get('options', {})
        
        if not texts:
            api_logger.warning("Empty texts list for encoding conversion")
            return jsonify({'error': '文本列表不能为空'}), 400
            
        if not operation:
            api_logger.warning("Missing operation for encoding conversion")
            return jsonify({'error': '操作类型不能为空'}), 400
            
        result = batch_encode_decode(texts, operation, encoding_type, **options)
        api_logger.info(f"Encoding conversion successful - Operation: {operation}, Count: {len(texts)}")
        return jsonify({'data': result})
        
    except Exception as e:
        app_logger.error(f"Encoding conversion failed - Operation: {operation}", exc_info=True)
        return jsonify({'error': str(e)}), 400


@encoding_bp.route('/encoding/password', methods=['POST'])
def generate_password_api():
    try:
        data = request.json
        length = data.get('length', 12)
        include_uppercase = data.get('includeUppercase', True)
        include_lowercase = data.get('includeLowercase', True)
        include_numbers = data.get('includeNumbers', True)
        include_symbols = data.get('includeSymbols', True)
        count = data.get('count', 1)
        
        if count < 1 or count > 100:
            api_logger.warning(f"Invalid password count: {count}")
            return jsonify({'error': '密码数量必须在1-100之间'}), 400
            
        passwords = []
        for _ in range(count):
            password = generate_password(
                length=length,
                include_uppercase=include_uppercase,
                include_lowercase=include_lowercase,
                include_numbers=include_numbers,
                include_symbols=include_symbols
            )
            passwords.append(password)
            
        api_logger.info(f"Password generation successful - Count: {count}, Length: {length}")
        return jsonify({'data': passwords})
        
    except Exception as e:
        app_logger.error("Password generation failed", exc_info=True)
        return jsonify({'error': str(e)}), 400


@encoding_bp.route('/encoding/base-convert', methods=['POST'])
def base_convert():
    try:
        data = request.json
        numbers = data.get('numbers', [])
        from_base = data.get('fromBase', 10)
        to_base = data.get('toBase', 16)
        
        if not numbers:
            api_logger.warning("Empty numbers list for base conversion")
            return jsonify({'error': '数字列表不能为空'}), 400
            
        results = []
        for i, number in enumerate(numbers):
            try:
                if not number.strip():
                    continue
                    
                result = number_base_convert(number.strip(), from_base, to_base)
                results.append({
                    'index': i + 1,
                    'input': number.strip(),
                    'output': result,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'index': i + 1,
                    'input': number.strip(),
                    'output': '',
                    'status': 'error',
                    'error': str(e)
                })
        
        api_logger.info(f"Base conversion successful - From: {from_base}, To: {to_base}, Count: {len(numbers)}")
        return jsonify({'data': results})
        
    except Exception as e:
        app_logger.error(f"Base conversion failed", exc_info=True)
        return jsonify({'error': str(e)}), 400


@encoding_bp.route('/encoding/info', methods=['GET'])
def get_encoding_info_api():
    try:
        result = get_encoding_info()
        api_logger.info("Encoding info retrieved successfully")
        return jsonify({'data': result})
    except Exception as e:
        app_logger.error("Failed to get encoding info", exc_info=True)
        return jsonify({'error': str(e)}), 400
