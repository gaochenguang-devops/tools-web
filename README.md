# IP工具集

一个功能强大的IP地址工具集合，提供多种IP地址相关的计算、转换和网络诊断功能。

## 项目结构

````

tools-web/
├── frontend/                 # 前端项目目录
│   ├── src/
│   │   ├── api/             # API 接口
│   │   │   ├── ip.js        # IP相关接口
│   │   │   └── network.js   # 网络测试接口
│   │   ├── assets/          # 静态资源
│   │   │   └── styles/      # 样式文件
│   │   │       └── common.css
│   │   ├── components/      # 公共组件
│   │   ├── config/          # 配置文件
│   │   │   └── index.js     # 全局配置
│   │   ├── router/          # 路由配置
│   │   │   └── index.js
│   │   ├── utils/           # 工具函数
│   │   │   └── request.js   # axios 封装
│   │   ├── views/           # 页面组件
│   │   │   ├── NetworkCalc.vue    # 网段计算
│   │   │   ├── IpSummary.vue      # IP汇总
│   │   │   ├── IpConversion.vue   # IP转换
│   │   │   ├── IpFormat.vue       # IP格式转换
│   │   │   ├── SubnetCalc.vue     # 子网划分
│   │   │   ├── IpLocation.vue     # IP归属地查询
│   │   │   ├── DnsQuery.vue       # DNS查询
│   │   │   ├── NetworkTest.vue    # 网络连通性测试
│   │   │   └── MortgageCalc.vue   # 房贷计算器
│   │   ├── App.vue          # 根组件
│   │   └── main.js          # 入口文件
│   ├── index.html           # HTML 模板
│   ├── package.json         # 依赖配置
│   └── vite.config.js       # Vite 配置
│
├── backend/                  # 后端项目目录
│   ├── utils/               # 工具函数
│   │   ├── ip_tools.py      # IP处理工具
│   │   ├── dns_tools.py     # DNS查询工具
│   │   ├── network_tools.py # 网络连通性测试工具
│   │   └── logger.py        # 日志工具
│   ├── logs/                # 日志文件目录
│   ├── app.py               # 主应用
│   └── requirements.txt     # Python 依赖
│
├── .gitignore               # Git 忽略配置
├── README.md                # 项目说明
└── LICENSE                  # 许可证


````

## 功能特性

### 🌐 IP地址工具
- **网段计算**
  - IP子网计算
  - 可用地址范围计算
  - 私有地址识别
  - 网络地址和广播地址计算

- **IP汇总**
  - 多个IP地址/网段汇总
  - 智能合并连续地址
  - 支持批量处理

- **IP转换**
  - IPv4转IPv6
  - IPv6转IPv4
  - 支持批量转换
  - 自定义IPv6前缀

- **IP格式转换**
  - 十进制 ↔ 二进制
  - 十进制 ↔ 十六进制
  - 掩码 ↔ CIDR
  - 批量转换支持

- **子网划分**
  - 按子网数量划分
  - 按主机数量划分
  - 自动计算最优划分
  - 显示详细子网信息

- **IP归属地查询**
  - 批量IP地理位置查询
  - 显示国家、地区、城市信息
  - 支持ISP和组织信息查询

### 🔍 网络诊断工具
- **Ping测试**
  - 单个/批量主机Ping测试
  - 详细的延迟和丢包统计
  - 自定义超时和次数设置

- **端口扫描**
  - 多线程并发扫描
  - 常用端口快速扫描
  - 自定义端口范围扫描
  - 端口服务识别

- **实时路由追踪**
  - 流式实时路由追踪
  - 逐跳显示路由信息
  - 动态进度条显示
  - 支持中途停止追踪
  - Server-Sent Events (SSE) 技术

### 🔍 DNS查询工具
- **多类型DNS记录查询**
  - A、AAAA、CNAME、MX、NS、TXT、SOA记录
  - 批量域名查询
  - 并发查询优化
  - 详细的DNS响应信息

### 💰 房贷计算器
- **等额本息计算**
  - 月供金额计算
  - 还款计划表
  - 利息总额统计

- **等额本金计算**
  - 递减月供计算
  - 详细还款明细
  - 利息对比分析

## 技术栈

### 前端
- **Vue 3** - 渐进式JavaScript框架
- **Element Plus** - Vue 3 UI组件库
- **Vite** - 现代化构建工具
- **Vue Router** - 官方路由管理器
- **Axios** - HTTP客户端
- **EventSource** - Server-Sent Events支持

### 后端
- **Python 3.8+** - 编程语言
- **Flask** - 轻量级Web框架
- **Flask-CORS** - 跨域资源共享
- **ipaddress** - IP地址处理
- **dnspython** - DNS查询库
- **requests** - HTTP请求库
- **subprocess** - 系统命令执行

### 核心技术特性
- **Server-Sent Events (SSE)** - 实时数据推送
- **多线程处理** - 并发网络扫描
- **流式数据处理** - 实时路由追踪
- **响应式设计** - 移动端适配
- **模块化架构** - 清晰的代码组织

## 开发环境

### 前端依赖
```json
{
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.0.0",
    "element-plus": "^2.5.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "vite": "^5.0.0",
    "@vitejs/plugin-vue": "^5.0.0"
  }
}
```

### 后端依赖
```
flask==3.0.0
flask-cors==4.0.0
ipaddress==1.0.23
requests==2.31.0
dnspython==2.4.2
werkzeug==3.0.1
```

## 部署要求

### 本地开发环境
**前端**
- Node.js >= 18.0.0
- npm >= 8.0.0

**后端**
- Python >= 3.8
- pip

### Docker部署环境
- Docker >= 20.10.0
- Docker Compose >= 2.0.0
- 支持IPv6的Docker网络（可选）

### 系统要求
- 内存：至少512MB
- 磁盘：至少1GB可用空间
- 网络：需要访问外部API（IP归属地查询等）

## 快速开始

### 方式一：本地开发部署

1. 克隆仓库
```bash
git clone https://github.com/gao1021968831/tools-web.git
cd tools-web
```

2. 后端设置
```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

3. 前端设置
```bash
cd frontend
npm install
npm run dev
```

4. 访问应用
- 前端：http://localhost:5173
- 后端API：http://localhost:5000

### 方式二：Docker Compose部署（推荐）

1. 克隆仓库
```bash
git clone https://github.com/gao1021968831/tools-web.git
cd tools-web
```

2. 构建并启动服务
```bash
docker-compose up -d
```

3. 访问应用
- 应用地址：https://localhost:443
- 支持IPv4/IPv6双栈访问

4. 停止服务
```bash
docker-compose down
```

### 方式三：生产环境部署

1. 构建前端
```bash
cd frontend
npm install
npm run build
```

2. 配置SSL证书（可选）
```bash
mkdir -p frontend/ssl
# 将SSL证书文件放入 frontend/ssl/ 目录
# server.crt - SSL证书
# server.key - 私钥文件
```

3. 启动生产环境
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Docker部署详细说明

### 项目结构
```
tools-web/
├── backend/
│   ├── app.py
│   ├── Dockerfile
│   ├── logs/
│   ├── requirements.txt
│   └── utils/
├── frontend/
│   ├── default.conf
│   ├── dist/
│   ├── Dockerfile
│   └── ssl/
├── docker-compose.yml
└── docker-compose.prod.yml
```

### Docker配置说明

**docker-compose.yml** - 开发/测试环境
- 后端服务：Flask应用，端口5000
- 前端服务：Nginx + Vue.js，端口80/443
- 网络：支持IPv4/IPv6双栈
- 卷挂载：日志持久化、SSL证书

**docker-compose.prod.yml** - 生产环境
- 增加健康检查
- 重启策略：unless-stopped
- 时间同步：挂载系统时间
- 只读挂载：SSL证书目录

### 网络配置
```yaml
networks:
  default:
    enable_ipv6: true

```

### SSL证书配置

**自动生成证书（默认）**
- Dockerfile会自动生成自签名证书
- 适用于开发和内网环境

**使用自定义证书**
```bash
mkdir -p frontend/ssl
# 将证书文件放入ssl目录
cp your-cert.crt frontend/ssl/server.crt
cp your-key.key frontend/ssl/server.key
```

### 常用Docker命令

**构建和启动**
```bash
# 开发环境
docker-compose up -d

# 生产环境
docker-compose -f docker-compose.prod.yml up -d

# 重新构建
docker-compose up -d --build
```

**管理服务**
```bash
# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f backend
docker-compose logs -f frontend

# 停止服务
docker-compose down

# 停止并删除卷
docker-compose down -v
```

**维护操作**
```bash
# 进入容器
docker exec -it flask-backend bash
docker exec -it vue-frontend sh

# 查看资源使用
docker stats

# 清理未使用的镜像
docker system prune -f
```

### 环境变量配置

**后端环境变量**
- `FLASK_ENV`: 运行环境（development/production）
- `FLASK_DEBUG`: 调试模式（0/1）

**前端环境变量**
- 通过nginx配置文件控制
- API代理到后端服务

### 故障排除

**常见问题**
1. **端口冲突**：修改docker-compose.yml中的端口映射
2. **IPv6不支持**：删除网络配置中的IPv6部分
3. **SSL证书问题**：检查ssl目录权限和证书格式
4. **API连接失败**：确认后端服务正常启动

**日志查看**
```bash
# 应用日志
docker-compose logs backend
# Nginx日志
docker-compose logs frontend
# 系统日志
docker logs flask-backend
```

## 使用说明

### IP地址工具

#### 网段计算
1. 输入IP地址和子网掩码
2. 点击"计算"按钮
3. 查看详细的网段信息

#### IP汇总
1. 输入多个IP地址或网段（每行一个）
2. 点击"汇总"按钮
3. 获取优化后的地址范围

#### IP转换
1. 选择转换方向（IPv4转IPv6或IPv6转IPv4）
2. 输入需要转换的IP地址列表
3. 对于IPv4转IPv6，需要提供IPv6前缀
4. 点击"转换"按钮

#### IP格式转换
1. 选择转换类型
2. 输入需要转换的IP地址列表
3. 点击"转换"按钮
4. 可以复制转换结果

#### 子网划分
1. 输入主网段（如：192.168.0.0/24）
2. 选择划分方式：
   - 按子网数量：指定需要划分的子网数量
   - 按主机数量：指定每个子网需要的主机数
3. 输入相应的数值
4. 点击"计算"按钮
5. 查看划分结果

#### IP归属地查询
1. 输入IP地址列表（每行一个）
2. 点击"查询"按钮
3. 查看地理位置信息

### 网络诊断工具

#### Ping测试
1. 输入目标主机（支持批量，每行一个）
2. 设置Ping次数和超时时间
3. 点击"开始Ping"按钮
4. 查看延迟统计和连通性结果

#### 端口扫描
1. 输入目标主机IP或域名
2. 选择扫描模式：
   - 常用端口：扫描预定义的常用端口
   - 端口范围：指定起始和结束端口
   - 自定义端口：输入特定端口列表
3. 设置超时时间
4. 点击"开始扫描"按钮
5. 查看端口开放状态和服务信息

#### 实时路由追踪
1. 输入目标主机IP或域名
2. 设置最大跳数（默认30跳）
3. 点击"开始路由追踪"按钮
4. 实时查看每一跳的路由信息
5. 可随时点击"停止追踪"中断操作
6. 进度条显示当前追踪进度

### DNS查询工具
1. 输入域名列表（每行一个）
2. 选择DNS记录类型（A、AAAA、CNAME、MX等）
3. 点击"查询"按钮
4. 查看详细的DNS记录信息

### 房贷计算器
1. 输入贷款金额、利率和期限
2. 选择还款方式（等额本息/等额本金）
3. 点击"计算"按钮
4. 查看月供金额和还款计划

## 版本历史

### v2.0.0 (2025-09-01)
- 🚀 **重大更新：实时网络诊断功能**
- ✨ 新增网络连通性测试模块
- ✨ 实现实时流式路由追踪（SSE技术）
- ✨ 新增Ping测试功能（单个/批量）
- ✨ 新增端口扫描功能（多线程并发）
- 🎨 添加动态进度条和停止控制
- ⚡️ 大幅提升用户体验（从60秒等待到实时反馈）
- 🔧 完善日志系统（应用日志、API日志、错误日志）
- 📱 优化移动端网络测试界面

### v1.4.0 (2024-03-xx)
- ✨ 新增房贷计算器功能
- ✨ 支持等额本息和等额本金计算
- 🎨 优化整体UI设计
- 🐛 修复DNS查询问题

### v1.3.0 (2024-03-xx)
- ✨ 新增IP归属地查询功能
- ✨ 新增DNS记录查询功能
- 🎨 优化子网划分界面
- 🐛 修复子网计算问题

### v1.2.0 (2024-03-xx)
- ✨ 新增子网划分功能
- 🎨 优化表格显示
- ⚡️ 改进计算性能
- 📱 完善移动端适配

### v1.1.0 (2024-03-xx)
- ✨ 新增IP格式转换功能
- 🎨 优化移动端适配
- 🐛 修复已知问题
- ⚡️ 性能优化

### v1.0.0 (2024-03-xx)
- 🎉 首次发布
- ✨ 实现网段计算功能
- ✨ 实现IP汇总功能
- ✨ 实现IPv4/IPv6转换功能

## 待实现功能
- [ ] IP地址冲突检测
- [ ] 网络性能测试（带宽测试）
- [ ] WHOIS查询功能
- [ ] SSL证书检查
- [ ] 网络拓扑发现
- [ ] 批量网络健康检查
- [ ] 网络监控告警
- [ ] 历史数据统计分析

## 贡献指南

欢迎提交 Issue 和 Pull Request。在提交 PR 之前，请确保：

1. 代码风格符合项目规范
2. 添加必要的测试
3. 更新相关文档
4. 遵循语义化版本规范

## 许可证

[MIT License](LICENSE)

## 作者

- gcg

## 致谢

感谢所有为这个项目做出贡献的开发者。

这个合并后的 README：

1. 包含了完整的项目结构
2. 详细的功能说明
3. 完整的技术栈和依赖信息
4. 清晰的部署和使用指南
5. 版本历史记录
6. 贡献指南和许可信息

## 日志说明

系统包含多种日志文件：
- `app.log`: 记录应用级别的日志，包括启动信息、错误等
- `api.log`: 记录API访问日志，包括请求方法、路径、状态码、处理时间等
- `app_error.log`: 记录应用错误的详细信息，包含完整的堆栈跟踪
- `api_error.log`: 记录API错误的详细信息

日志特性：
- 按天自动切割，文件名格式：`{name}.log.YYYY-MM-DD`
- 保留最近30天的日志记录
- 错误日志单独存储，包含完整的异常堆栈
- 记录详细的请求信息：
  - 请求方法和路径
  - 响应状态码
  - 处理时间
  - 客户端IP
  - User-Agent
- 所有操作都有对应的成功/失败日志记录

日志级别说明：
- INFO: 正常操作日志
- WARNING: 输入验证失败等警告信息
- ERROR: 程序异常等错误信息

日志位置：`backend/logs/`

