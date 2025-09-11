import ipaddress
import socket
from this import d
import requests
from typing import Dict, Any, List

def get_network_info(ip, mask):
    """计算网络信息 - 支持IPv4和IPv6"""
    try:
        # 规范化输入
        ip = ip.strip()
        mask = mask.strip()
        
        # 检测IP版本
        try:
            ip_addr = ipaddress.ip_address(ip)
            is_ipv6 = isinstance(ip_addr, ipaddress.IPv6Address)
            max_prefix = 128 if is_ipv6 else 32
        except ValueError:
            raise ValueError("无效的IP地址格式")
        
        # 支持多种掩码格式
        if '.' in mask and not is_ipv6:
            # IPv4点分十进制掩码
            ip_net = f"{ip}/{mask}"
        elif ':' in mask and is_ipv6:
            # IPv6可能包含冒号，但这里应该是CIDR格式
            try:
                prefix_len = int(mask)
                if prefix_len < 0 or prefix_len > max_prefix:
                    raise ValueError(f"CIDR前缀长度必须在0-{max_prefix}之间")
                ip_net = f"{ip}/{prefix_len}"
            except ValueError:
                raise ValueError("无效的掩码格式")
        else:
            # CIDR格式
            try:
                prefix_len = int(mask)
                if prefix_len < 0 or prefix_len > max_prefix:
                    raise ValueError(f"CIDR前缀长度必须在0-{max_prefix}之间")
                ip_net = f"{ip}/{prefix_len}"
            except ValueError:
                raise ValueError("无效的掩码格式")
        
        net = ipaddress.ip_network(ip_net, strict=False)
        
        # 根据IP版本计算可用IP数量和范围
        if is_ipv6:
            # IPv6处理
            if net.prefixlen == 128:
                # 单主机地址
                usable_ips = 1
                first_usable = str(net.network_address)
                last_usable = str(net.network_address)
            else:
                # IPv6网络段，所有地址都可用
                usable_ips = net.num_addresses
                # 对于大的IPv6网段，显示范围
                if usable_ips > 1000:
                    first_usable = str(net.network_address)
                    last_usable = str(net.broadcast_address)
                else:
                    hosts = list(net.hosts())
                    if hosts:
                        first_usable = str(hosts[0])
                        last_usable = str(hosts[-1])
                    else:
                        first_usable = str(net.network_address)
                        last_usable = str(net.network_address)
        else:
            # IPv4处理
            if net.prefixlen == 32:
                # 主机地址
                usable_ips = 1
                first_usable = str(net.network_address)
                last_usable = str(net.network_address)
            elif net.prefixlen == 31:
                # 点对点链路（RFC 3021）
                usable_ips = 2
                first_usable = str(net.network_address)
                last_usable = str(net.broadcast_address)
            else:
                # 普通网络（排除网络地址和广播地址）
                usable_ips = max(0, net.num_addresses - 2)
                first_usable = str(net.network_address + 1)
                last_usable = str(net.broadcast_address - 1)
        
        return {
            'is_private': net.is_private,
            'network': str(net.with_netmask),
            'network_cidr': f"{net.network_address}/{net.prefixlen}",
            'network_address': str(net.network_address),
            'broadcast_address': str(net.broadcast_address),
            'total_ips': net.num_addresses,
            'usable_ips': usable_ips,
            'first_usable': first_usable,
            'last_usable': last_usable,
            'prefix_length': net.prefixlen,
            'netmask': str(net.netmask),
            'hostmask': str(net.hostmask)
        }
    except Exception as e:
        raise ValueError(f"网络计算错误: {str(e)}")

def find_minimal_cidr_for_range(start_ip, end_ip):
    """为IP范围找到最小包含的CIDR网段"""
    try:
        start_addr = ipaddress.ip_address(start_ip)
        end_addr = ipaddress.ip_address(end_ip)
        
        # 确定IP版本和最大前缀长度
        if isinstance(start_addr, ipaddress.IPv4Address):
            max_prefix = 32
        else:  # IPv6
            max_prefix = 128
        
        # 如果是单个IP
        if start_addr == end_addr:
            return f"{start_addr}/{max_prefix}"
        
        # 计算包含这个范围的最小网段
        # 从最大前缀开始，逐步扩大网段直到能包含整个范围
        for prefix_len in range(max_prefix, -1, -1):
            try:
                # 尝试创建以start_ip为基础的网段
                network = ipaddress.ip_network(f"{start_addr}/{prefix_len}", strict=False)
                if start_addr in network and end_addr in network:
                    return str(network)
            except ValueError:
                continue
        
        # 如果找不到合适的网段，返回范围格式
        return f"{start_addr}-{end_addr}"
    except Exception:
        return f"{start_ip}-{end_ip}"

def summarize_ip_ranges(ip_ranges):
    """汇总IP地址，返回范围格式和CIDR格式"""
    try:
        address_set = set()
        
        # 解析所有IP范围
        for ip_range in ip_ranges:
            ip_range = ip_range.strip()
            if not ip_range:
                continue
                
            try:
                # 尝试解析为网络
                if '/' in ip_range:
                    network = ipaddress.ip_network(ip_range, strict=False)
                    address_set.update(network.hosts() if network.num_addresses > 2 else [network.network_address])
                elif '-' in ip_range:
                    # 处理IP范围格式 (如 192.168.1.1-192.168.1.10)
                    start_ip, end_ip = ip_range.split('-', 1)
                    start_addr = ipaddress.ip_address(start_ip.strip())
                    end_addr = ipaddress.ip_address(end_ip.strip())
                    
                    if start_addr > end_addr:
                        start_addr, end_addr = end_addr, start_addr
                    
                    current = start_addr
                    while current <= end_addr:
                        address_set.add(current)
                        current += 1
                else:
                    # 单个IP地址
                    address_set.add(ipaddress.ip_address(ip_range))
            except ValueError:
                # 跳过无效的IP范围
                continue
        
        # 排序并合并连续地址
        address_list = sorted(address_set)
        if not address_list:
            return []
        
        result = []
        start_address = address_list[0]
        end_address = start_address
        
        for address in address_list[1:]:
            if address == end_address + 1:
                end_address = address
            else:
                # 添加当前范围
                if end_address == start_address:
                    # 单个IP
                    range_format = str(start_address)
                    cidr_format = f"{start_address}/32"
                else:
                    # IP范围
                    range_format = f"{start_address}-{end_address}"
                    cidr_format = find_minimal_cidr_for_range(start_address, end_address)
                
                result.append({
                    'range': range_format,
                    'cidr': cidr_format,
                    'count': int(end_address) - int(start_address) + 1
                })
                
                start_address = address
                end_address = start_address
        
        # 添加最后一个范围
        if end_address == start_address:
            # 单个IP
            range_format = str(start_address)
            cidr_format = f"{start_address}/32"
        else:
            # IP范围
            range_format = f"{start_address}-{end_address}"
            cidr_format = find_minimal_cidr_for_range(start_address, end_address)
        
        result.append({
            'range': range_format,
            'cidr': cidr_format,
            'count': int(end_address) - int(start_address) + 1
        })
        
        return result
    except Exception as e:
        raise ValueError(f"IP汇总错误: {str(e)}")

def convert_ip_v4_to_v6(ipv4_list, ipv6_prefix):
    """IPv4转IPv6"""
    try:
        result = []
        for ip in ipv4_list:
            if not ip.strip():
                continue
            ipv4 = ipaddress.IPv4Address(ip.strip())
            ipv6 = ipaddress.IPv6Address(ipv6_prefix + str(ipv4))
            result.append(str(ipv6))
        return result
    except Exception as e:
        raise ValueError(f"IPv4转IPv6错误: {str(e)}")

def convert_ip_v6_to_v4(ipv6_list):
    """IPv6转IPv4"""
    try:
        result = []
        for ip in ipv6_list:
            if not ip.strip():
                continue
            ipv4_address = socket.inet_ntoa(socket.inet_pton(socket.AF_INET6, ip.strip())[-4:])
            result.append(ipv4_address)
        return result
    except Exception as e:
        raise ValueError(f"IPv6转IPv4错误: {str(e)}")

def validate_ip_decimal(ip):
    """验证十进制IP地址格式"""
    try:
        ip = ip.strip()
        parts = ip.split('.')
        if len(parts) != 4:
            raise ValueError("IP地址必须包含4个部分")
        
        validated_parts = []
        for part in parts:
            part = part.strip()
            if not part.isdigit():
                raise ValueError("IP地址每个部分必须是数字")
            
            num = int(part)
            if num < 0 or num > 255:
                raise ValueError("IP地址每个部分必须在0-255之间")
            
            # 检查前导零（除了单独的0）
            if len(part) > 1 and part[0] == '0':
                raise ValueError("IP地址部分不能有前导零")
            
            validated_parts.append(str(num))
        
        return validated_parts
    except ValueError as e:
        raise ValueError(str(e))

def ip_dec_to_bin(ip):
    """十进制IP转二进制"""
    parts = validate_ip_decimal(ip)
    binary_parts = [format(int(part), '08b') for part in parts]
    return '.'.join(binary_parts)

def ip_bin_to_dec(ip):
    """二进制IP转十进制"""
    try:
        parts = ip.split('.')
        if len(parts) != 4:
            raise ValueError("IP地址必须包含4个部分")
        
        decimal_parts = []
        for part in parts:
            if not all(bit in '01' for bit in part):
                raise ValueError("二进制IP必须只包含0和1")
            if len(part) != 8:
                raise ValueError("每个部分必须是8位二进制数")
            decimal_parts.append(str(int(part, 2)))
        
        return '.'.join(decimal_parts)
    except ValueError as e:
        raise ValueError(str(e))

def ip_dec_to_hex(ip):
    """十进制IP转十六进制"""
    parts = validate_ip_decimal(ip)
    hex_parts = [format(int(part), '02X') for part in parts]
    return '.'.join(hex_parts)

def ip_hex_to_dec(ip):
    """十六进制IP转十进制"""
    try:
        parts = ip.split('.')
        if len(parts) != 4:
            raise ValueError("IP地址必须包含4个部分")
        
        decimal_parts = []
        for part in parts:
            if not all(c in '0123456789ABCDEFabcdef' for c in part):
                raise ValueError("十六进制IP必须只包含0-9和A-F")
            num = int(part, 16)
            if num < 0 or num > 255:
                raise ValueError("转换后的值必须在0-255之间")
            decimal_parts.append(str(num))
        
        return '.'.join(decimal_parts)
    except ValueError as e:
        raise ValueError(str(e))

def mask_to_cidr(mask):
    """子网掩码转CIDR"""
    try:
        parts = validate_ip_decimal(mask)
        binary = ''.join([format(int(part), '08b') for part in parts])
        
        # 验证掩码格式：必须是连续的1后跟连续的0
        if '01' in binary:
            raise ValueError("无效的子网掩码格式")
        
        return str(binary.count('1'))
    except ValueError as e:
        raise ValueError(str(e))

def cidr_to_mask(cidr):
    """CIDR转子网掩码"""
    try:
        prefix_length = int(cidr)
        if prefix_length < 0 or prefix_length > 32:
            raise ValueError("CIDR必须在0-32之间")
        
        # 生成二进制掩码
        binary = '1' * prefix_length + '0' * (32 - prefix_length)
        
        # 转换为点分十进制
        parts = [
            str(int(binary[i:i+8], 2))
            for i in range(0, 32, 8)
        ]
        
        return '.'.join(parts)
    except ValueError as e:
        raise ValueError(str(e))

def validate_mac_address(mac):
    """验证MAC地址格式"""
    try:
        mac = mac.strip().upper()
        # 支持多种MAC地址格式
        if ':' in mac:
            # 格式: AA:BB:CC:DD:EE:FF
            parts = mac.split(':')
        elif '-' in mac:
            # 格式: AA-BB-CC-DD-EE-FF
            parts = mac.split('-')
        elif '.' in mac:
            # 格式: AABB.CCDD.EEFF
            if mac.count('.') == 2:
                dot_parts = mac.split('.')
                if len(dot_parts) == 3 and all(len(part) == 4 for part in dot_parts):
                    parts = []
                    for part in dot_parts:
                        parts.extend([part[:2], part[2:]])
                else:
                    raise ValueError("点分格式MAC地址格式错误")
            else:
                raise ValueError("点分格式MAC地址必须有2个点")
        elif len(mac) == 12:
            # 格式: AABBCCDDEEFF
            parts = [mac[i:i+2] for i in range(0, 12, 2)]
        else:
            raise ValueError("不支持的MAC地址格式")
        
        if len(parts) != 6:
            raise ValueError("MAC地址必须包含6个部分")
        
        validated_parts = []
        for part in parts:
            if len(part) != 2:
                raise ValueError("MAC地址每个部分必须是2位十六进制数")
            if not all(c in '0123456789ABCDEF' for c in part):
                raise ValueError("MAC地址必须只包含十六进制字符")
            validated_parts.append(part)
        
        return validated_parts
    except ValueError as e:
        raise ValueError(str(e))

def mac_to_binary(mac):
    """MAC地址转二进制"""
    try:
        parts = validate_mac_address(mac)
        binary_parts = [format(int(part, 16), '08b') for part in parts]
        return ':'.join(binary_parts)
    except ValueError as e:
        raise ValueError(f"MAC转二进制错误: {str(e)}")

def binary_to_mac(binary):
    """二进制转MAC地址"""
    try:
        if ':' in binary:
            parts = binary.split(':')
        elif '-' in binary:
            parts = binary.split('-')
        elif '.' in binary:
            parts = binary.split('.')
        else:
            # 连续的48位二进制
            if len(binary) == 48 and all(bit in '01' for bit in binary):
                parts = [binary[i:i+8] for i in range(0, 48, 8)]
            else:
                raise ValueError("二进制MAC地址格式错误")
        
        if len(parts) != 6:
            raise ValueError("二进制MAC地址必须包含6个部分")
        
        mac_parts = []
        for part in parts:
            if not all(bit in '01' for bit in part):
                raise ValueError("二进制MAC地址必须只包含0和1")
            if len(part) != 8:
                raise ValueError("每个部分必须是8位二进制数")
            hex_value = format(int(part, 2), '02X')
            mac_parts.append(hex_value)
        
        return ':'.join(mac_parts)
    except ValueError as e:
        raise ValueError(f"二进制转MAC错误: {str(e)}")

def divide_network(network, divide_type, value, page=1, page_size=1000):
    """
    划分子网 - 支持IPv4和IPv6，支持分页
    :param network: 主网段，如 '192.168.0.0/24' 或 '2001:db8::/32'
    :param divide_type: 划分方式，'count' 表示按子网数量，'hosts' 表示按主机数量，'prefix' 表示按子网后缀长度
    :param value: 划分值，当 divide_type 为 'count' 时表示子网数量，为 'hosts' 时表示每个子网的主机数，为 'prefix' 时表示新的前缀长度
    :param page: 页码，从1开始
    :param page_size: 每页大小，默认1000
    :return: 包含划分结果和分页信息的字典
    """
    try:
        # 输入验证
        network = network.strip()
        value = int(value)
        
        if value <= 0:
            raise ValueError('划分数量必须大于0')
        
        net = ipaddress.ip_network(network, strict=False)
        
        # 确定IP版本和最大前缀长度
        if isinstance(net, ipaddress.IPv4Network):
            max_prefix = 32
            is_ipv6 = False
        else:  # IPv6
            max_prefix = 128
            is_ipv6 = True
        
        if divide_type == 'count':
            # 按子网数量划分
            if value == 1:
                # 只需要一个子网，返回原网段
                subnets = [net]
                subnet_count = 1
            else:
                # 计算所需的额外位数
                bits_needed = (value - 1).bit_length()
                new_prefix = net.prefixlen + bits_needed
                
                if new_prefix > max_prefix:
                    max_subnets = 2**(max_prefix - net.prefixlen)
                    raise ValueError(f'子网数量过大，最多可划分 {max_subnets} 个子网')
                
                # 生成子网并限制数量
                all_subnets = list(net.subnets(new_prefix=new_prefix))
                subnet_count = min(value, len(all_subnets))
                
                # 分页处理
                start_index = (page - 1) * page_size
                end_index = min(start_index + page_size, subnet_count)
                subnets = all_subnets[start_index:end_index]
                
        elif divide_type == 'prefix':
            # 按指定前缀长度划分
            new_prefix = value
            
            # 验证前缀长度
            if new_prefix <= net.prefixlen:
                raise ValueError(f'新前缀长度 /{new_prefix} 必须大于原网段前缀长度 /{net.prefixlen}')
            
            if new_prefix > max_prefix:
                raise ValueError(f'前缀长度不能超过 {max_prefix}')
            
            # 计算子网数量
            subnet_count = 2**(new_prefix - net.prefixlen)
            
            # 设置合理的限制
            MAX_SUBNETS_TOTAL = 1000000  # 总数最多100万个子网
            MAX_SUBNETS_PER_PAGE = 5000  # 每页最多5000个子网
            
            if subnet_count > MAX_SUBNETS_TOTAL:
                raise ValueError(f'子网数量过大 ({subnet_count:,} 个)，最多支持 {MAX_SUBNETS_TOTAL:,} 个子网。'
                               f'建议使用更小的前缀长度差值。')
            
            # 分页处理
            start_index = (page - 1) * page_size
            end_index = min(start_index + page_size, subnet_count)
            
            if start_index >= subnet_count:
                subnets = []
            else:
                # 使用生成器和切片避免生成所有子网
                subnet_generator = net.subnets(new_prefix=new_prefix)
                subnets = []
                
                # 跳过前面的子网
                for i, subnet in enumerate(subnet_generator):
                    if i >= start_index:
                        subnets.append(subnet)
                        if len(subnets) >= page_size or i >= end_index - 1:
                            break
            
        else:  # hosts
            # 按主机数量划分
            if is_ipv6:
                # IPv6不需要网络和广播地址
                if value == 1:
                    new_prefix = 128  # 单主机
                else:
                    host_bits = (value - 1).bit_length()
                    new_prefix = 128 - host_bits
            else:
                # IPv4需要考虑网络和广播地址
                if value == 1:
                    new_prefix = 32  # 单主机
                else:
                    # 计算所需的主机位数（需要额外的2个地址用于网络和广播）
                    host_bits = (value + 2 - 1).bit_length()
                    new_prefix = 32 - host_bits
            
            if new_prefix < net.prefixlen:
                if is_ipv6:
                    max_hosts = 2**(128 - net.prefixlen)
                else:
                    max_hosts = 2**(32 - net.prefixlen) - 2
                raise ValueError(f'主机数量过大，最多支持 {max_hosts} 个主机')
            
            # 生成子网并计算总数
            all_subnets = list(net.subnets(new_prefix=new_prefix))
            subnet_count = len(all_subnets)
            
            # 分页处理
            start_index = (page - 1) * page_size
            end_index = min(start_index + page_size, subnet_count)
            subnets = all_subnets[start_index:end_index]
        
        results = []
        
        for i, subnet in enumerate(subnets):
            # 计算可用主机数和范围
            if is_ipv6:
                # IPv6处理
                if subnet.prefixlen == 128:
                    # 单主机地址
                    usable_hosts = 1
                    ip_range = str(subnet.network_address)
                else:
                    # IPv6网络段
                    usable_hosts = subnet.num_addresses
                    # 对于大的IPv6网段，显示网络地址范围
                    if usable_hosts > 1000:
                        ip_range = f"{subnet.network_address} - {subnet.broadcast_address}"
                    else:
                        hosts = list(subnet.hosts())
                        if hosts:
                            ip_range = f"{hosts[0]} - {hosts[-1]}"
                        else:
                            ip_range = str(subnet.network_address)
                
                results.append({
                    'subnet': str(subnet),
                    'netmask': str(subnet.netmask),
                    'network': str(subnet.network_address),
                    'broadcast': str(subnet.broadcast_address) if hasattr(subnet, 'broadcast_address') else 'N/A',
                    'hosts': usable_hosts,
                    'range': ip_range
                })
            else:
                # IPv4处理
                if subnet.prefixlen == 32:
                    # 主机地址
                    usable_hosts = 1
                    ip_range = str(subnet.network_address)
                elif subnet.prefixlen == 31:
                    # 点对点链路
                    usable_hosts = 2
                    ip_range = f"{subnet.network_address} - {subnet.broadcast_address}"
                else:
                    # 普通网络
                    hosts = list(subnet.hosts())
                    usable_hosts = len(hosts)
                    ip_range = f"{hosts[0]} - {hosts[-1]}" if hosts else 'N/A'
                
                results.append({
                    'subnet': str(subnet),
                    'netmask': str(subnet.netmask),
                    'network': str(subnet.network_address),
                    'broadcast': str(subnet.broadcast_address),
                    'hosts': usable_hosts,
                    'range': ip_range
                })
        
        # 计算分页信息
        total_pages = (subnet_count + page_size - 1) // page_size
        has_next = page < total_pages
        has_prev = page > 1
        
        # 修复分页索引计算
        actual_start = (page - 1) * page_size
        actual_end = min(actual_start + len(results), subnet_count)
        
        # 正确计算显示索引
        if results:
            display_start = actual_start + 1
            display_end = actual_start + len(results)
        else:
            # 当结果为空时，根据页码范围计算
            if actual_start >= subnet_count:
                display_start = 0
                display_end = 0
            else:
                display_start = actual_start + 1
                display_end = actual_start
        
        return {
            'subnets': results,
            'pagination': {
                'current_page': page,
                'page_size': page_size,
                'total_subnets': subnet_count,
                'total_pages': total_pages,
                'has_next': has_next,
                'has_prev': has_prev,
                'start_index': display_start,
                'end_index': display_end
            }
        }
    except ValueError as e:
        raise ValueError(f'参数错误: {str(e)}')
    except Exception as e:
        raise Exception(f'子网划分失败: {str(e)}')

def query_ip_location(ip):
    """查询IP地址归属地"""
    try:
        # 输入验证和清理
        ip = ip.strip()
        
        # 检查是否为私有地址
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local:
                return {
                    'ip': ip,
                    'country': '私有地址',
                    'region': '本地网络',
                    'city': '本地',
                    'isp': '私有网络'
                }
        except ValueError:
            raise ValueError("无效的IP地址格式")

        # 调用IP地址查询API（增加重试机制）
        api_urls = [
            f"http://ip-api.com/json/{ip}?lang=zh-CN",
            f"https://ipapi.co/{ip}/json/"
        ]
        
        for api_url in api_urls:
            try:
                response = requests.get(api_url, timeout=3)
                if response.status_code == 200:
                    data = response.json()
                    
                    if 'ip-api.com' in api_url and data.get('status') == 'success':
                        return {
                            'ip': ip,
                            'country': data.get('country', '未知'),
                            'region': data.get('regionName', '未知'),
                            'city': data.get('city', '未知'),
                            'isp': data.get('isp', '未知')
                        }
                    elif 'ipapi.co' in api_url and 'error' not in data:
                        return {
                            'ip': ip,
                            'country': data.get('country_name', '未知'),
                            'region': data.get('region', '未知'),
                            'city': data.get('city', '未知'),
                            'isp': data.get('org', '未知')
                        }
            except (requests.RequestException, ValueError):
                continue
        
        # 所有API都失败
        return {
            'ip': ip,
            'country': '查询失败',
            'region': '网络错误',
            'city': '未知',
            'isp': '未知'
        }
        
    except Exception as e:
        return {
            'ip': ip,
            'country': f'查询错误: {str(e)}',
            'region': '未知',
            'city': '未知',
            'isp': '未知'
        }


def check_ip_contains(network_input: str, ip_input: str) -> dict[str, Any]:
    """
    检查IP地址是否包含在指定网段中
    
    Args:
        network_input: 网段地址，支持CIDR格式 (如 192.168.1.0/24)
        ip_input: 要检查的IP地址
    
    Returns:
        包含检查结果的字典
    """
    import ipaddress
    
    try:
        # 清理输入，去除首尾空格
        network_input = network_input.strip()
        ip_input = ip_input.strip()
        
        # 解析网段
        network = ipaddress.ip_network(network_input, strict=False)
        
        # 解析IP地址
        ip_addr = ipaddress.ip_address(ip_input)
        
        # 检查IP版本是否匹配
        if network.version != ip_addr.version:
            return {
                'success': False,
                'network': network_input,
                'ip': ip_input,
                'contains': False,
                'error': f'IP版本不匹配：网段是IPv{network.version}，IP地址是IPv{ip_addr.version}',
                'network_info': None,
                'ip_info': None
            }
        
        # 检查包含关系
        contains = ip_addr in network
        
        # 获取网段信息
        network_info = {
            'network': str(network.network_address),
            'broadcast': str(network.broadcast_address) if hasattr(network, 'broadcast_address') else 'N/A',
            'netmask': str(network.netmask),
            'prefix_length': network.prefixlen,
            'version': f'IPv{network.version}',
            'total_addresses': network.num_addresses,
            'usable_addresses': max(0, network.num_addresses - 2) if network.version == 4 else network.num_addresses
        }
        
        # 获取IP地址信息
        ip_info = {
            'address': str(ip_addr),
            'version': f'IPv{ip_addr.version}',
            'is_private': ip_addr.is_private,
            'is_global': ip_addr.is_global,
            'is_loopback': ip_addr.is_loopback,
            'is_multicast': ip_addr.is_multicast
        }
        
        return {
            'success': True,
            'network': network_input,
            'ip': ip_input,
            'contains': contains,
            'error': None,
            'network_info': network_info,
            'ip_info': ip_info
        }
        
    except ValueError as e:
        return {
            'success': False,
            'network': network_input,
            'ip': ip_input,
            'contains': False,
            'error': f'地址格式错误: {str(e)}',
            'network_info': None,
            'ip_info': None
        }
    except Exception as e:
        return {
            'success': False,
            'network': network_input,
            'ip': ip_input,
            'contains': False,
            'error': f'检查失败: {str(e)}',
            'network_info': None,
            'ip_info': None
        }


def check_network_contains(parent_network: str, child_network: str) -> dict[str, Any]:
    """
    检查两个网段的包含关系
    
    Args:
        parent_network: 父网段
        child_network: 子网段
    
    Returns:
        包含关系检查结果的字典
    """
    import ipaddress
    
    try:
        # 清理输入，去除首尾空格
        parent_network = parent_network.strip()
        child_network = child_network.strip()
        
        # 解析网段
        parent_net = ipaddress.ip_network(parent_network, strict=False)
        child_net = ipaddress.ip_network(child_network, strict=False)
        
        # 检查IP版本是否匹配
        if parent_net.version != child_net.version:
            return {
                'success': False,
                'parent_network': parent_network,
                'child_network': child_network,
                'contains': False,
                'error': f'IP版本不匹配：父网段是IPv{parent_net.version}，子网段是IPv{child_net.version}',
                'parent_info': None,
                'child_info': None,
                'relationship': None
            }
        
        # 检查包含关系
        contains = child_net.subnet_of(parent_net)
        overlaps = parent_net.overlaps(child_net)
        
        # 确定关系类型
        if contains:
            relationship = 'contains'  # 父网段包含子网段
        elif parent_net.subnet_of(child_net):
            relationship = 'contained_by'  # 父网段被子网段包含
        elif parent_net == child_net:
            relationship = 'equal'  # 两个网段相等
        elif overlaps:
            relationship = 'overlaps'  # 两个网段重叠
        else:
            relationship = 'separate'  # 两个网段分离
        
        # 获取父网段信息
        parent_info = {
            'network': str(parent_net.network_address),
            'broadcast': str(parent_net.broadcast_address) if hasattr(parent_net, 'broadcast_address') else 'N/A',
            'netmask': str(parent_net.netmask),
            'prefix_length': parent_net.prefixlen,
            'version': f'IPv{parent_net.version}',
            'total_addresses': parent_net.num_addresses
        }
        
        # 获取子网段信息
        child_info = {
            'network': str(child_net.network_address),
            'broadcast': str(child_net.broadcast_address) if hasattr(child_net, 'broadcast_address') else 'N/A',
            'netmask': str(child_net.netmask),
            'prefix_length': child_net.prefixlen,
            'version': f'IPv{child_net.version}',
            'total_addresses': child_net.num_addresses
        }
        
        return {
            'success': True,
            'parent_network': parent_network,
            'child_network': child_network,
            'contains': contains,
            'error': None,
            'parent_info': parent_info,
            'child_info': child_info,
            'relationship': relationship,
            'overlaps': overlaps
        }
        
    except ValueError as e:
        return {
            'success': False,
            'parent_network': parent_network,
            'child_network': child_network,
            'contains': False,
            'error': f'网段格式错误: {str(e)}',
            'parent_info': None,
            'child_info': None,
            'relationship': None
        }
    except Exception as e:
        return {
            'success': False,
            'parent_network': parent_network,
            'child_network': child_network,
            'contains': False,
            'error': f'检查失败: {str(e)}',
            'parent_info': None,
            'child_info': None,
            'relationship': None,
            'overlaps': False
        }


def batch_network_compare(parent_networks: List[str], child_networks: List[str]) -> Dict[str, Any]:
    """
    批量比较网段包含关系
    
    Args:
        parent_networks: 父网段列表
        child_networks: 子网段列表
    
    Returns:
        批量比较结果
    """
    results = {
        'success': True,
        'parent_networks': parent_networks,
        'child_networks': child_networks,
        'comparison_matrix': [],
        'statistics': {
            'total_parent_networks': len(parent_networks),
            'total_child_networks': len(child_networks),
            'total_comparisons': len(parent_networks) * len(child_networks),
            'contains_count': 0,
            'contained_by_count': 0,
            'equal_count': 0,
            'overlaps_count': 0,
            'separate_count': 0,
            'errors_count': 0
        },
        'errors': []
    }
    
    # 创建比较矩阵
    for i, parent_network in enumerate(parent_networks):
        network_result = {
            'parent_network': parent_network,
            'child_results': []
        }
        
        for j, child_network in enumerate(child_networks):
            check_result = check_network_contains(parent_network, child_network)
            
            # 统计结果
            if check_result['success']:
                relationship = check_result.get('relationship', 'unknown')
                if relationship == 'contains':
                    results['statistics']['contains_count'] += 1
                elif relationship == 'contained_by':
                    results['statistics']['contained_by_count'] += 1
                elif relationship == 'equal':
                    results['statistics']['equal_count'] += 1
                elif relationship == 'overlaps':
                    results['statistics']['overlaps_count'] += 1
                elif relationship == 'separate':
                    results['statistics']['separate_count'] += 1
            else:
                results['statistics']['errors_count'] += 1
                results['errors'].append({
                    'parent_network': parent_network,
                    'child_network': child_network,
                    'error': check_result.get('error', '未知错误')
                })
            
            network_result['child_results'].append({
                'child_network': child_network,
                'success': check_result['success'],
                'relationship': check_result.get('relationship', 'unknown'),
                'contains': check_result.get('contains', False),
                'overlaps': check_result.get('overlaps', False),
                'error': check_result.get('error')
            })
        
        results['comparison_matrix'].append(network_result)
    
    # 计算成功率
    total_comparisons = results['statistics']['total_comparisons']
    success_comparisons = total_comparisons - results['statistics']['errors_count']
    results['statistics']['success_rate'] = round(
        (success_comparisons / total_comparisons * 100) if total_comparisons > 0 else 0, 2
    )
    
    return results


def batch_ip_compare(networks: List[str], ips: List[str]) -> dict[str, Any]:
    """
    批量比较IP地址与网段的包含关系
    
    Args:
        networks: 网段列表
        ips: IP地址列表
    
    Returns:
        批量比较结果
    """
    results = {
        'comparison_matrix': [],
        'statistics': {
            'total_comparisons': len(networks) * len(ips),
            'contains_count': 0,
            'not_contains_count': 0,
            'errors_count': 0
        },
        'errors': []
    }
    
    # 创建比较矩阵
    for i, network in enumerate(networks):
        network = network.strip()  # 清理网段输入
        network_results = {
            'network': network,
            'network_index': i,
            'ip_results': []
        }
        
        for j, ip in enumerate(ips):
            ip = ip.strip()  # 清理IP输入
            try:
                check_result = check_ip_contains(network, ip)
                
                ip_result = {
                    'ip': ip,
                    'ip_index': j,
                    'contains': check_result['contains'],
                    'success': check_result['success'],
                    'error': check_result['error']
                }
                
                network_results['ip_results'].append(ip_result)
                
                # 更新统计信息
                if check_result['success']:
                    if check_result['contains']:
                        results['statistics']['contains_count'] += 1
                else:
                    results['statistics']['errors_count'] += 1
                    results['errors'].append({
                        'network': network,
                        'ip': ip,
                        'error': check_result['error']
                    })
                    
            except Exception as e:
                ip_result = {
                    'ip': ip,
                    'ip_index': j,
                    'contains': False,
                    'success': False,
                    'error': str(e)
                }
                network_results['ip_results'].append(ip_result)
                results['statistics']['errors_count'] += 1
                results['errors'].append({
                    'network': network,
                    'ip': ip,
                    'error': str(e)
                })
        
        results['comparison_matrix'].append(network_results)
    
    # 计算成功率
    total_comparisons = results['statistics']['total_comparisons']
    success_count = total_comparisons - results['statistics']['errors_count']
    results['statistics']['success_rate'] = round((success_count / total_comparisons) * 100, 2) if total_comparisons > 0 else 0
    results['statistics']['contains_rate'] = round((results['statistics']['contains_count'] / total_comparisons) * 100, 2) if total_comparisons > 0 else 0
    
    return results