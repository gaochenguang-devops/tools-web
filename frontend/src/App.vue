<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <div class="logo">
          <div class="logo-icon">
            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
              <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
              <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="logo-text">
            <span class="logo-main">NetTools</span>
            <span class="logo-sub">网络工具集</span>
          </div>
        </div>
        <el-menu 
          mode="horizontal" 
          router 
          :default-active="$route.path"
          class="nav-menu"
          background-color="transparent"
          text-color="#fff"
          active-text-color="#409EFF">
          <el-menu-item index="/network-calc">
            <el-icon><Monitor /></el-icon>
            网段计算
          </el-menu-item>
          <el-menu-item index="/ip-summary">
            <el-icon><Collection /></el-icon>
            IP汇总
          </el-menu-item>
          <el-menu-item index="/ip-conversion">
            <el-icon><Switch /></el-icon>
            IP转换
          </el-menu-item>
          <el-menu-item index="/ip-format">
            <el-icon><Operation /></el-icon>
            IP格式转换
          </el-menu-item>
          <el-menu-item index="/subnet-calc">
            <el-icon><Operation /></el-icon>
            子网划分
          </el-menu-item>
          <el-menu-item index="/ip-location">
            <el-icon><Location /></el-icon>
            IP归属地
          </el-menu-item>
          <el-menu-item index="/dns-query">
            <el-icon><Connection /></el-icon>
            DNS查询
          </el-menu-item>
          <el-menu-item index="/network-test">
            <el-icon><Monitor /></el-icon>
            网络测试
          </el-menu-item>
          <el-menu-item index="/loan-calc">
            <el-icon><Connection /></el-icon>
            房贷计算器
          </el-menu-item>
        </el-menu>
        <el-button 
          class="about-btn" 
          @click="showAbout">
          <el-icon><InfoFilled /></el-icon>
          关于
        </el-button>
      </div>
    </el-header>
    
    <el-main class="app-main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </el-main>

    <el-footer class="mobile-footer" height="50px">
      <div class="mobile-nav">
        <router-link to="/network-calc" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Monitor /></el-icon>
            <span>网段计算</span>
          </div>
        </router-link>
        
        <router-link to="/ip-summary" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Collection /></el-icon>
            <span>IP汇总</span>
          </div>
        </router-link>
        
        <router-link to="/ip-conversion" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Switch /></el-icon>
            <span>IP转换</span>
          </div>
        </router-link>
        
        <router-link to="/ip-format" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Operation /></el-icon>
            <span>格式转换</span>
          </div>
        </router-link>
        
        <router-link to="/subnet-calc" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Operation /></el-icon>
            <span>子网划分</span>
          </div>
        </router-link>
        
        <router-link to="/ip-location" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Location /></el-icon>
            <span>归属地</span>
          </div>
        </router-link>
        
        <router-link to="/dns-query" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Connection /></el-icon>
            <span>DNS查询</span>
          </div>
        </router-link>
        
        <router-link to="/network-test" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Monitor /></el-icon>
            <span>网络测试</span>
          </div>
        </router-link>
        
        <router-link to="/loan-calc" class="nav-item" custom v-slot="{ navigate, isActive }">
          <div class="nav-item" :class="{ active: isActive }" @click="navigate">
            <el-icon><Connection /></el-icon>
            <span>房贷计算器</span>
          </div>
        </router-link>
        <div class="nav-item" @click="showAbout">
          <el-icon><InfoFilled /></el-icon>
          <span>关于</span>
        </div>
      </div>
    </el-footer>

    <el-dialog
      v-model="showAboutDialog"
      title="关于"
      width="500px"
      class="about-dialog">
      <div class="about-content">
        <div class="about-header">
          <el-icon class="logo-icon" size="48"><Monitor /></el-icon>
          <h2>IP工具集</h2>
          <div class="version">v2.0.0</div>
          <p class="desc">功能强大的IP地址工具集合，支持IPv4/IPv6双栈网络诊断和管理</p>
        </div>
        
        <div class="about-body">
          <h3>🚀 核心功能</h3>
          <div class="feature-grid">
            <div class="feature-card">
              <el-icon><Monitor /></el-icon>
              <span>网段计算</span>
              <p>IP子网计算与地址范围分析</p>
            </div>
            <div class="feature-card">
              <el-icon><Collection /></el-icon>
              <span>IP汇总</span>
              <p>智能合并多个IP地址段</p>
            </div>
            <div class="feature-card">
              <el-icon><Switch /></el-icon>
              <span>IP转换</span>
              <p>IPv4/IPv6相互转换</p>
            </div>
            <div class="feature-card">
              <el-icon><Operation /></el-icon>
              <span>格式转换</span>
              <p>多种进制与掩码格式转换</p>
            </div>
            <div class="feature-card">
              <el-icon><Operation /></el-icon>
              <span>子网划分</span>
              <p>按需求智能划分子网</p>
            </div>
            <div class="feature-card">
              <el-icon><Location /></el-icon>
              <span>IP归属地</span>
              <p>查询IP地理位置信息</p>
            </div>
            <div class="feature-card">
              <el-icon><Connection /></el-icon>
              <span>DNS查询</span>
              <p>多类型DNS记录查询</p>
            </div>
            <div class="feature-card">
              <el-icon><Monitor /></el-icon>
              <span>网络测试</span>
              <p>Ping、端口扫描、路由追踪</p>
            </div>
          </div>
        </div>

        <div class="changelog">
          <h3>📋 更新日志</h3>
          <div class="update-timeline">
            <div class="update-item current">
              <div class="version-badge">v2.0.0</div>
              <div class="update-content">
                <h4>🎉 重大更新</h4>
                <ul>
                  <li>🌐 完整IPv6支持 - 全面支持IPv4/IPv6双栈网络</li>
                  <li>🚀 实时路由追踪 - 流式显示每一跳信息</li>
                  <li>⏱️ 可配置超时 - 灵活的网络测试参数</li>
                  <li>🎨 现代化UI - 全新设计语言和交互体验</li>
                  <li>📱 完美移动端 - 响应式设计适配所有设备</li>
                </ul>
              </div>
            </div>
            <div class="update-item">
              <div class="version-badge">v1.3.0</div>
              <div class="update-content">
                <h4>功能扩展</h4>
                <ul>
                  <li>✨ IP归属地查询功能</li>
                  <li>✨ DNS记录查询功能</li>
                  <li>🎨 优化子网划分界面</li>
                </ul>
              </div>
            </div>
          </div>
        </div>

        <div class="about-footer">
          <div class="tech-stack">
            <h4>🛠️ 技术栈</h4>
            <div class="tech-tags">
              <el-tag type="primary">Vue 3</el-tag>
              <el-tag type="success">Element Plus</el-tag>
              <el-tag type="info">Python Flask</el-tag>
              <el-tag type="warning">Vite</el-tag>
            </div>
          </div>
          <div class="contact-info">
            <p>👨‍💻 开发者：morning</p>
            <p>📧 联系方式：<a href="mailto:gcg@example.com">hpu_gcg@163.com</a></p>
            <p>🔗 项目地址：<a href="https://github.com/gao1021968831/tools-web" target="_blank">GitHub 仓库</a></p>
          </div>
        </div>
      </div>
    </el-dialog>
  </el-container>
</template>

<script>
import { ref } from 'vue'
import { Monitor, Collection, Switch, InfoFilled, Operation, Location, Connection } from '@element-plus/icons-vue'

export default {
  name: 'App',
  components: {
    Monitor,
    Collection,
    Switch,
    InfoFilled,
    Operation,
    Location,
    Connection
  },
  setup() {
    const showAboutDialog = ref(false)
    const showAbout = () => {
      showAboutDialog.value = true
    }
    return {
      showAboutDialog,
      showAbout
    }
  }
}
</script>

<style>
:root {
  --primary-gradient: linear-gradient(135deg, #24243e 0%, #302b63 50%, #0f0c29 100%);
  --secondary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  --hover-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
  --transition-cubic: cubic-bezier(0.4, 0, 0.2, 1);
}

body {
  margin: 0;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  min-height: 100vh;
}

.app-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  position: relative;
}

.app-container::before {
  content: '';
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(circle at 20% 50%, rgba(120, 119, 198, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 206, 84, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 40% 80%, rgba(120, 158, 255, 0.1) 0%, transparent 50%);
  pointer-events: none;
  z-index: -1;
}

.app-header {
  padding: 0;
  background: var(--primary-gradient);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  height: 100%;
  padding: 0 20px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #fff;
  font-weight: bold;
  transition: all 0.3s ease;
}

.logo:hover {
  transform: translateY(-1px);
}

.logo-icon {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  transition: all 0.3s ease;
}

.logo-icon:hover {
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
  transform: scale(1.05);
}

.logo-icon svg {
  width: 18px;
  height: 18px;
  color: white;
}

.logo-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.logo-main {
  font-size: 1.4rem;
  font-weight: 700;
  background: linear-gradient(135deg, #fff 0%, #e3f2fd 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.5px;
}

.logo-sub {
  font-size: 0.75rem;
  opacity: 0.9;
  font-weight: 400;
  margin-top: -2px;
}

.nav-menu {
  border: none !important;
  flex: 1;
  display: flex !important;
}

.el-menu--horizontal {
  border-bottom: none !important;
}

.el-menu--horizontal > .el-menu-item {
  height: 60px;
  line-height: 60px;
  border: none !important;
  padding: 0 16px !important;
  margin: 0 4px;
  border-radius: 8px;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.el-menu--horizontal > .el-menu-item:hover {
  background: rgba(255, 255, 255, 0.1) !important;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.el-menu--horizontal > .el-menu-item.is-active {
  background: linear-gradient(135deg, rgba(64, 158, 255, 0.2), rgba(64, 158, 255, 0.1)) !important;
  color: #409EFF !important;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.3);
}

.el-menu--horizontal > .el-menu-item.is-active::before {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 30px;
  height: 3px;
  background: linear-gradient(90deg, #409EFF, #67C23A);
  border-radius: 2px;
}

.el-menu-item {
  flex-shrink: 0 !important;
  white-space: nowrap !important;
  font-weight: 500;
  letter-spacing: 0.5px;
}

.el-menu-item .el-icon {
  margin-right: 8px;
  font-size: 1.3em;
  transition: all 0.3s ease;
}

.el-menu-item:hover .el-icon {
  transform: scale(1.1);
}

.app-main {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.app-footer {
  background-color: #fff;
  border-top: 1px solid #e4e7ed;
  display: flex;
  justify-content: center;
  align-items: center;
  box-shadow: 0 -2px 4px rgba(0, 0, 0, 0.03);
}

.footer {
  text-align: center;
  color: #606266;
  font-size: 14px;
}

.footer p {
  margin: 5px 0;
}

/* 卡片样式 */
.el-card {
  border-radius: 8px;
  border: none;
  box-shadow: var(--card-shadow) !important;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.el-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px -2px rgba(0, 0, 0, 0.15) !important;
}

/* 按钮样式 */
.el-button {
  border-radius: 6px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.el-button--primary {
  background: var(--primary-gradient);
  border: none;
}

.el-button--primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

/* 输入框样式 */
.el-input__inner {
  border-radius: 6px;
}

/* 页面切换动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 关于按钮样式 */
.about-btn {
  color: #fff !important;
  font-size: 14px !important;
  margin-left: auto !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
  background: rgba(255, 255, 255, 0.1) !important;
  backdrop-filter: blur(10px);
  border-radius: 20px !important;
  padding: 8px 16px !important;
  display: flex !important;
  align-items: center !important;
  transition: all 0.3s ease !important;
  font-weight: 500;
  letter-spacing: 0.5px;
}

.about-btn:hover {
  background: rgba(255, 255, 255, 0.2) !important;
  border-color: rgba(255, 255, 255, 0.4) !important;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.about-btn:active {
  transform: translateY(0);
}

.about-btn .el-icon {
  margin-right: 6px;
  font-size: 1.1em;
  transition: all 0.3s ease;
}

.about-btn:hover .el-icon {
  transform: rotate(360deg);
}

/* 关于对话框样式优化 */
.about-dialog {
  border-radius: 16px;
  overflow: hidden;
}

.about-dialog .el-dialog__header {
  margin: 0;
  padding: 0;
  border: none;
}

.about-dialog .el-dialog__title {
  display: none;
}

.about-dialog .el-dialog__body {
  padding: 0;
  max-height: 80vh;
  overflow-y: auto;
}

.about-content {
  text-align: center;
}

/* 关于页面头部 */
.about-header {
  background: var(--primary-gradient);
  color: white;
  padding: 30px;
  margin-bottom: 0;
}

.about-header .logo-icon {
  color: white;
  margin-bottom: 15px;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}

.about-header h2 {
  margin: 10px 0;
  font-size: 28px;
  color: white;
  font-weight: 700;
  text-shadow: 0 2px 4px rgba(0,0,0,0.2);
}

.about-header .version {
  display: inline-block;
  background: rgba(255,255,255,0.2);
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  margin: 10px 0;
  backdrop-filter: blur(10px);
}

.about-header .desc {
  font-size: 16px;
  opacity: 0.9;
  margin: 15px 0 0;
  line-height: 1.5;
}

/* 关于页面主体 */
.about-body {
  padding: 30px;
}

.about-body h3 {
  font-size: 20px;
  color: #303133;
  margin-bottom: 25px;
  font-weight: 600;
  text-align: left;
}

/* 功能网格 */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
  margin: 25px 0;
}

.feature-card {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.feature-card:hover {
  transform: translateY(-5px);
  background: white;
  border-color: var(--el-color-primary);
  box-shadow: 0 8px 25px rgba(0,0,0,0.1);
}

.feature-card .el-icon {
  font-size: 32px;
  color: var(--el-color-primary);
  margin-bottom: 12px;
}

.feature-card span {
  display: block;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.feature-card p {
  font-size: 13px;
  color: #666;
  margin: 0;
  line-height: 1.4;
}

/* 更新日志 */
.changelog {
  padding: 0 30px 30px;
  text-align: left;
}

.changelog h3 {
  font-size: 20px;
  color: #303133;
  margin-bottom: 25px;
  font-weight: 600;
}

.update-timeline {
  position: relative;
}

.update-timeline::before {
  content: '';
  position: absolute;
  left: 20px;
  top: 0;
  bottom: 0;
  width: 2px;
  background: linear-gradient(to bottom, var(--el-color-primary), #e4e7ed);
}

.update-item {
  position: relative;
  margin-bottom: 25px;
  padding-left: 60px;
}

.update-item::before {
  content: '';
  position: absolute;
  left: 11px;
  top: 8px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: white;
  border: 3px solid var(--el-color-primary);
  z-index: 1;
}

.update-item.current::before {
  background: var(--el-color-primary);
  box-shadow: 0 0 0 4px rgba(64, 158, 255, 0.2);
}

.version-badge {
  display: inline-block;
  background: var(--el-color-primary);
  color: white;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 8px;
}

.update-item.current .version-badge {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.update-content h4 {
  font-size: 16px;
  color: #303133;
  margin: 8px 0 12px;
  font-weight: 600;
}

.update-content ul {
  margin: 0;
  padding-left: 0;
  list-style: none;
}

.update-content li {
  margin: 6px 0;
  padding-left: 20px;
  position: relative;
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}

.update-content li::before {
  content: '•';
  position: absolute;
  left: 0;
  color: var(--el-color-primary);
  font-weight: bold;
}

/* 页脚信息 */
.about-footer {
  background: #f8f9fa;
  padding: 25px 30px;
  margin-top: 0;
  border-top: 1px solid #ebeef5;
}

.tech-stack {
  margin-bottom: 20px;
}

.tech-stack h4 {
  font-size: 16px;
  color: #303133;
  margin-bottom: 15px;
  font-weight: 600;
  text-align: left;
}

.tech-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: center;
}

.contact-info {
  text-align: center;
}

.contact-info p {
  margin: 8px 0;
  color: #606266;
  font-size: 14px;
}

.contact-info a {
  color: var(--el-color-primary);
  text-decoration: none;
}

.contact-info a:hover {
  text-decoration: underline;
}

/* 动画效果 */
.el-dialog__wrapper {
  transition: all 0.3s ease-out;
}

.el-dialog {
  transform: scale(0.9);
  transition: all 0.3s ease-out;
}

.el-dialog__wrapper.dialog-fade-enter-active .el-dialog,
.el-dialog__wrapper.dialog-fade-leave-active .el-dialog {
  transform: scale(1);
}

/* 移动端底部导航 */
.mobile-footer {
  display: none !important;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 70px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-top: 1px solid rgba(235, 238, 245, 0.6);
  justify-content: space-around;
  align-items: center;
  z-index: 1000;
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.08);
  padding: 0 10px;
}

.mobile-nav {
  display: flex;
  justify-content: space-around;
  align-items: center;
  height: 100%;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 12px;
  color: #909399;
  font-size: 11px;
  text-decoration: none;
  transition: all 0.3s ease;
  min-width: 50px;
  border-radius: 12px;
  position: relative;
  font-weight: 500;
}

.nav-item:hover {
  background: rgba(64, 158, 255, 0.1);
  color: #409EFF;
  transform: translateY(-2px);
}

.nav-item .el-icon {
  font-size: 22px;
  margin-bottom: 4px;
  transition: all 0.3s ease;
}

.nav-item:hover .el-icon {
  transform: scale(1.1);
}

.nav-item.active {
  color: #409EFF;
  background: linear-gradient(135deg, rgba(64, 158, 255, 0.15), rgba(64, 158, 255, 0.08));
}

.nav-item.active::before {
  content: '';
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 20px;
  height: 3px;
  background: linear-gradient(90deg, #409EFF, #67C23A);
  border-radius: 0 0 2px 2px;
}

.nav-item.active .el-icon {
  transform: scale(1.1);
}

/* 深色模式适配 */
@media (prefers-color-scheme: dark) {
  .mobile-footer {
    background: #1d1e1f;
    box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.2);
  }

  .nav-item {
    color: #a8abb2;
  }
}

@media screen and (max-width: 768px) {
  .header-content {
    padding: 0 10px;
  }

  .logo {
    gap: 8px;
    margin-right: 1rem;
  }

  .logo-icon {
    width: 28px;
    height: 28px;
  }

  .logo-icon svg {
    width: 16px;
    height: 16px;
  }

  .logo-main {
    font-size: 1.2rem;
  }

  .logo-sub {
    font-size: 0.7rem;
  }

  .nav-menu {
    display: none !important;
  }

  .about-btn {
    display: none !important;
  }

  .mobile-footer {
    display: flex !important;
  }

  /* 为底部导航腾出空间 */
  .app-main {
    padding-bottom: 60px;
  }

  /* 调整对话框样式 */
  .about-dialog {
    width: 95% !important;
    margin: 0 auto;
  }

  .about-header {
    padding: 25px 20px;
  }

  .about-header h2 {
    font-size: 24px;
  }

  .about-body {
    padding: 20px;
  }

  .feature-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .feature-card {
    padding: 15px;
  }

  .changelog {
    padding: 0 20px 20px;
  }

  .update-timeline::before {
    left: 15px;
  }

  .update-item {
    padding-left: 45px;
  }

  .update-item::before {
    left: 6px;
    width: 16px;
    height: 16px;
  }

  .about-footer {
    padding: 20px;
  }

  .tech-tags {
    justify-content: flex-start;
  }
}

.update-list {
  margin: 10px 0;
}

.update-item {
  margin-bottom: 15px;
}

.version-tag {
  font-weight: bold;
  color: var(--el-color-primary);
  margin-bottom: 5px;
}

.update-item ul {
  margin: 0;
  padding-left: 20px;
}

.update-item li {
  margin: 3px 0;
}
</style> 