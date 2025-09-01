"""
网络测试相关路由
"""
from flask import Blueprint, request, jsonify
from utils.dns_tools import query_dns_records
from utils.network_tools import ping_host, scan_ports, traceroute, traceroute_stream, ping_stream, port_scan_stream
from utils.logger import app_logger, api_logger

def batch_ping(hosts, count=4, timeout=3):
    """批量ping多个主机"""
    results = []
    for host in hosts:
        result = ping_host(host.strip(), count, timeout)
        results.append(result)
    return results

network_bp = Blueprint('network', __name__, url_prefix='/api')


@network_bp.route('/dns/query', methods=['POST'])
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


@network_bp.route('/network/ping', methods=['POST'])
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


@network_bp.route('/network/port-scan', methods=['POST'])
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


@network_bp.route('/network/traceroute', methods=['POST'])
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


@network_bp.route('/network/ping-stream', methods=['GET'])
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
        
        from flask import current_app
        return current_app.response_class(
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


@network_bp.route('/network/port-scan-stream', methods=['GET'])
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
        
        from flask import current_app
        return current_app.response_class(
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


@network_bp.route('/network/traceroute-stream', methods=['GET'])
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
        
        from flask import current_app
        return current_app.response_class(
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


def batch_ping(hosts, count, timeout):
    """批量ping测试"""
    results = []
    for host in hosts:
        try:
            result = ping_host(host, count, timeout)
            results.append(result)
        except Exception as e:
            results.append({
                'host': host,
                'error': str(e),
                'success': False
            })
    return results
