import subprocess
import platform
import json
import time
import re
import ipaddress
import socket
from typing import Dict, List, Any, Optional, Generator
import concurrent.futures
import threading
import uuid

# 全局扫描管理器
scan_sessions = {}

def is_ipv6_address(host: str) -> bool:
    """
    检查是否为IPv6地址
    """
    try:
        ipaddress.IPv6Address(host)
        return True
    except ipaddress.AddressValueError:
        return False

def is_ipv4_address(host: str) -> bool:
    """
    检查是否为IPv4地址
    """
    try:
        ipaddress.IPv4Address(host)
        return True
    except ipaddress.AddressValueError:
        return False

def ping_host(host: str, count: int = 4, timeout: int = 3) -> Dict[str, Any]:
    """
    Ping测试功能
    :param host: 目标主机IP或域名
    :param count: ping次数
    :param timeout: 超时时间(秒)
    :return: ping测试结果
    """
    try:
        # 检查是否为IPv6地址
        is_ipv6 = is_ipv6_address(host)
        
        # 根据操作系统和IP版本选择ping命令
        system = platform.system().lower()
        if system == "windows":
            if is_ipv6:
                cmd = ["ping", "-6", "-n", str(count), "-w", str(timeout * 1000), host]
            else:
                cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
        else:
            if is_ipv6:
                cmd = ["ping6", "-c", str(count), "-W", str(timeout), host]
            else:
                cmd = ["ping", "-c", str(count), "-W", str(timeout), host]
        
        # 执行ping命令
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        # 解析ping结果
        output = result.stdout
        
        if system == "windows":
            return _parse_windows_ping(output, host)
        else:
            return _parse_linux_ping(output, host)
            
    except subprocess.TimeoutExpired:
        return {
            'host': host,
            'status': 'timeout',
            'message': 'ping命令执行超时',
            'packets_sent': count,
            'packets_received': 0,
            'packet_loss': 100.0,
            'avg_time': 0,
            'min_time': 0,
            'max_time': 0,
            'details': []
        }

def ping_stream(host: str, count: int = 4, timeout: int = 3):
    """
    流式Ping测试功能 - 实时输出每次ping的结果
    :param host: 目标主机IP或域名
    :param count: ping次数
    :param timeout: 超时时间(秒)
    :yield: 每次ping的结果
    """
    import json
    
    try:
        # 检查是否为IPv6地址
        is_ipv6 = is_ipv6_address(host)
        
        # 根据操作系统和IP版本选择ping命令
        system = platform.system().lower()
        if system == "windows":
            if is_ipv6:
                cmd = ["ping", "-6", "-n", str(count), "-w", str(timeout * 1000), host]
            else:
                cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
        else:
            if is_ipv6:
                cmd = ["ping6", "-c", str(count), "-W", str(timeout), host]
            else:
                cmd = ["ping", "-c", str(count), "-W", str(timeout), host]
        
        # 发送开始信号
        yield f"data: {json.dumps({'type': 'start', 'host': host, 'count': count})}\n\n"
        
        # 启动进程，实时读取输出
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                                 text=True, universal_newlines=True, bufsize=1)
        
        ping_count = 0
        ping_results = []
        
        for line in iter(process.stdout.readline, ''):
            line = line.strip()
            if not line:
                continue
                
            # 解析每行ping输出
            ping_info = _parse_ping_line(line, system, ping_count)
            if ping_info:
                ping_count += 1
                ping_results.append(ping_info)
                yield f"data: {json.dumps({'type': 'ping', 'data': ping_info, 'progress': ping_count})}\n\n"
        
        process.wait()
        
        # 计算统计信息
        if ping_results:
            successful_pings = [p for p in ping_results if p.get('success', False)]
            packets_sent = len(ping_results)
            packets_received = len(successful_pings)
            packet_loss = ((packets_sent - packets_received) / packets_sent * 100) if packets_sent > 0 else 100
            
            if successful_pings:
                times = [p['time'] for p in successful_pings]
                avg_time = sum(times) / len(times)
                min_time = min(times)
                max_time = max(times)
            else:
                avg_time = min_time = max_time = 0
            
            summary = {
                'host': host,
                'packets_sent': packets_sent,
                'packets_received': packets_received,
                'packet_loss': packet_loss,
                'avg_time': round(avg_time, 2),
                'min_time': min_time,
                'max_time': max_time
            }
            
            yield f"data: {json.dumps({'type': 'complete', 'summary': summary})}\n\n"
        else:
            yield f"data: {json.dumps({'type': 'error', 'message': 'ping执行失败'})}\n\n"
            
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'message': f'ping执行错误: {str(e)}'})}\n\n"

def _parse_ping_line(line: str, system: str, ping_count: int) -> Dict[str, Any]:
    """
    解析单行ping输出
    """
    import re
    
    if system == "windows":
        # Windows ping输出格式
        if "来自" in line or "Reply from" in line or "回复来自" in line:
            # 成功的ping - 扩展正则表达式以匹配更多格式
            time_patterns = [
                r'时间[<=](\d+)ms',
                r'time[<=](\d+)ms', 
                r'时间=(\d+)ms',
                r'time=(\d+)ms',
                r'(\d+)ms',  # 简单的数字ms格式
            ]
            
            time_ms = None
            for pattern in time_patterns:
                time_match = re.search(pattern, line, re.IGNORECASE)
                if time_match:
                    time_ms = int(time_match.group(1))
                    break
            
            if time_ms is not None:
                return {
                    'sequence': ping_count + 1,
                    'success': True,
                    'time': time_ms,
                    'message': line
                }
        elif "请求超时" in line or "Request timed out" in line or "超时" in line:
            # 超时的ping
            return {
                'sequence': ping_count + 1,
                'success': False,
                'time': 0,
                'message': line
            }
    else:
        # Linux ping输出格式
        if "bytes from" in line:
            # 成功的ping
            time_match = re.search(r'time=(\d+\.?\d*)', line)
            seq_match = re.search(r'icmp_seq=(\d+)', line)
            if time_match:
                time_ms = float(time_match.group(1))
                seq = int(seq_match.group(1)) if seq_match else ping_count + 1
                return {
                    'sequence': seq,
                    'success': True,
                    'time': time_ms,
                    'message': line
                }
        elif "no answer" in line or "Destination Host Unreachable" in line:
            # 失败的ping
            return {
                'sequence': ping_count + 1,
                'success': False,
                'time': 0,
                'message': line
            }
    
    return None

def _parse_windows_ping(output: str, host: str) -> Dict[str, Any]:
    """解析Windows ping输出"""
    lines = output.split('\n')
    details = []
    times = []
    packets_sent = 0
    packets_received = 0
    
    for line in lines:
        line = line.strip()
        
        # 解析每次ping的结果
        if 'Reply from' in line or '来自' in line:
            packets_received += 1
            # 提取时间信息
            time_match = re.search(r'time[<=](\d+)ms', line) or re.search(r'时间[<=](\d+)ms', line)
            if time_match:
                ping_time = int(time_match.group(1))
                times.append(ping_time)
                details.append({
                    'sequence': packets_received,
                    'time': ping_time,
                    'status': 'success'
                })
            else:
                details.append({
                    'sequence': packets_received,
                    'time': 0,
                    'status': 'success'
                })
        elif 'Request timed out' in line or '请求超时' in line:
            packets_sent += 1
            details.append({
                'sequence': packets_sent,
                'time': 0,
                'status': 'timeout'
            })
        elif 'Destination host unreachable' in line or '目标主机不可达' in line:
            packets_sent += 1
            details.append({
                'sequence': packets_sent,
                'time': 0,
                'status': 'unreachable'
            })
    
    # 如果没有明确的发送计数，使用接收到的包数加上失败的包数
    if packets_sent == 0:
        packets_sent = len(details)
    
    # 计算统计信息
    packet_loss = ((packets_sent - packets_received) / packets_sent * 100) if packets_sent > 0 else 100
    
    if times:
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        status = 'success'
    else:
        avg_time = min_time = max_time = 0
        status = 'failed'
    
    return {
        'host': host,
        'status': status,
        'message': 'ping测试完成',
        'packets_sent': packets_sent,
        'packets_received': packets_received,
        'packet_loss': round(packet_loss, 1),
        'avg_time': round(avg_time, 1) if times else 0,
        'min_time': min_time if times else 0,
        'max_time': max_time if times else 0,
        'details': details
    }

def _parse_linux_ping(output: str, host: str) -> Dict[str, Any]:
    """解析Linux ping输出"""
    lines = output.split('\n')
    details = []
    times = []
    packets_sent = 0
    packets_received = 0
    
    for line in lines:
        line = line.strip()
        
        # 解析每次ping的结果
        if 'bytes from' in line:
            packets_received += 1
            # 提取时间信息
            time_match = re.search(r'time=(\d+\.?\d*).*ms', line)
            if time_match:
                ping_time = float(time_match.group(1))
                times.append(ping_time)
                details.append({
                    'sequence': packets_received,
                    'time': ping_time,
                    'status': 'success'
                })
        elif 'no answer' in line or 'timeout' in line:
            packets_sent += 1
            details.append({
                'sequence': packets_sent,
                'time': 0,
                'status': 'timeout'
            })
    
    # 解析统计行
    stats_match = re.search(r'(\d+) packets transmitted, (\d+) received', output)
    if stats_match:
        packets_sent = int(stats_match.group(1))
        packets_received = int(stats_match.group(2))
    
    packet_loss = ((packets_sent - packets_received) / packets_sent * 100) if packets_sent > 0 else 100
    
    if times:
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        status = 'success'
    else:
        avg_time = min_time = max_time = 0
        status = 'failed'
    
    return {
        'host': host,
        'status': status,
        'message': 'ping测试完成',
        'packets_sent': packets_sent,
        'packets_received': packets_received,
        'packet_loss': round(packet_loss, 1),
        'avg_time': round(avg_time, 1) if times else 0,
        'min_time': min_time if times else 0,
        'max_time': max_time if times else 0,
        'details': details
    }

def scan_port(host: str, port: int, timeout: int = 3) -> Dict[str, Any]:
    """
    扫描单个端口
    :param host: 目标主机
    :param port: 端口号
    :param timeout: 超时时间
    :return: 扫描结果
    """
    try:
        # 检查是否为IPv6地址
        is_ipv6 = is_ipv6_address(host)
        
        # 根据IP版本选择socket类型
        if is_ipv6:
            sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        else:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
        sock.settimeout(timeout)
        start_time = time.time()
        result = sock.connect_ex((host, port))
        end_time = time.time()
        sock.close()
        
        response_time = round((end_time - start_time) * 1000, 2)
        
        if result == 0:
            return {
                'port': port,
                'status': 'open',
                'response_time': response_time,
                'service': _get_service_name(port)
            }
        else:
            return {
                'port': port,
                'status': 'closed',
                'response_time': response_time,
                'service': _get_service_name(port)
            }
    except Exception as e:
        return {
            'port': port,
            'status': 'error',
            'response_time': 0,
            'service': _get_service_name(port),
            'error': str(e)
        }

def scan_ports(host: str, ports: List[int], timeout: int = 3, max_threads: int = 50) -> Dict[str, Any]:
    """
    批量端口扫描
    :param host: 目标主机
    :param ports: 端口列表
    :param timeout: 超时时间
    :param max_threads: 最大线程数
    :return: 扫描结果
    """
    start_time = time.time()
    results = []
    
    # 使用线程池进行并发扫描
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_threads) as executor:
        future_to_port = {
            executor.submit(scan_port, host, port, timeout): port 
            for port in ports
        }
        
        for future in concurrent.futures.as_completed(future_to_port):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                port = future_to_port[future]
                results.append({
                    'port': port,
                    'status': 'error',
                    'response_time': 0,
                    'service': _get_service_name(port),
                    'error': str(e)
                })
    
    # 按端口号排序
    results.sort(key=lambda x: x['port'])
    
    # 统计信息
    total_ports = len(ports)
    open_ports = len([r for r in results if r['status'] == 'open'])
    closed_ports = len([r for r in results if r['status'] == 'closed'])
    error_ports = len([r for r in results if r['status'] == 'error'])
    
    end_time = time.time()
    scan_duration = round(end_time - start_time, 2)
    
    return {
        'host': host,
        'scan_time': scan_duration,
        'total_ports': total_ports,
        'open_ports': open_ports,
        'closed_ports': closed_ports,
        'error_ports': error_ports,
        'results': results
    }

def port_scan_stream(host: str, ports: List[int], timeout: int = 3, max_threads: int = 50, stop_event=None):
    """
    流式端口扫描功能 - 实时输出每个端口的扫描结果
    :param host: 目标主机
    :param ports: 端口列表
    :param timeout: 超时时间
    :param max_threads: 最大线程数
    :param stop_event: 停止事件标志
    :yield: 每个端口的扫描结果
    """
    import json
    import threading
    from queue import Queue
    
    try:
        total_ports = len(ports)
        
        # 发送开始信号
        yield f"data: {json.dumps({'type': 'start', 'host': host, 'total_ports': total_ports})}\n\n"
        
        # 结果队列和计数器
        result_queue = Queue()
        completed_count = 0
        results = []
        
        def scan_single_port(port):
            """扫描单个端口的线程函数"""
            if stop_event and stop_event.is_set():
                return
            result = scan_port(host, port, timeout)
            if not (stop_event and stop_event.is_set()):
                result_queue.put(result)
        
        # 启动线程池
        threads = []
        for i in range(0, len(ports), max_threads):
            if stop_event and stop_event.is_set():
                break
                
            batch_ports = ports[i:i + max_threads]
            batch_threads = []
            
            for port in batch_ports:
                if stop_event and stop_event.is_set():
                    break
                thread = threading.Thread(target=scan_single_port, args=(port,))
                thread.start()
                batch_threads.append(thread)
            
            threads.extend(batch_threads)
            
            # 等待当前批次完成并收集结果
            for thread in batch_threads:
                thread.join()
            
            # 检查是否被停止
            if stop_event and stop_event.is_set():
                yield f"data: {json.dumps({'type': 'stopped', 'message': '扫描已停止'})}\n\n"
                break
            
            # 收集这批的结果
            batch_results = []
            while not result_queue.empty():
                result = result_queue.get()
                batch_results.append(result)
                completed_count += 1
                results.append(result)
                
                # 实时发送每个端口的结果
                progress = round((completed_count / total_ports) * 100, 1)
                yield f"data: {json.dumps({'type': 'port', 'data': result, 'progress': progress, 'completed': completed_count, 'total': total_ports})}\n\n"
        
        # 计算统计信息
        open_ports = len([r for r in results if r['status'] == 'open'])
        closed_ports = len([r for r in results if r['status'] == 'closed'])
        error_ports = len([r for r in results if r['status'] == 'error'])
        
        # 按端口号排序
        results.sort(key=lambda x: x['port'])
        
        summary = {
            'host': host,
            'total_ports': total_ports,
            'open_ports': open_ports,
            'closed_ports': closed_ports,
            'error_ports': error_ports,
            'results': results
        }
        
        yield f"data: {json.dumps({'type': 'complete', 'summary': summary})}\n\n"
        
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'message': f'端口扫描错误: {str(e)}'})}\n\n"

def traceroute_stream(host: str, max_hops: int = 30, timeout: int = 5):
    """
    流式路由追踪功能 - 实时输出每一跳的结果
    :param host: 目标主机
    :param max_hops: 最大跳数
    :param timeout: 超时时间（秒）
    :yield: 每一跳的结果
    """
    import json
    
    try:
        # 检查是否为IPv6地址
        is_ipv6 = is_ipv6_address(host)
        
        system = platform.system().lower()
        if system == "windows":
            if is_ipv6:
                cmd = ["tracert", "-6", "-h", str(max_hops), "-w", str(timeout * 1000), host]
            else:
                cmd = ["tracert", "-h", str(max_hops), "-w", str(timeout * 1000), host]
        else:
            if is_ipv6:
                cmd = ["traceroute6", "-m", str(max_hops), "-w", str(timeout), host]
            else:
                cmd = ["traceroute", "-m", str(max_hops), "-w", str(timeout), host]
        
        # 发送开始信号
        yield f"data: {json.dumps({'type': 'start', 'host': host, 'max_hops': max_hops})}\n\n"
        
        # 启动进程，实时读取输出
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                                 text=True, universal_newlines=True, bufsize=1)
        
        hop_count = 0
        for line in iter(process.stdout.readline, ''):
            line = line.strip()
            if not line:
                continue
                
            # 解析每一行输出
            if system == "windows":
                hop_info = _parse_windows_traceroute_line(line, hop_count)
            else:
                hop_info = _parse_linux_traceroute_line(line, hop_count)
            
            if hop_info:
                hop_count += 1
                yield f"data: {json.dumps({'type': 'hop', 'data': hop_info})}\n\n"
        
        # 等待进程结束
        process.wait()
        
        # 发送完成信号
        if process.returncode == 0:
            yield f"data: {json.dumps({'type': 'complete', 'status': 'success'})}\n\n"
        else:
            error_output = process.stderr.read()
            yield f"data: {json.dumps({'type': 'error', 'message': error_output or 'traceroute执行失败'})}\n\n"
            
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'message': f'traceroute执行错误: {str(e)}'})}\n\n"

def _parse_windows_traceroute_line(line: str, current_hop: int) -> Dict[str, Any]:
    """解析Windows tracert单行输出"""
    # 匹配跳数行
    hop_match = re.match(r'\s*(\d+)\s+(.+)', line)
    if hop_match:
        hop_num = int(hop_match.group(1))
        hop_data = hop_match.group(2)
        
        # 解析时间和IP（支持IPv4和IPv6）
        times = re.findall(r'(\d+)\s*ms|\*', hop_data)
        # IPv4地址匹配
        ipv4_match = re.search(r'\[?(\d+\.\d+\.\d+\.\d+)\]?', hop_data)
        # IPv6地址匹配（支持完整和压缩格式）
        ipv6_patterns = [
            r'\[([0-9a-fA-F:]+(?:%\w+)?)\]',  # 方括号包围的IPv6
            r'([0-9a-fA-F]{1,4}:[0-9a-fA-F:]*(?:%\w+)?)',  # 标准IPv6格式
            r'(::1)',  # 回环地址
            r'(::)',   # 全零地址
        ]
        ipv6_match = None
        for pattern in ipv6_patterns:
            match = re.search(pattern, hop_data)
            if match and ':' in match.group(1):
                ipv6_match = match
                break
        hostname_match = re.search(r'([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', hop_data)
        
        # 优先使用IPv4，然后IPv6
        ip_address = ''
        if ipv4_match:
            ip_address = ipv4_match.group(1)
        elif ipv6_match:
            ip_address = ipv6_match.group(1)
        
        hop_info = {
            'hop': hop_num,
            'ip': ip_address,
            'hostname': hostname_match.group(1) if hostname_match else '',
            'times': []
        }
        
        for time_str in times:
            if time_str == '*':
                hop_info['times'].append('*')
            else:
                hop_info['times'].append(f"{time_str}ms")
        
        return hop_info
    return None

def _parse_linux_traceroute_line(line: str, current_hop: int) -> Dict[str, Any]:
    """解析Linux traceroute单行输出"""
    # 匹配跳数行
    hop_match = re.match(r'\s*(\d+)\s+(.+)', line)
    if hop_match:
        hop_num = int(hop_match.group(1))
        hop_data = hop_match.group(2)
        
        # 解析时间和IP（支持IPv4和IPv6）
        times = re.findall(r'(\d+\.?\d*)\s*ms|\*', hop_data)
        # IPv4地址匹配
        ipv4_match = re.search(r'\((\d+\.\d+\.\d+\.\d+)\)', hop_data)
        # IPv6地址匹配（支持完整和压缩格式）
        ipv6_patterns = [
            r'\(([0-9a-fA-F:]+(?:%\w+)?)\)',  # 括号包围的IPv6
            r'([0-9a-fA-F]{1,4}:[0-9a-fA-F:]*(?:%\w+)?)',  # 标准IPv6格式
            r'(::1)',  # 回环地址
            r'(::)',   # 全零地址
        ]
        ipv6_match = None
        for pattern in ipv6_patterns:
            match = re.search(pattern, hop_data)
            if match and ':' in match.group(1):
                ipv6_match = match
                break
        hostname_match = re.search(r'^([a-zA-Z0-9.-]+)', hop_data)
        
        # 优先使用IPv4，然后IPv6
        ip_address = ''
        if ipv4_match:
            ip_address = ipv4_match.group(1)
        elif ipv6_match:
            ip_address = ipv6_match.group(1)
        
        hop_info = {
            'hop': hop_num,
            'ip': ip_address,
            'hostname': hostname_match.group(1) if hostname_match else '',
            'times': []
        }
        
        for time_str in times:
            if time_str == '*':
                hop_info['times'].append('*')
            else:
                hop_info['times'].append(f"{time_str}ms")
        
        return hop_info
    return None

def traceroute(host: str, max_hops: int = 30) -> Dict[str, Any]:
    """
    传统路由追踪功能（保持向后兼容）
    :param host: 目标主机
    :param max_hops: 最大跳数
    :return: 路由追踪结果
    """
    try:
        system = platform.system().lower()
        if system == "windows":
            cmd = ["tracert", "-h", str(max_hops), host]
        else:
            cmd = ["traceroute", "-m", str(max_hops), host]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        output = result.stdout
        
        if system == "windows":
            return _parse_windows_traceroute(output, host)
        else:
            return _parse_linux_traceroute(output, host)
            
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'message': 'traceroute命令执行失败',
            'error': str(e)
        }
    except Exception as e:
        return {
            'host': host,
            'status': 'error',
            'message': f'traceroute执行错误: {str(e)}',
            'hops': []
        }

def _parse_windows_traceroute(output: str, host: str) -> Dict[str, Any]:
    """解析Windows tracert输出"""
    lines = output.split('\n')
    hops = []
    
    for line in lines:
        line = line.strip()
        if not line or 'Tracing route' in line or '通过最多' in line:
            continue
            
        # 匹配跳数行
        hop_match = re.match(r'\s*(\d+)\s+(.+)', line)
        if hop_match:
            hop_num = int(hop_match.group(1))
            hop_data = hop_match.group(2)
            
            # 解析时间和IP
            times = re.findall(r'(\d+)\s*ms|\*', hop_data)
            ip_match = re.search(r'\[?(\d+\.\d+\.\d+\.\d+)\]?', hop_data)
            hostname_match = re.search(r'([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', hop_data)
            
            hop_info = {
                'hop': hop_num,
                'ip': ip_match.group(1) if ip_match else '',
                'hostname': hostname_match.group(1) if hostname_match else '',
                'times': []
            }
            
            for time_str in times:
                if time_str == '*':
                    hop_info['times'].append('*')
                else:
                    hop_info['times'].append(f"{time_str}ms")
            
            hops.append(hop_info)
    
    return {
        'host': host,
        'status': 'success',
        'message': 'traceroute完成',
        'hops': hops
    }

def _parse_linux_traceroute(output: str, host: str) -> Dict[str, Any]:
    """解析Linux traceroute输出"""
    lines = output.split('\n')
    hops = []
    
    for line in lines:
        line = line.strip()
        if not line or 'traceroute to' in line:
            continue
            
        # 匹配跳数行
        hop_match = re.match(r'\s*(\d+)\s+(.+)', line)
        if hop_match:
            hop_num = int(hop_match.group(1))
            hop_data = hop_match.group(2)
            
            # 解析时间和IP
            times = re.findall(r'(\d+\.?\d*)\s*ms|\*', hop_data)
            ip_match = re.search(r'\((\d+\.\d+\.\d+\.\d+)\)', hop_data)
            hostname_match = re.search(r'^([a-zA-Z0-9.-]+)', hop_data)
            
            hop_info = {
                'hop': hop_num,
                'ip': ip_match.group(1) if ip_match else '',
                'hostname': hostname_match.group(1) if hostname_match else '',
                'times': []
            }
            
            for time_str in times:
                if time_str == '*':
                    hop_info['times'].append('*')
                else:
                    hop_info['times'].append(f"{time_str}ms")
            
            hops.append(hop_info)
    
    return {
        'host': host,
        'status': 'success',
        'message': 'traceroute完成',
        'hops': hops
    }

def _get_service_name(port: int) -> str:
    """获取端口对应的服务名称"""
    common_ports = {
        21: 'FTP',
        22: 'SSH',
        23: 'Telnet',
        25: 'SMTP',
        53: 'DNS',
        80: 'HTTP',
        110: 'POP3',
        143: 'IMAP',
        443: 'HTTPS',
        993: 'IMAPS',
        995: 'POP3S',
        3389: 'RDP',
        5432: 'PostgreSQL',
        3306: 'MySQL',
        1433: 'MSSQL',
        6379: 'Redis',
        27017: 'MongoDB',
        8080: 'HTTP-Alt',
        8443: 'HTTPS-Alt'
    }
    return common_ports.get(port, 'Unknown')

def batch_ping(hosts: List[str], count: int = 4, timeout: int = 3, max_threads: int = 10) -> List[Dict[str, Any]]:
    """
    批量ping测试
    :param hosts: 主机列表
    :param count: ping次数
    :param timeout: 超时时间
    :param max_threads: 最大线程数
    :return: 批量ping结果
    """
    results = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_threads) as executor:
        future_to_host = {
            executor.submit(ping_host, host, count, timeout): host 
            for host in hosts
        }
        
        for future in concurrent.futures.as_completed(future_to_host):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                host = future_to_host[future]
                results.append({
                    'host': host,
                    'status': 'error',
                    'message': f'ping执行错误: {str(e)}',
                    'packets_sent': count,
                    'packets_received': 0,
                    'packet_loss': 100.0,
                    'avg_time': 0,
                    'min_time': 0,
                    'max_time': 0,
                    'details': []
                })
    
    return results


def tcping(host: str, port: int, count: int = 4, timeout: int = 3) -> Dict[str, Any]:
    """
    TCP端口连通性测试
    
    Args:
        host: 目标主机
        port: 目标端口
        count: 测试次数
        timeout: 超时时间(秒)
    
    Returns:
        测试结果字典
    """
    import socket
    import time
    
    results = {
        'host': host,
        'port': port,
        'success': False,
        'success_count': 0,
        'total_count': count,
        'success_rate': 0,
        'avg_time': 0,
        'min_time': 0,
        'max_time': 0,
        'details': []
    }
    
    times = []
    success_count = 0
    
    try:
        for i in range(count):
            start_time = time.time()
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            
            try:
                result = sock.connect_ex((host, port))
                end_time = time.time()
                response_time = round((end_time - start_time) * 1000, 2)
                
                if result == 0:
                    success_count += 1
                    times.append(response_time)
                    results['details'].append({
                        'sequence': i + 1,
                        'success': True,
                        'time': response_time,
                        'error': None
                    })
                else:
                    results['details'].append({
                        'sequence': i + 1,
                        'success': False,
                        'time': 0,
                        'error': f'连接失败 (错误代码: {result})'
                    })
                    
            except socket.timeout:
                results['details'].append({
                    'sequence': i + 1,
                    'success': False,
                    'time': 0,
                    'error': '连接超时'
                })
            except Exception as e:
                results['details'].append({
                    'sequence': i + 1,
                    'success': False,
                    'time': 0,
                    'error': str(e)
                })
            finally:
                sock.close()
                
        # 计算统计信息
        results['success_count'] = success_count
        results['success_rate'] = round((success_count / count) * 100, 1)
        results['success'] = success_count > 0
        
        if times:
            results['avg_time'] = round(sum(times) / len(times), 2)
            results['min_time'] = round(min(times), 2)
            results['max_time'] = round(max(times), 2)
            
    except Exception as e:
        results['details'].append({
            'sequence': 1,
            'success': False,
            'time': 0,
            'error': f'测试失败: {str(e)}'
        })
    
    return results


def tcping_stream(host: str, port: int, count: int = 4, timeout: int = 3):
    """
    流式TCP端口连通性测试
    
    Args:
        host: 目标主机
        port: 目标端口
        count: 测试次数
        timeout: 超时时间(秒)
    
    Yields:
        实时测试结果
    """
    import socket
    import time
    import json
    
    # 发送开始信号
    yield f"data: {json.dumps({'type': 'start', 'host': host, 'port': port, 'count': count})}\n\n"
    
    times = []
    success_count = 0
    
    try:
        for i in range(count):
            start_time = time.time()
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            
            try:
                result = sock.connect_ex((host, port))
                end_time = time.time()
                response_time = round((end_time - start_time) * 1000, 2)
                
                if result == 0:
                    success_count += 1
                    times.append(response_time)
                    yield f"data: {json.dumps({'type': 'tcping', 'sequence': i + 1, 'success': True, 'time': response_time, 'error': None})}\n\n"
                else:
                    yield f"data: {json.dumps({'type': 'tcping', 'sequence': i + 1, 'success': False, 'time': 0, 'error': f'连接失败 (错误代码: {result})'})}\n\n"
                    
            except socket.timeout:
                yield f"data: {json.dumps({'type': 'tcping', 'sequence': i + 1, 'success': False, 'time': 0, 'error': '连接超时'})}\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'type': 'tcping', 'sequence': i + 1, 'success': False, 'time': 0, 'error': str(e)})}\n\n"
            finally:
                sock.close()
                
        # 计算最终统计信息
        success_rate = round((success_count / count) * 100, 1)
        avg_time = round(sum(times) / len(times), 2) if times else 0
        min_time = round(min(times), 2) if times else 0
        max_time = round(max(times), 2) if times else 0
        
        # 发送完成信号
        yield f"data: {json.dumps({'type': 'complete', 'success': success_count > 0, 'success_count': success_count, 'total_count': count, 'success_rate': success_rate, 'avg_time': avg_time, 'min_time': min_time, 'max_time': max_time})}\n\n"
        
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'message': f'TCPing测试失败: {str(e)}'})}\n\n"
