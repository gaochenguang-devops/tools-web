import ipaddress
import socket
import requests

def get_network_info(ip, mask):
    """计算网络信息"""
    try:
        # 规范化输入
        ip = ip.strip()
        mask = mask.strip()
        
        # 支持多种掩码格式
        if '.' in mask:
            # 点分十进制掩码
            ip_net = f"{ip}/{mask}"
        else:
            # CIDR格式
            try:
                prefix_len = int(mask)
                if prefix_len < 0 or prefix_len > 32:
                    raise ValueError("CIDR前缀长度必须在0-32之间")
                ip_net = f"{ip}/{prefix_len}"
            except ValueError:
                raise ValueError("无效的掩码格式")
        
        net = ipaddress.ip_network(ip_net, strict=False)
        
        # 计算可用IP数量（排除网络地址和广播地址）
        usable_ips = max(0, net.num_addresses - 2) if net.prefixlen < 32 else 1
        
        # 计算可用IP范围
        if net.prefixlen == 32:
            # 主机地址
            first_usable = str(net.network_address)
            last_usable = str(net.network_address)
        elif net.prefixlen == 31:
            # 点对点链路（RFC 3021）
            first_usable = str(net.network_address)
            last_usable = str(net.broadcast_address)
        else:
            # 普通网络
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

def summarize_ip_ranges(ip_ranges):
    """汇总IP地址"""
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
                    result.append(str(start_address))
                else:
                    result.append(f"{start_address}-{end_address}")
                start_address = address
                end_address = start_address
        
        # 添加最后一个范围
        if end_address == start_address:
            result.append(str(start_address))
        else:
            result.append(f"{start_address}-{end_address}")
        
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

def divide_network(network, divide_type, value):
    """
    划分子网
    :param network: 主网段，如 '192.168.0.0/24'
    :param divide_type: 划分方式，'count' 表示按子网数量，'hosts' 表示按主机数量
    :param value: 划分值，当 divide_type 为 'count' 时表示子网数量，为 'hosts' 时表示每个子网的主机数
    :return: 划分结果列表
    """
    try:
        # 输入验证
        network = network.strip()
        value = int(value)
        
        if value <= 0:
            raise ValueError('划分数量必须大于0')
        
        net = ipaddress.ip_network(network, strict=False)
        
        if divide_type == 'count':
            # 按子网数量划分
            if value == 1:
                # 只需要一个子网，返回原网段
                subnets = [net]
            else:
                # 计算所需的额外位数
                bits_needed = (value - 1).bit_length()
                new_prefix = net.prefixlen + bits_needed
                
                if new_prefix > 32:
                    raise ValueError(f'子网数量过大，最多可划分 {2**(32-net.prefixlen)} 个子网')
                
                # 生成子网并限制数量
                subnets = list(net.subnets(new_prefix=new_prefix))[:value]
                
        else:  # hosts
            # 按主机数量划分
            if value == 1:
                # 每个子网1个主机，使用/32
                new_prefix = 32
            else:
                # 计算所需的主机位数（需要额外的2个地址用于网络和广播）
                host_bits = (value + 2 - 1).bit_length()
                new_prefix = 32 - host_bits
            
            if new_prefix < net.prefixlen:
                max_hosts = 2**(32-net.prefixlen) - 2
                raise ValueError(f'主机数量过大，最多支持 {max_hosts} 个主机')
            
            # 生成子网
            subnets = list(net.subnets(new_prefix=new_prefix))
        
        results = []
        
        for i, subnet in enumerate(subnets):
            # 计算可用主机数和范围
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
        
        return results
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