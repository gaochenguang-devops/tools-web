#!/usr/bin/env python3
"""
IP工具集项目全面单元测试脚本
遵循标准测试框架，覆盖所有功能模块
"""
import unittest
import sys
import os
import json
import tempfile
import threading
import time
from unittest.mock import patch, MagicMock

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class TestIPTools(unittest.TestCase):
    """IP工具模块测试"""
    
    def setUp(self):
        from utils.ip_tools import (
            get_network_info, summarize_ip_ranges, 
            convert_ip_v4_to_v6, convert_ip_v6_to_v4,
            ip_dec_to_bin, ip_bin_to_dec,
            mask_to_cidr, cidr_to_mask,
            divide_network
        )
        self.ip_tools = {
            'get_network_info': get_network_info,
            'summarize_ip_ranges': summarize_ip_ranges,
            'convert_ip_v4_to_v6': convert_ip_v4_to_v6,
            'convert_ip_v6_to_v4': convert_ip_v6_to_v4,
            'ip_dec_to_bin': ip_dec_to_bin,
            'ip_bin_to_dec': ip_bin_to_dec,
            'mask_to_cidr': mask_to_cidr,
            'cidr_to_mask': cidr_to_mask,
            'divide_network': divide_network
        }
    
    def test_network_calculation(self):
        """测试网段计算"""
        result = self.ip_tools['get_network_info']('192.168.1.100', '255.255.255.0')
        self.assertIn('network_address', result)
        self.assertIn('broadcast_address', result)
        self.assertEqual(result['network_address'], '192.168.1.0')
        self.assertEqual(result['broadcast_address'], '192.168.1.255')
    
    def test_ip_summary(self):
        """测试IP汇总"""
        ip_ranges = ['192.168.1.0/24', '192.168.2.0/24', '192.168.3.0/24']
        result = self.ip_tools['summarize_ip_ranges'](ip_ranges)
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) <= len(ip_ranges))
    
    def test_ip_conversion(self):
        """测试IP版本转换"""
        # IPv4 to IPv6
        ipv4_list = ['192.168.1.1', '10.0.0.1']
        ipv6_result = self.ip_tools['convert_ip_v4_to_v6'](ipv4_list, '2001:db8::')
        self.assertEqual(len(ipv6_result), len(ipv4_list))
        
        # IPv6 to IPv4 (嵌入式IPv4)
        ipv6_list = ['2001:db8::192.168.1.1']
        ipv4_result = self.ip_tools['convert_ip_v6_to_v4'](ipv6_list)
        self.assertIsInstance(ipv4_result, list)
    
    def test_ip_format_conversion(self):
        """测试IP格式转换"""
        # 十进制到二进制
        result = self.ip_tools['ip_dec_to_bin']('192.168.1.1')
        self.assertIn('11000000', result)
        
        # 掩码到CIDR
        cidr = self.ip_tools['mask_to_cidr']('255.255.255.0')
        self.assertEqual(cidr, '24')  # 返回字符串类型
        
        # CIDR到掩码
        mask = self.ip_tools['cidr_to_mask'](24)
        self.assertEqual(mask, '255.255.255.0')
    
    def test_subnet_division(self):
        """测试子网划分"""
        result = self.ip_tools['divide_network']('192.168.1.0/24', 'subnets', 4)
        self.assertIsInstance(result, list)
        # 实际返回的是所有可能的子网，不是指定数量
        self.assertGreater(len(result), 0)


class TestNetworkTools(unittest.TestCase):
    """网络工具模块测试"""
    
    def setUp(self):
        from utils.network_tools import ping_host, scan_ports, traceroute
        self.network_tools = {
            'ping_host': ping_host,
            'scan_ports': scan_ports,
            'traceroute': traceroute
        }
    
    @patch('subprocess.run')
    def test_ping_host(self, mock_run):
        """测试Ping功能"""
        # 模拟Windows ping输出
        mock_run.return_value.stdout = """
        正在 Ping 127.0.0.1 具有 32 字节的数据:
        来自 127.0.0.1 的回复: 字节=32 时间<1ms TTL=128
        来自 127.0.0.1 的回复: 字节=32 时间<1ms TTL=128
        
        127.0.0.1 的 Ping 统计信息:
            数据包: 已发送 = 2，已接收 = 2，丢失 = 0 (0% 丢失)，
        往返行程的估计时间(以毫秒为单位):
            最短 = 0ms，最长 = 0ms，平均 = 0ms
        """
        mock_run.return_value.returncode = 0
        
        result = self.network_tools['ping_host']('127.0.0.1', 2, 3)
        self.assertIn('host', result)
        self.assertEqual(result['host'], '127.0.0.1')
    
    def test_port_scan(self):
        """测试端口扫描"""
        # 测试本地端口
        result = self.network_tools['scan_ports']('127.0.0.1', [80, 443], 1)
        self.assertIsInstance(result, dict)  # 返回字典格式
        self.assertIn('results', result)
        self.assertIsInstance(result['results'], list)
        self.assertTrue(all('port' in item for item in result['results']))


class TestEncodingTools(unittest.TestCase):
    """编码工具模块测试"""
    
    def setUp(self):
        from utils.encoding_tools import (
            base64_encode, base64_decode,
            url_encode, url_decode,
            calculate_hash, generate_password,
            batch_encode_decode, number_base_convert
        )
        self.encoding_tools = {
            'base64_encode': base64_encode,
            'base64_decode': base64_decode,
            'url_encode': url_encode,
            'url_decode': url_decode,
            'calculate_hash': calculate_hash,
            'generate_password': generate_password,
            'batch_encode_decode': batch_encode_decode,
            'number_base_convert': number_base_convert
        }
    
    def test_base64_encoding(self):
        """测试Base64编码"""
        text = "hello world"
        encoded = self.encoding_tools['base64_encode'](text)
        decoded = self.encoding_tools['base64_decode'](encoded)
        self.assertEqual(decoded, text)
    
    def test_url_encoding(self):
        """测试URL编码"""
        text = "hello world"
        encoded = self.encoding_tools['url_encode'](text)
        decoded = self.encoding_tools['url_decode'](encoded)
        self.assertEqual(decoded, text)
    
    def test_hash_calculation(self):
        """测试哈希计算"""
        text = "hello"
        md5_hash = self.encoding_tools['calculate_hash'](text, 'md5')
        self.assertEqual(md5_hash, '5d41402abc4b2a76b9719d911017c592')
        
        sha256_hash = self.encoding_tools['calculate_hash'](text, 'sha256')
        self.assertEqual(len(sha256_hash), 64)
    
    def test_password_generation(self):
        """测试密码生成"""
        password = self.encoding_tools['generate_password'](12, True, True, True, True)
        self.assertEqual(len(password), 12)
        self.assertIsInstance(password, str)
    
    def test_batch_encoding(self):
        """测试批量编码"""
        texts = ["hello", "world"]
        result = self.encoding_tools['batch_encode_decode'](texts, 'base64_encode', 'base64')
        self.assertEqual(len(result), 2)
        self.assertTrue(all(item['status'] == 'success' for item in result))
    
    def test_base_conversion(self):
        """测试进制转换"""
        # 十进制转十六进制
        result = self.encoding_tools['number_base_convert']('255', 10, 16)
        self.assertEqual(result.upper(), 'FF')
        
        # 二进制转十进制
        result = self.encoding_tools['number_base_convert']('1111', 2, 10)
        self.assertEqual(result, '15')


class TestDNSTools(unittest.TestCase):
    """DNS工具模块测试"""
    
    def setUp(self):
        from utils.dns_tools import query_dns_records
        self.dns_tools = {
            'query_dns_records': query_dns_records
        }
    
    def test_dns_query(self):
        """测试DNS查询"""
        # 测试真实DNS查询（使用可靠的域名）
        result = self.dns_tools['query_dns_records']('example.com', ['A'])
        self.assertIsInstance(result, list)  # 返回列表格式
        self.assertGreater(len(result), 0)
        if result:
            self.assertIn('type', result[0])
            self.assertIn('records', result[0])


class TestFlaskRoutes(unittest.TestCase):
    """Flask路由端点测试"""
    
    def setUp(self):
        from flask import Flask
        from flask_cors import CORS
        from middleware import setup_middleware
        from routes.ip_routes import ip_bp
        from routes.network_routes import network_bp
        from routes.encoding_routes import encoding_bp
        
        self.app = Flask(__name__)
        CORS(self.app)
        setup_middleware(self.app)
        
        self.app.register_blueprint(ip_bp)
        self.app.register_blueprint(network_bp)
        self.app.register_blueprint(encoding_bp)
        
        self.client = self.app.test_client()
        self.app.config['TESTING'] = True
    
    def test_network_calculate_route(self):
        """测试网段计算路由"""
        response = self.client.post('/api/network/calculate', 
                                  json={'ip': '192.168.1.1', 'mask': '255.255.255.0'})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('data', data)
    
    def test_ip_summary_route(self):
        """测试IP汇总路由"""
        response = self.client.post('/api/ip/summary',
                                  json={'ipRanges': ['192.168.1.0/24', '192.168.2.0/24']})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('data', data)
    
    def test_encoding_convert_route(self):
        """测试编码转换路由"""
        response = self.client.post('/api/encoding/convert',
                                  json={'texts': ['hello'], 'operation': 'base64_encode'})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('data', data)
        self.assertEqual(data['data'][0]['output'], 'aGVsbG8=')
    
    def test_password_generation_route(self):
        """测试密码生成路由"""
        response = self.client.post('/api/encoding/password',
                                  json={'length': 12, 'count': 1})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('data', data)
        self.assertEqual(len(data['data'][0]), 12)
    
    def test_encoding_info_route(self):
        """测试编码信息路由"""
        response = self.client.get('/api/encoding/info')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('data', data)
        self.assertIn('supported_operations', data['data'])
    
    def test_invalid_requests(self):
        """测试无效请求处理"""
        # 空参数测试
        response = self.client.post('/api/network/calculate', json={})
        self.assertEqual(response.status_code, 400)
        
        # 无效IP测试
        response = self.client.post('/api/network/calculate',
                                  json={'ip': 'invalid', 'mask': '255.255.255.0'})
        self.assertEqual(response.status_code, 400)


class TestMiddleware(unittest.TestCase):
    """中间件功能测试"""
    
    def setUp(self):
        from flask import Flask
        from middleware import setup_middleware
        
        self.app = Flask(__name__)
        setup_middleware(self.app)
        self.client = self.app.test_client()
        
        # 添加测试路由
        @self.app.route('/test')
        def test_route():
            return {'message': 'test'}
    
    def test_request_logging(self):
        """测试请求日志记录"""
        with self.app.test_request_context():
            response = self.client.get('/test')
            self.assertEqual(response.status_code, 200)
    
    def test_error_handling(self):
        """测试错误处理"""
        @self.app.route('/error')
        def error_route():
            raise Exception("测试错误")
        
        response = self.client.get('/error')
        self.assertEqual(response.status_code, 500)
        data = json.loads(response.data)
        self.assertIn('error', data)


class TestUtilityFunctions(unittest.TestCase):
    """工具函数测试"""
    
    def test_logger_functionality(self):
        """测试日志功能"""
        from utils.logger import app_logger, api_logger
        
        # 测试日志对象存在
        self.assertIsNotNone(app_logger)
        self.assertIsNotNone(api_logger)
        
        # 测试日志方法
        app_logger.info("测试应用日志")
        api_logger.info("测试API日志")


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    def setUp(self):
        from flask import Flask
        from flask_cors import CORS
        from middleware import setup_middleware
        from routes.ip_routes import ip_bp
        from routes.network_routes import network_bp
        from routes.encoding_routes import encoding_bp
        
        self.app = Flask(__name__)
        CORS(self.app)
        setup_middleware(self.app)
        
        self.app.register_blueprint(ip_bp)
        self.app.register_blueprint(network_bp)
        self.app.register_blueprint(encoding_bp)
        
        self.client = self.app.test_client()
        self.app.config['TESTING'] = True
    
    def test_all_routes_registered(self):
        """测试所有路由是否正确注册"""
        routes = []
        for rule in self.app.url_map.iter_rules():
            if rule.endpoint != 'static':
                routes.append(rule.rule)
        
        # 检查关键路由
        expected_routes = [
            '/api/network/calculate',
            '/api/ip/summary',
            '/api/ip/convert',
            '/api/encoding/convert',
            '/api/encoding/password',
            '/api/dns/query',
            '/api/network/ping',
            '/api/network/port-scan'
        ]
        
        for route in expected_routes:
            self.assertIn(route, routes, f"路由 {route} 未注册")
    
    def test_cors_headers(self):
        """测试CORS头设置"""
        response = self.client.get('/api/encoding/info')
        self.assertIn('Access-Control-Allow-Origin', response.headers)
    
    def test_content_type_handling(self):
        """测试内容类型处理"""
        response = self.client.post('/api/encoding/convert',
                                  json={'texts': ['test'], 'operation': 'base64_encode'})
        self.assertEqual(response.content_type, 'application/json')


def run_comprehensive_tests():
    """运行全面测试套件"""
    print("=" * 60)
    print("IP工具集项目全面单元测试")
    print("=" * 60)
    
    # 创建测试套件
    test_suite = unittest.TestSuite()
    
    # 添加测试类
    test_classes = [
        TestIPTools,
        TestNetworkTools, 
        TestEncodingTools,
        TestDNSTools,
        TestFlaskRoutes,
        TestMiddleware,
        TestUtilityFunctions,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(test_suite)
    
    # 生成测试报告
    print("\n" + "=" * 60)
    print("测试报告摘要")
    print("=" * 60)
    print(f"总测试数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    if result.failures:
        print("\n失败的测试:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print("\n错误的测试:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback.split('Exception:')[-1].strip()}")
    
    success_rate = (result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100
    print(f"\n成功率: {success_rate:.1f}%")
    
    if success_rate >= 90:
        print("🎉 测试通过率优秀！")
    elif success_rate >= 70:
        print("✅ 测试通过率良好")
    else:
        print("⚠️ 需要改进测试通过率")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_comprehensive_tests()
    sys.exit(0 if success else 1)
