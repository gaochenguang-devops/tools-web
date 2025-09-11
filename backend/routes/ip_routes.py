"""
IP工具相关路由
"""
from flask import Blueprint, request, jsonify
from utils.ip_tools import (
    get_network_info, 
    summarize_ip_ranges,
    convert_ip_v4_to_v6,
    convert_ip_v6_to_v4,
    ip_dec_to_bin, ip_bin_to_dec,
    ip_dec_to_hex, ip_hex_to_dec,
    mask_to_cidr, cidr_to_mask,
    mac_to_binary, binary_to_mac,
    divide_network, query_ip_location,
    check_ip_contains, check_network_contains, batch_ip_compare, batch_network_compare
)
from utils.logger import app_logger, api_logger
from middleware import get_client_ip

ip_bp = Blueprint('ip', __name__, url_prefix='/api')


@ip_bp.route('/network/calculate', methods=['POST'])
def calculate_network():
    try:
        data = request.json
        ip = data.get('ip')
        mask = data.get('mask')
        
        if not ip or not mask:
            api_logger.warning(f"Invalid input - IP: {ip}, Mask: {mask}")
            return jsonify({'error': 'IP和掩码不能为空'}), 400
            
        result = get_network_info(ip, mask)
        api_logger.info(f"Network calculation successful - IP: {ip}, Mask: {mask}")
        return jsonify({'data': result})
    except Exception as e:
        app_logger.error(f"Network calculation failed - IP: {ip}, Mask: {mask}", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/ip/summary', methods=['POST'])
def summarize_ips():
    try:
        data = request.json
        ip_ranges = data.get('ipRanges', [])
        
        if not ip_ranges:
            api_logger.warning("Empty IP ranges list received")
            return jsonify({'error': 'IP列表不能为空'}), 400
            
        result = summarize_ip_ranges(ip_ranges)
        api_logger.info(f"IP summary successful - Input count: {len(ip_ranges)}, Output count: {len(result)}")
        return jsonify({'data': result})
    except Exception as e:
        app_logger.error("IP summary failed", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/ip/convert', methods=['POST'])
def convert_ip():
    try:
        data = request.json
        direction = data.get('direction')
        ips = data.get('ips', [])
        ipv6_prefix = data.get('ipv6Prefix', '')
        
        if not ips:
            api_logger.warning("Empty IP list for conversion")
            return jsonify({'error': 'IP列表不能为空'}), 400
            
        if direction == 'v4tov6':
            if not ipv6_prefix:
                api_logger.warning("Missing IPv6 prefix for v4tov6 conversion")
                return jsonify({'error': 'IPv6前缀不能为空'}), 400
            result = convert_ip_v4_to_v6(ips, ipv6_prefix)
            api_logger.info(f"IPv4 to IPv6 conversion successful - Count: {len(ips)}")
        elif direction == 'v6tov4':
            result = convert_ip_v6_to_v4(ips)
            api_logger.info(f"IPv6 to IPv4 conversion successful - Count: {len(ips)}")
        else:
            api_logger.warning(f"Invalid conversion direction: {direction}")
            return jsonify({'error': '无效的转换方向'}), 400
            
        return jsonify({'data': result})
    except Exception as e:
        app_logger.error("IP conversion failed", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/ip/format', methods=['POST'])
def format_ip():
    try:
        data = request.get_json()
        convert_type = data.get('type')
        inputs = data.get('inputs', [])

        if not inputs:
            return jsonify({'error': '请输入需要转换的内容'}), 400

        # 根据转换类型调用不同的转换函数
        convert_funcs = {
            'dec2bin': ip_dec_to_bin,
            'bin2dec': ip_bin_to_dec,
            'dec2hex': ip_dec_to_hex,
            'hex2dec': ip_hex_to_dec,
            'mask2cidr': mask_to_cidr,
            'cidr2mask': cidr_to_mask,
            'mac2bin': mac_to_binary,
            'bin2mac': binary_to_mac
        }

        if convert_type not in convert_funcs:
            return jsonify({'error': '不支持的转换类型'}), 400

        # 执行转换
        results = []
        for ip in inputs:
            try:
                result = convert_funcs[convert_type](ip.strip())
                results.append(result)
            except ValueError as e:
                return jsonify({'error': f'输入格式错误: {str(e)}'}), 400

        return jsonify({'data': results})

    except Exception as e:
        return jsonify({'error': f'转换失败: {str(e)}'}), 500


@ip_bp.route('/network/divide', methods=['POST'])
def divide_subnet():
    try:
        data = request.json
        network = data.get('network')
        divide_type = data.get('type')  # 修正参数名
        value = data.get('value')
        page = data.get('page', 1)
        page_size = data.get('page_size', 1000)
        
        if not all([network, divide_type, value]):
            api_logger.warning(f"Incomplete parameters - Network: {network}, Type: {divide_type}, Value: {value}")
            return jsonify({'error': '参数不完整'}), 400
            
        result = divide_network(network, divide_type, value, page, page_size)
        api_logger.info(f"Network division successful - Network: {network}, Type: {divide_type}, Value: {value}, Page: {page}")
        return jsonify({'data': result})
    except Exception as e:
        app_logger.error(f"Network division failed - Network: {network}", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/ip/location', methods=['POST'])
def get_ip_location():
    try:
        data = request.json
        ips = data.get('ips', [])
        
        if not ips:
            api_logger.warning("Empty IP list for location query")
            return jsonify({'error': 'IP列表不能为空'}), 400
            
        results = []
        for ip in ips:
            result = query_ip_location(ip.strip())
            results.append(result)
            
        api_logger.info(f"IP location query successful - Count: {len(ips)}")
        return jsonify({'data': results})
    except Exception as e:
        app_logger.error("IP location query failed", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/ip/current-location', methods=['GET'])
def get_current_ip_location():
    try:
        # 获取客户端真实IP
        client_ip = get_client_ip()
        
        # 查询IP归属地
        result = query_ip_location(client_ip)
        api_logger.info(f"Current IP location query successful - IP: {client_ip}")
        return jsonify({'data': result})
    except Exception as e:
        app_logger.error(f"Current IP location query failed - IP: {client_ip}", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/ip/contains', methods=['POST'])
def check_ip_contains_api():
    """检查IP地址是否包含在网段中"""
    try:
        data = request.json
        network = data.get('network')
        ip = data.get('ip')
        
        if not network:
            api_logger.warning("Empty network for IP contains check")
            return jsonify({'error': '网段不能为空'}), 400
            
        if not ip:
            api_logger.warning(f"Empty IP for contains check - Network: {network}")
            return jsonify({'error': 'IP地址不能为空'}), 400
            
        result = check_ip_contains(network, ip)
        api_logger.info(f"IP contains check successful - Network: {network}, IP: {ip}, Contains: {result['contains']}")
        return jsonify({'data': result})
        
    except Exception as e:
        app_logger.error(f"IP contains check failed - Network: {network}, IP: {ip}", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/network/contains', methods=['POST'])
def check_network_contains_api():
    """检查网段包含关系"""
    try:
        data = request.json
        parent_network = data.get('parent_network')
        child_network = data.get('child_network')
        
        if not parent_network:
            api_logger.warning("Empty parent network for network contains check")
            return jsonify({'error': '父网段不能为空'}), 400
            
        if not child_network:
            api_logger.warning(f"Empty child network for contains check - Parent: {parent_network}")
            return jsonify({'error': '子网段不能为空'}), 400
            
        result = check_network_contains(parent_network, child_network)
        api_logger.info(f"Network contains check successful - Parent: {parent_network}, Child: {child_network}, Relationship: {result.get('relationship')}")
        return jsonify({'data': result})
        
    except Exception as e:
        app_logger.error(f"Network contains check failed - Parent: {parent_network}, Child: {child_network}", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/ip/batch-compare', methods=['POST'])
def batch_ip_compare_api():
    """批量IP地址与网段比较"""
    try:
        data = request.json
        networks = data.get('networks', [])
        ips = data.get('ips', [])
        
        if not networks:
            api_logger.warning("Empty networks list for batch compare")
            return jsonify({'error': '网段列表不能为空'}), 400
            
        if not ips:
            api_logger.warning("Empty IPs list for batch compare")
            return jsonify({'error': 'IP地址列表不能为空'}), 400
            
        # 解析网段列表
        if isinstance(networks, str):
            networks = [net.strip() for net in networks.split('\n') if net.strip()]
            
        # 解析IP列表
        if isinstance(ips, str):
            ips = [ip.strip() for ip in ips.split('\n') if ip.strip()]
            
        # 限制批量比较的数量，避免性能问题
        MAX_NETWORKS = 50
        MAX_IPS = 100
        
        if len(networks) > MAX_NETWORKS:
            api_logger.warning(f"Too many networks for batch compare: {len(networks)}")
            return jsonify({'error': f'网段数量不能超过{MAX_NETWORKS}个，当前{len(networks)}个'}), 400
            
        if len(ips) > MAX_IPS:
            api_logger.warning(f"Too many IPs for batch compare: {len(ips)}")
            return jsonify({'error': f'IP地址数量不能超过{MAX_IPS}个，当前{len(ips)}个'}), 400
            
        result = batch_ip_compare(networks, ips)
        api_logger.info(f"Batch IP compare successful - Networks: {len(networks)}, IPs: {len(ips)}, Contains: {result['statistics']['contains_count']}")
        return jsonify({'data': result})
        
    except Exception as e:
        app_logger.error(f"Batch IP compare failed", exc_info=True)
        return jsonify({'error': str(e)}), 400


@ip_bp.route('/network/batch-compare', methods=['POST'])
def batch_network_compare_api():
    """批量比较网段包含关系"""
    try:
        data = request.json
        parent_networks = data.get('parent_networks', [])
        child_networks = data.get('child_networks', [])
        
        # 输入验证
        if not parent_networks:
            api_logger.warning("Empty parent networks for batch network compare")
            return jsonify({'error': '父网段列表不能为空'}), 400
            
        if not child_networks:
            api_logger.warning("Empty child networks for batch network compare")
            return jsonify({'error': '子网段列表不能为空'}), 400
        
        # 限制数量防止性能问题
        MAX_NETWORKS = 50
        if len(parent_networks) > MAX_NETWORKS:
            api_logger.warning(f"Too many parent networks for batch compare: {len(parent_networks)}")
            return jsonify({'error': f'父网段数量不能超过{MAX_NETWORKS}个，当前{len(parent_networks)}个'}), 400
            
        if len(child_networks) > MAX_NETWORKS:
            api_logger.warning(f"Too many child networks for batch compare: {len(child_networks)}")
            return jsonify({'error': f'子网段数量不能超过{MAX_NETWORKS}个，当前{len(child_networks)}个'}), 400
            
        result = batch_network_compare(parent_networks, child_networks)
        api_logger.info(f"Batch network compare successful - Parent networks: {len(parent_networks)}, Child networks: {len(child_networks)}")
        return jsonify({'data': result})
        
    except Exception as e:
        app_logger.error(f"Batch network compare failed", exc_info=True)
        return jsonify({'error': str(e)}), 400
