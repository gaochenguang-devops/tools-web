"""
网络测试相关路由
"""
from flask import Blueprint, request, jsonify
from config import current_config
from utils.dns_tools import query_dns_records
from utils.network_tools import ping_host, scan_ports, traceroute, ping_stream, port_scan_stream, scan_sessions, traceroute_stream, tcping, tcping_stream
from utils.logger import app_logger, api_logger
from utils.response import ok, bad_request, server_error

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
            return bad_request('域名不能为空')
            
        if not record_types:
            api_logger.warning(f"No record types specified for domain: {domain}")
            return bad_request('记录类型不能为空')
            
        results = query_dns_records(domain, record_types)
        api_logger.info(f"DNS query successful - Domain: {domain}, Types: {record_types}")
        return ok(data=results, message="DNS查询成功")
    except Exception as e:
        app_logger.error(f"DNS query failed - Domain: {domain}", exc_info=True)
        return bad_request(str(e))


@network_bp.route('/network/ping', methods=['POST'])
def ping_test():
    try:
        data = request.json
        hosts = data.get('hosts', [])
        count = data.get('count', 4)
        timeout = data.get('timeout', 3)
        
        if not hosts:
            api_logger.warning("Empty hosts list for ping test")
            return bad_request('主机列表不能为空')
            
        if len(hosts) == 1:
            # 单个主机ping
            result = ping_host(hosts[0], count, timeout)
            api_logger.info(f"Ping test successful - Host: {hosts[0]}")
            return ok(data=result, message="Ping测试完成")
        else:
            # 批量ping
            results = batch_ping(hosts, count, timeout)
            api_logger.info(f"Batch ping test successful - Hosts count: {len(hosts)}")
            return ok(data=results, message="批量Ping测试完成")
            
    except Exception as e:
        app_logger.error("Ping test failed", exc_info=True)
        return bad_request(str(e))


@network_bp.route('/network/port-scan', methods=['POST'])
def port_scan():
    try:
        data = request.json
        host = data.get('host')
        ports = data.get('ports', [])
        timeout = data.get('timeout', 3)
        
        if not host:
            api_logger.warning("Empty host for port scan")
            return bad_request('主机不能为空')
            
        if not ports:
            api_logger.warning(f"Empty ports list for host: {host}")
            return bad_request('端口列表不能为空')
        
        # 端口数量限制验证
        if len(ports) > current_config.MAX_PORT_SCAN:
            api_logger.warning(f"Port scan request exceeds limit - Host: {host}, Ports: {len(ports)}")
            return bad_request(f'端口数量不能超过{current_config.MAX_PORT_SCAN}个，当前请求{len(ports)}个端口')
            
        result = scan_ports(host, ports, timeout)
        api_logger.info(f"Port scan successful - Host: {host}, Ports: {len(ports)}")
        return ok(data=result, message="端口扫描完成")
        
    except Exception as e:
        app_logger.error(f"Port scan failed - Host: {host}", exc_info=True)
        return bad_request(str(e))


@network_bp.route('/network/traceroute', methods=['POST'])
def trace_route():
    try:
        data = request.json
        host = data.get('host')
        max_hops = data.get('maxHops', 30)
        
        if not host:
            api_logger.warning("Empty host for traceroute")
            return bad_request('主机不能为空')
            
        result = traceroute(host, max_hops)
        api_logger.info(f"Traceroute successful - Host: {host}")
        return ok(data=result, message="路由追踪完成")
        
    except Exception as e:
        app_logger.error(f"Traceroute failed - Host: {host}", exc_info=True)
        return bad_request(str(e))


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


@network_bp.route('/network/stop-port-scan', methods=['POST'])
def stop_port_scan():
    """停止端口扫描"""
    try:
        data = request.json
        session_id = data.get('session_id')
        
        if not session_id:
            return bad_request('会话ID不能为空')
        
        if session_id in scan_sessions:
            scan_sessions[session_id].set()
            api_logger.info(f"Port scan stopped - Session: {session_id}")
            return ok(message='扫描已停止')
        else:
            from utils.response import not_found
            return not_found('扫描会话不存在或已结束')
            
    except Exception as e:
        app_logger.error(f"Stop port scan failed", exc_info=True)
        return bad_request(str(e))


@network_bp.route('/network/port-scan-stream', methods=['GET'])
def port_scan_stream_api():
    try:
        host = request.args.get('host')
        ports_str = request.args.get('ports', '')
        timeout = int(request.args.get('timeout', 3))
        max_threads = int(request.args.get('maxThreads', 20))
        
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
        
        # 端口数量限制验证
        if len(ports) > current_config.MAX_PORT_SCAN:
            api_logger.warning(f"Port scan request exceeds limit - Host: {host}, Ports: {len(ports)}")
            return jsonify({'error': f'端口数量不能超过{current_config.MAX_PORT_SCAN}个，当前请求{len(ports)}个端口'}), 400
        
        # 创建扫描会话
        import uuid
        import threading
        session_id = str(uuid.uuid4())
        stop_event = threading.Event()
        scan_sessions[session_id] = stop_event
        
        def generate():
            try:
                import json
                # 发送会话ID
                yield f"data: {json.dumps({'type': 'session', 'session_id': session_id})}\n\n"
                
                for chunk in port_scan_stream(host, ports, timeout, max_threads, stop_event):
                    yield chunk
                    if stop_event.is_set():
                        break
                        
                api_logger.info(f"Port scan stream successful - Host: {host}, Ports: {len(ports)}")
            except Exception as e:
                app_logger.error(f"Port scan stream failed - Host: {host}", exc_info=True)
                import json
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
            finally:
                # 清理会话
                if session_id in scan_sessions:
                    del scan_sessions[session_id]
        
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


@network_bp.route('/network/tcping', methods=['POST'])
def tcping_test():
    try:
        data = request.json
        host = data.get('host')
        port = data.get('port')
        count = data.get('count', 4)
        timeout = data.get('timeout', 3)
        
        if not host:
            api_logger.warning("Empty host for tcping test")
            return bad_request('主机不能为空')
            
        if not port:
            api_logger.warning(f"Empty port for tcping test - Host: {host}")
            return bad_request('端口不能为空')
            
        try:
            port = int(port)
            if port < 1 or port > 65535:
                raise ValueError("端口范围错误")
        except ValueError:
            api_logger.warning(f"Invalid port for tcping test - Host: {host}, Port: {port}")
            return bad_request('端口必须是1-65535之间的数字')
            
        result = tcping(host, port, count, timeout)
        api_logger.info(f"TCPing test successful - Host: {host}, Port: {port}")
        return ok(data=result, message="TCPing测试完成")
        
    except Exception as e:
        app_logger.error(f"TCPing test failed - Host: {host}, Port: {port}", exc_info=True)
        return bad_request(str(e))


@network_bp.route('/network/tcping-stream', methods=['GET'])
def tcping_stream_api():
    try:
        host = request.args.get('host')
        port = request.args.get('port')
        count = int(request.args.get('count', 4))
        timeout = int(request.args.get('timeout', 3))
        
        if not host:
            api_logger.warning("Empty host for tcping stream")
            return jsonify({'error': '主机不能为空'}), 400
            
        if not port:
            api_logger.warning(f"Empty port for tcping stream - Host: {host}")
            return jsonify({'error': '端口不能为空'}), 400
            
        try:
            port = int(port)
            if port < 1 or port > 65535:
                raise ValueError("端口范围错误")
        except ValueError:
            api_logger.warning(f"Invalid port for tcping stream - Host: {host}, Port: {port}")
            return jsonify({'error': '端口必须是1-65535之间的数字'}), 400
        
        def generate():
            try:
                for chunk in tcping_stream(host, port, count, timeout):
                    yield chunk
                api_logger.info(f"TCPing stream successful - Host: {host}, Port: {port}")
            except Exception as e:
                app_logger.error(f"TCPing stream failed - Host: {host}, Port: {port}", exc_info=True)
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
        app_logger.error(f"TCPing stream setup failed", exc_info=True)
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
