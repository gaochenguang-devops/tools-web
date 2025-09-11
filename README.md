# NetTools 网络工具集

一个现代化的网络工具集合平台，提供全面的IP地址计算、网络诊断、编码转换等功能。基于Vue 3 + Flask的前后端分离架构，支持实时数据流处理和响应式设计。

## 项目结构

````

tools-web/
├── frontend/                 # 前端项目目录
│   ├── src/
│   │   ├── api/             # API 接口
│   │   │   ├── ip.js        # IP相关接口
│   │   │   ├── network.js   # 网络测试接口
│   │   │   └── encoding.js  # 编码转换接口
│   │   ├── assets/          # 静态资源
│   │   │   └── styles/      # 样式文件
│   │   │       ├── common.css
│   │   │       └── loan-calculator.css  # 房贷计算器样式
│   │   ├── components/      # 公共组件
│   │   │   ├── Sidebar.vue         # 侧边栏组件
│   │   │   ├── AboutDialog.vue     # 关于对话框组件
│   │   │   ├── MobileNavigation.vue # 移动端导航组件
│   │   │   └── loan/              # 房贷计算器组件
│   │   │       ├── LoanInputForm.vue    # 贷款输入表单
│   │   │       └── LoanResultDisplay.vue # 结果展示组件
│   │   ├── composables/     # Vue 3 组合式函数
│   │   │   └── useLoanCalculator.js # 房贷计算逻辑
│   │   ├── config/          # 配置文件
│   │   │   └── index.js     # 全局配置
│   │   ├── router/          # 路由配置
│   │   │   └── index.js
│   │   ├── utils/           # 工具函数
│   │   │   └── request.js   # axios 封装
│   │   ├── views/           # 页面组件
│   │   │   ├── NetworkCalc.vue    # 网段计算（重构，CIDR格式输入）
│   │   │   ├── SubnetDivision.vue # 子网划分（独立页面，分页优化）
│   │   │   ├── IpSummary.vue      # IP汇总
│   │   │   ├── IpConversion.vue   # IP转换
│   │   │   ├── IpTransform.vue    # IP格式转换
│   │   │   ├── IpLocation.vue     # IP归属地查询
│   │   │   ├── DnsQuery.vue       # DNS查询
│   │   │   ├── NetworkTest.vue    # 网络连通性测试（IPv6支持）
│   │   │   ├── EncodingTools.vue  # 编码转换工具
│   │   │   └── LoanCalc.vue       # 房贷计算器
│   │   ├── App.vue          # 根组件（模块化重构）
│   │   └── main.js          # 入口文件
│   ├── index.html           # HTML 模板
│   ├── package.json         # 依赖配置
│   └── vite.config.js       # Vite 配置
│
├── backend/                  # 后端项目目录（模块化重构）
│   ├── routes/              # 路由模块（Flask Blueprints）
│   │   ├── __init__.py      # 路由模块初始化
│   │   ├── ip_routes.py     # IP工具相关路由（7个端点）
│   │   ├── network_routes.py # 网络测试相关路由（7个端点）
│   │   └── encoding_routes.py # 编码工具相关路由（4个端点）
│   ├── utils/               # 工具函数模块
│   │   ├── ip_tools.py      # IP处理工具
│   │   ├── dns_tools.py     # DNS查询工具
│   │   ├── network_tools.py # 网络连通性测试工具
│   │   ├── encoding_tools.py # 编码转换工具
│   │   └── logger.py        # 日志工具
│   ├── logs/                # 日志文件目录
│   ├── middleware.py        # 中间件模块
│   ├── app.py               # 主应用（重构后仅32行，含健康检查）
│   ├── requirements.txt     # Python 依赖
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

- **子网划分**
  - 支持IPv4和IPv6网络划分
  - 三种划分方式：按子网数量、按主机数量、按前缀长度
  - 高效分页加载，支持大规模子网划分
  - 性能优化：最多支持100万个子网
  - 实时分页信息显示和进度提示
  - 复制和CSV导出功能
  - CIDR格式输入支持

- **IP汇总**
  - 多个IP地址/网段汇总
  - 智能合并连续地址
  - 支持批量处理
  - 显示详细子网信息


- **IP转换**
  - IPv4转IPv6
  - IPv6转IPv4
  - 支持批量转换
  - 自定义IPv6前缀
  - 十进制 ↔ 二进制
  - 十进制 ↔ 十六进制
  - 掩码 ↔ CIDR
  - 批量转换支持


- **IP归属地查询**
  - 批量IP地理位置查询
  - 显示国家、地区、城市信息
  - 支持ISP和组织信息查询

### 🔍 网络诊断工具
- **Ping测试**
  - 单个/批量主机Ping测试
  - 详细的延迟和丢包统计
  - 自定义超时和次数设置
  - 支持IPv4和IPv6双栈网络

- **端口扫描**
  - 多线程并发扫描
  - 常用端口快速扫描
  - 自定义端口范围扫描
  - 端口服务识别
  - 支持IPv4和IPv6地址

- **实时路由追踪**
  - 流式实时路由追踪
  - 逐跳显示路由信息
  - 动态进度条显示
  - 支持中途停止追踪
  - Server-Sent Events (SSE) 技术
  - IPv4和IPv6路由追踪支持

### 🔍 DNS查询工具
- **多类型DNS记录查询**
  - A、AAAA、CNAME、MX、NS、TXT、SOA记录
  - 批量域名查询
  - 并发查询优化
  - 详细的DNS响应信息

### 🔐 编码转换工具
- **文本编码**
  - Base64编码/解码
  - URL编码/解码
  - HTML实体编码/解码
  - 十六进制编码/解码
  - Unicode编码/解码
  - ASCII码转换

- **哈希计算**
  - MD5、SHA1、SHA224、SHA256、SHA384、SHA512
  - 文件完整性校验
  - 批量哈希计算

- **密码生成器**
  - 安全随机密码生成
  - 可配置字符类型（大小写、数字、符号）
  - 自定义长度和批量生成

- **JSON处理**
  - JSON格式化和压缩
  - 语法验证和美化

- **时间戳转换**
  - Unix时间戳转换
  - 支持秒/毫秒/微秒

- **颜色代码转换**
  - HEX与RGB互转
  - 颜色预览功能

- **进制转换**
  - 2/8/10/16进制互转
  - 批量数值转换

### 💰 房贷计算器
- **等额本息计算**
  - 月供金额计算
  - 完整还款计划表
  - 利息总额和占比统计
  - 支持CSV格式导出

- **等额本金计算**
  - 递减月供计算
  - 详细还款明细表
  - 首月还款额显示
  - 利息对比分析

- **南京本地政策预设**
  - 首套商贷（3.5%利率）
  - 二套商贷（4.2%利率）
  - 首套公积金（2.6%利率）
  - 二套公积金（3.075%利率）
  - 基于2025年8月最新政策

- **数据导出功能**
  - CSV格式导出
  - 包含完整贷款参数和还款明细
  - 支持千分位格式化显示

## 技术栈

### 前端
- **Vue 3** - 渐进式JavaScript框架（Composition API）
- **Element Plus** - Vue 3 UI组件库
- **Vite** - 现代化构建工具
- **Vue Router** - 官方路由管理器
- **Axios** - HTTP客户端
- **EventSource** - Server-Sent Events支持
- **Composables** - Vue 3组合式函数（useLoanCalculator）

### 后端
- **Python 3.8+** - 编程语言
- **Flask** - 轻量级Web框架
- **Flask Blueprints** - 模块化路由管理
- **Flask-CORS** - 跨域资源共享
- **ipaddress** - IP地址处理
- **dnspython** - DNS查询库
- **requests** - HTTP请求库
- **subprocess** - 系统命令执行
- **unittest** - 单元测试框架

### 核心技术特性
- **模块化架构** - Flask Blueprints实现路由分离
- **中间件系统** - 统一的请求处理和日志记录
- **Server-Sent Events (SSE)** - 实时数据推送
- **多线程处理** - 并发网络扫描
- **流式数据处理** - 实时路由追踪
- **响应式设计** - 移动端适配
- **全面测试覆盖** - 单元测试、集成测试、API测试
- **错误处理机制** - 统一的异常处理和日志记录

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
- 开发环境：http://localhost:80 或 https://localhost:443
- 生产环境：https://localhost:443（仅HTTPS）
- 支持IPv4/IPv6双栈访问
- 健康检查：http://localhost:5000/api/health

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
├── backend/                  # 模块化后端架构
│   ├── routes/              # Flask Blueprints路由模块
│   │   ├── __init__.py
│   │   ├── ip_routes.py     # IP工具路由
│   │   ├── network_routes.py # 网络测试路由
│   │   └── encoding_routes.py # 编码工具路由
│   ├── utils/               # 工具函数模块
│   │   ├── ip_tools.py
│   │   ├── dns_tools.py
│   │   ├── network_tools.py
│   │   ├── encoding_tools.py
│   │   └── logger.py
│   ├── middleware.py        # 中间件模块
│   ├── app.py              # 主应用（重构后29行）
│   ├── test_*.py           # 测试套件
│   ├── REFACTOR_SUMMARY.md # 重构文档
│   ├── Dockerfile
│   ├── logs/
│   └── requirements.txt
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
- 增加健康检查（前后端）
- 重启策略：unless-stopped
- 时间同步：挂载系统时间
- 只读挂载：SSL证书目录
- HTTPS专用：仅443端口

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
1. 输入主网段（CIDR格式，如：192.168.0.0/24 或 2001:db8::/32）
2. 选择划分方式：
   - 按子网数量：指定需要划分的子网数量
   - 按主机数量：指定每个子网需要的主机数
   - 按前缀长度：指定新的前缀长度
3. 输入相应的数值
4. 点击"开始划分"按钮
5. 查看划分结果，支持分页加载
6. 使用"复制当前页"或"导出CSV"功能保存结果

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
1. **基本操作**
   - 输入贷款金额（万元）、贷款年限、年利率
   - 选择还款方式（等额本息/等额本金）
   - 点击"立即计算"按钮
   - 查看月供金额和详细还款计划

2. **快速预设**
   - 点击预设按钮快速应用常见贷款方案
   - 支持南京本地最新房贷政策（2025年8月）
   - 包含首套/二套房商贷和公积金贷款

3. **结果查看**
   - 核心指标：总利息、还款总额、月还款额、利息占比
   - 还款明细表：期数、月还款额、本金、利息、剩余本金
   - 支持显示前12期或全部还款明细

4. **数据导出**
   - 点击"导出结果"按钮
   - 默认导出CSV格式（Excel可直接打开）
   - 包含贷款参数、计算结果和完整还款明细
   - 文件名自动包含日期标识

## 版本历史

### v3.3.0 (2025-09-11)
- 🔧 **子网划分功能重构和优化**
- ✨ 子网划分独立页面：从NetworkCalc.vue分离为SubnetDivision.vue
- 🚀 性能大幅提升：支持大规模IPv6子网划分（最多100万个子网）
- 📊 分页机制优化：高效分页加载，避免内存爆炸
- 🎯 用户体验改进：实时分页信息、进度提示、性能警告
- 📁 导出功能：新增CSV格式导出，支持中文编码
- 🔄 CIDR格式统一：网段计算和子网划分统一使用CIDR输入
- 🌐 IPv6全面支持：网络测试工具完整IPv6双栈支持
- 🎨 界面优化：清晰的IP类型标识、响应式设计改进
- 🐛 字段映射修复：解决前后端数据字段不匹配问题

### v3.2.0 (2025-09-01)
- 💰 **房贷计算器全面升级**
- ✨ 新增南京2025年8月最新房贷政策预设
- 📊 完善还款明细显示：支持等额本息/等额本金
- 📁 新增CSV/JSON双格式导出功能
- 🔧 修复数据格式化和显示问题
- 🎨 优化组件架构：LoanInputForm、LoanResultDisplay模块化
- 📱 响应式设计：移动端友好的计算器界面
- ⚡️ 性能优化：composable模式重构计算逻辑

### v3.1.0 (2025-09-01)
- 🎨 **前端架构优化**
- 📦 组件模块化：拆分App.vue为Sidebar、MobileNavigation组件
- 🗑️ 代码精简：移除About对话框，删除冗余样式代码
- 📱 响应式优化：移动端自动隐藏侧边栏，显示底部导航
- 🔧 路由修复：统一导航链接与路由配置
- 🏥 健康检查：新增/api/health端点支持Docker健康监控
- ⚡️ 性能提升：App.vue从1115行精简到162行（85%减少）
- 🎯 用户体验：现代化UI设计，流畅交互动画

### v3.0.0 (2025-01-01)
- 🚀 **重大重构：模块化架构升级**
- 🏗️ 后端完全重构为模块化架构（Flask Blueprints）
- 📦 路由模块化：ip_routes、network_routes、encoding_routes
- 🔧 新增中间件系统：统一请求处理、日志记录、错误处理
- 🧪 完整测试套件：单元测试、集成测试、API测试（100%通过）
- 📝 详细文档：重构总结、测试报告、部署指南
- ⚡️ 性能优化：代码从577行精简到32行主应用
- 🛡️ 增强稳定性：全面的错误处理和日志记录
- 🔍 新增编码工具：完整的编码转换工具集

### v2.0.0 (2024-09-01)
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

## 重构成果

### 🏗️ 架构优化
- **模块化重构**：将577行的单体应用重构为29行的主应用 + 模块化组件
- **Flask Blueprints**：采用蓝图模式实现路由分离和模块管理
- **中间件系统**：统一的请求处理、日志记录和错误处理机制
- **清晰职责分离**：路由、工具函数、中间件各司其职

### 🧪 测试保障
- **100%测试覆盖**：单元测试、集成测试、API端点测试
- **自动化测试**：464行综合测试套件，确保重构后功能完整性
- **Mock测试**：网络操作模拟测试，提高测试稳定性
- **持续验证**：所有测试用例通过，保证代码质量

### 📈 性能提升
- **代码精简**：主应用代码减少95%（577行 → 29行）
- **模块加载**：按需加载，提高启动速度
- **内存优化**：模块化减少内存占用
- **维护性增强**：清晰的模块边界，便于维护和扩展

## 待实现功能

### 网络工具扩展
- [ ] IP地址冲突检测
- [ ] 网络性能测试（带宽测试）
- [ ] WHOIS查询功能
- [ ] SSL证书检查
- [ ] 网络拓扑发现
- [ ] 批量网络健康检查
- [ ] 网络监控告警
- [ ] 历史数据统计分析

### 房贷计算器增强
- [ ] 提前还款计算
- [ ] 组合贷款计算（商贷+公积金）
- [ ] 利率变动影响分析
- [ ] 还款计划对比功能
- [ ] Excel格式导出（.xlsx）
- [ ] 图表可视化展示
- [ ] 历史利率数据查询
- [ ] 税费计算集成

## 贡献指南

欢迎提交 Issue 和 Pull Request。在提交 PR 之前，请确保：

1. 代码风格符合项目规范
2. 添加必要的测试
3. 更新相关文档
4. 遵循语义化版本规范

## 许可证

[MIT License](LICENSE)

## 项目特色

### 🚀 现代化架构
- **前后端分离**：Vue 3 + Flask模块化架构
- **组件化设计**：可复用的Vue组件，清晰的代码结构
- **响应式布局**：完美适配桌面端和移动端
- **实时数据流**：Server-Sent Events技术实现流式处理

### 🔧 开发体验
- **热重载开发**：Vite构建工具，秒级热更新
- **组件化架构**：模块化组件设计，易于维护和扩展
- **Composable模式**：Vue 3组合式API，逻辑复用
- **完整测试覆盖**：单元测试、集成测试、API测试
- **Docker支持**：一键部署，支持开发和生产环境
- **健康监控**：内置健康检查接口，支持容器监控
- **TypeScript就绪**：代码结构支持TypeScript迁移

### 🌐 网络支持
- **IPv4/IPv6双栈**：全面支持现代网络协议
- **跨平台兼容**：Windows/Linux/macOS系统支持
- **SSL/TLS加密**：生产环境HTTPS安全传输
- **CORS支持**：跨域资源共享配置

## 作者

**gcg** - 全栈开发工程师
- 📧 邮箱：hpu_gcg@163.com
- 🔗 GitHub：[@gao1021968831](https://github.com/gao1021968831)

## 致谢

感谢所有为这个项目做出贡献的开发者和开源社区的支持。

## API接口文档

### 健康检查接口
```
GET /api/health
```
**响应示例**：
```json
{
  "status": "healthy",
  "message": "Service is running normally",
  "timestamp": "2025-09-01T13:55:00.000000"
}
```

### IP工具接口
- `POST /api/ip/calculate` - 网段计算
- `POST /api/ip/summarize` - IP汇总
- `POST /api/ip/convert` - IP转换
- `POST /api/ip/format` - 格式转换
- `POST /api/ip/subnet` - 子网划分
- `POST /api/ip/location` - 归属地查询
- `GET /api/ip/info` - 工具信息

### 网络诊断接口
- `POST /api/network/ping` - Ping测试
- `POST /api/network/ping-stream` - 流式Ping测试
- `POST /api/network/port-scan` - 端口扫描
- `POST /api/network/port-scan-stream` - 流式端口扫描
- `POST /api/network/traceroute-stream` - 流式路由追踪
- `POST /api/network/dns-query` - DNS查询
- `GET /api/network/info` - 网络工具信息

### 编码工具接口
- `POST /api/encoding/convert` - 批量编码转换
- `POST /api/encoding/password` - 密码生成
- `POST /api/encoding/base-convert` - 进制转换
- `GET /api/encoding/info` - 编码工具信息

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

