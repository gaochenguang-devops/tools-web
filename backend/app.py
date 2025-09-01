from werkzeug.middleware.proxy_fix import ProxyFix
from flask import Flask, request, jsonify
from flask_cors import CORS
from utils.ip_tools import (
    get_network_info, 
    summarize_ip_ranges,
    convert_ip_v4_to_v6,
    convert_ip_v6_to_v4,
    ip_dec_to_bin, ip_bin_to_dec,
    ip_dec_to_hex, ip_hex_to_dec,
    mask_to_cidr, cidr_to_mask,
    divide_network, query_ip_location
)
from utils.dns_tools import query_dns_records
from utils.network_tools import ping_host, scan_ports, traceroute, traceroute_stream, ping_stream, port_scan_stream
from utils.logger import app_logger, api_logger
import time

app = Flask(__name__)
# 配置代理中间件，根据实际的代理层数调整参数
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
CORS(app)

# 请求计时中间件
@app.before_request
def before_request():
    request.start_time = time.time()

def get_client_ip():
    """获取真实的客户端IP地址"""
    # 按优先级依次尝试获取
    if request.headers.get('X-Forwarded-For'):
        # 如果有多个IP，取第一个（最原始的客户端IP）
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr

@app.after_request
def after_request(response):
    duration = time.time() - request.start_time
    client_ip = get_client_ip()
    
    # 扩展的请求信息记录
    request_info = {
        "method": request.method,
        "path": request.path,
        "status_code": response.status_code,
        "duration": f"{duration:.3f}s",
        "client_ip": client_ip,
        "x_forwarded_for": request.headers.get('X-Forwarded-For', '-'),
        "x_real_ip": request.headers.get('X-Real-IP', '-'),
        "host": request.headers.get('Host', '-'),
        "user_agent": request.headers.get('User-Agent', '-'),
        "referer": request.headers.get('Referer', '-')
    }
    
    # 格式化日志消息
    log_message = " | ".join([f"{k}: {v}" for k, v in request_info.items()])
    api_logger.info(log_message)
    
    return response

@app.errorhandler(Exception)
def handle_error(error):
    app_logger.error(f"Error occurred: {str(error)}", exc_info=True)
    return jsonify({'error': str(error)}), 500

@app.route('/api/network/calculate', methods=['POST'])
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

@app.route('/api/ip/summary', methods=['POST'])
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

@app.route('/api/ip/convert', methods=['POST'])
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

@app.route('/api/ip/format', methods=['POST'])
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
            'cidr2mask': cidr_to_mask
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

@app.route('/api/network/divide', methods=['POST'])
def divide_subnet():
    try:
        data = request.json
        network = data.get('network')
        divide_type = data.get('divideType')
        value = data.get('value')
        
        if not all([network, divide_type, value]):
            api_logger.warning(f"Incomplete parameters - Network: {network}, Type: {divide_type}, Value: {value}")
            return jsonify({'error': '参数不完整'}), 400
            
        result = divide_network(network, divide_type, value)
        api_logger.info(f"Network division successful - Network: {network}, Type: {divide_type}, Value: {value}")
        return jsonify({'data': result})
    except Exception as e:
        app_logger.error(f"Network division failed - Network: {network}", exc_info=True)
        return jsonify({'error': str(e)}), 400

@app.route('/api/ip/location', methods=['POST'])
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

@app.route('/api/dns/query', methods=['POST'])
def query_dns():
    try:
        data = request.json
        domain = data.get('domain')
        record_types = data.get('types', [])
        
        if not domain:
            api_logger.warning("Empty domain for DNS query")
            return jsonify({'error': '域名不能为空'}), 400
            
        if not record_types:
            api_logger.warning(f"No record types specified for domain: {domain}")
            return jsonify({'error': '记录类型不能为空'}), 400
            
        results = query_dns_records(domain, record_types)
        api_logger.info(f"DNS query successful - Domain: {domain}, Types: {record_types}")
        return jsonify({'data': results})
    except Exception as e:
        app_logger.error(f"DNS query failed - Domain: {domain}", exc_info=True)
        return jsonify({'error': str(e)}), 400

@app.route('/api/ip/current-location', methods=['GET'])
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

# 网络连通性测试API
@app.route('/api/network/ping', methods=['POST'])
def ping_test():
    try:
        data = request.json
        hosts = data.get('hosts', [])
        count = data.get('count', 4)
        timeout = data.get('timeout', 3)
        
        if not hosts:
            api_logger.warning("Empty hosts list for ping test")
            return jsonify({'error': '主机列表不能为空'}), 400
            
        if len(hosts) == 1:
            # 单个主机ping
            result = ping_host(hosts[0], count, timeout)
            api_logger.info(f"Ping test successful - Host: {hosts[0]}")
            return jsonify({'data': result})
        else:
            # 批量ping
            results = batch_ping(hosts, count, timeout)
            api_logger.info(f"Batch ping test successful - Hosts count: {len(hosts)}")
            return jsonify({'data': results})
            
    except Exception as e:
        app_logger.error("Ping test failed", exc_info=True)
        return jsonify({'error': str(e)}), 400

@app.route('/api/network/port-scan', methods=['POST'])
def port_scan():
    try:
        data = request.json
        host = data.get('host')
        ports = data.get('ports', [])
        timeout = data.get('timeout', 3)
        
        if not host:
            api_logger.warning("Empty host for port scan")
            return jsonify({'error': '主机不能为空'}), 400
            
        if not ports:
            api_logger.warning(f"Empty ports list for host: {host}")
            return jsonify({'error': '端口列表不能为空'}), 400
            
        result = scan_ports(host, ports, timeout)
        api_logger.info(f"Port scan successful - Host: {host}, Ports: {len(ports)}")
        return jsonify({'data': result})
        
    except Exception as e:
        app_logger.error(f"Port scan failed - Host: {host}", exc_info=True)
        return jsonify({'error': str(e)}), 400

@app.route('/api/network/traceroute', methods=['POST'])
def trace_route():
    try:
        data = request.json
        host = data.get('host')
        max_hops = data.get('maxHops', 30)
        
        if not host:
            api_logger.warning("Empty host for traceroute")
            return jsonify({'error': '主机不能为空'}), 400
            
        result = traceroute(host, max_hops)
        api_logger.info(f"Traceroute successful - Host: {host}")
        return jsonify({'data': result})
        
    except Exception as e:
        app_logger.error(f"Traceroute failed - Host: {host}", exc_info=True)
        return jsonify({'error': str(e)}), 400

@app.route('/api/network/ping-stream', methods=['GET'])
def ping_stream_api():
    try:
        host = request.args.get('host')
        count = int(request.args.get('count', 4))
        timeout = int(request.args.get('timeout', 3))
        
        if not host:
            api_logger.warning("Empty host for ping stream")
            return jsonify({'error': '主机不能为空'}), 400
        
        def generate():
            try:
                for chunk in ping_stream(host, count, timeout):
                    yield chunk
                api_logger.info(f"Ping stream successful - Host: {host}, Count: {count}")
            except Exception as e:
                app_logger.error(f"Ping stream failed - Host: {host}", exc_info=True)
                import json
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        return app.response_class(
            generate(),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Cache-Control'
            }
        )
        
    except Exception as e:
        app_logger.error(f"Ping stream setup failed", exc_info=True)
        return jsonify({'error': str(e)}), 400

@app.route('/api/network/port-scan-stream', methods=['GET'])
def port_scan_stream_api():
    try:
        host = request.args.get('host')
        ports_str = request.args.get('ports', '')
        timeout = int(request.args.get('timeout', 3))
        max_threads = int(request.args.get('maxThreads', 50))
        
        if not host:
            api_logger.warning("Empty host for port scan stream")
            return jsonify({'error': '主机不能为空'}), 400
        
        if not ports_str:
            api_logger.warning("Empty ports for port scan stream")
            return jsonify({'error': '端口列表不能为空'}), 400
        
        # 解析端口列表
        try:
            ports = [int(p.strip()) for p in ports_str.split(',') if p.strip()]
        except ValueError:
            return jsonify({'error': '端口格式错误'}), 400
        
        def generate():
            try:
                for chunk in port_scan_stream(host, ports, timeout, max_threads):
                    yield chunk
                api_logger.info(f"Port scan stream successful - Host: {host}, Ports: {len(ports)}")
            except Exception as e:
                app_logger.error(f"Port scan stream failed - Host: {host}", exc_info=True)
                import json
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        return app.response_class(
            generate(),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Cache-Control'
            }
        )
        
    except Exception as e:
        app_logger.error(f"Port scan stream setup failed", exc_info=True)
        return jsonify({'error': str(e)}), 400

@app.route('/api/network/traceroute-stream', methods=['GET'])
def trace_route_stream():
    try:
        host = request.args.get('host')
        max_hops = int(request.args.get('maxHops', 30))
        timeout = int(request.args.get('timeout', 5))
        
        if not host:
            api_logger.warning("Empty host for traceroute stream")
            return jsonify({'error': '主机不能为空'}), 400
        
        def generate():
            try:
                for chunk in traceroute_stream(host, max_hops, timeout):
                    yield chunk
                api_logger.info(f"Traceroute stream successful - Host: {host}, Timeout: {timeout}s")
            except Exception as e:
                app_logger.error(f"Traceroute stream failed - Host: {host}", exc_info=True)
                import json
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        return app.response_class(
            generate(),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Cache-Control'
            }
        )
        
    except Exception as e:
        app_logger.error(f"Traceroute stream setup failed", exc_info=True)
        return jsonify({'error': str(e)}), 400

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