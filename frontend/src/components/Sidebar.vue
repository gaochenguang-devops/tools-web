<template>
  <el-aside class="app-sidebar" width="240px">
    <div class="sidebar-header">
      <div class="logo">
        <!-- <div class="logo-icon">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
            <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
            <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
          </svg>
        </div> -->
        <div class="logo-text">
          <span class="logo-main">NetTools</span>
          <span class="logo-sub">网络工具集</span>
        </div>
      </div>
    </div>
    
    <div class="sidebar-content">
      <nav class="nav-menu">
        <!-- IP工具组 -->
        <div class="menu-group">
          <div class="menu-group-title">
            <el-icon><Monitor /></el-icon>
            <span>IP 工具</span>
          </div>
          <div class="menu-items">
            <router-link to="/network-calc" class="menu-item">
              <el-icon><Monitor /></el-icon>
              <span>网段计算</span>
            </router-link>
            <router-link to="/subnet-division" class="menu-item">
              <el-icon><Operation /></el-icon>
              <span>子网划分</span>
            </router-link>
            <router-link to="/ip-summary" class="menu-item">
              <el-icon><Collection /></el-icon>
              <span>IP汇总</span>
            </router-link>
            <router-link to="/ip-transform" class="menu-item">
              <el-icon><Switch /></el-icon>
              <span>IP转换</span>
            </router-link>
            <router-link to="/ip-location" class="menu-item">
              <el-icon><Location /></el-icon>
              <span>IP归属地</span>
            </router-link>
            <router-link to="/ip-contains" class="menu-item">
              <el-icon><Search /></el-icon>
              <span>IP包含计算器</span>
            </router-link>
          </div>
        </div>

        <!-- 网络工具组 -->
        <div class="menu-group">
          <div class="menu-group-title">
            <el-icon><Connection /></el-icon>
            <span>网络工具</span>
          </div>
          <div class="menu-items">
            <router-link to="/dns-query" class="menu-item">
              <el-icon><Connection /></el-icon>
              <span>DNS查询</span>
            </router-link>
            <router-link to="/network-test" class="menu-item">
              <el-icon><Monitor /></el-icon>
              <span>网络测试</span>
            </router-link>
          </div>
        </div>

        <!-- 开发工具组 -->
        <div class="menu-group">
          <div class="menu-group-title">
            <el-icon><Key /></el-icon>
            <span>开发工具</span>
          </div>
          <div class="menu-items">
            <router-link to="/encoding-tools" class="menu-item">
              <el-icon><Key /></el-icon>
              <span>编码工具</span>
            </router-link>
          </div>
        </div>

        <!-- 其他工具组 -->
        <div class="menu-group">
          <div class="menu-group-title">
            <el-icon><Connection /></el-icon>
            <span>其他工具</span>
          </div>
          <div class="menu-items">
            <router-link to="/loan-calc" class="menu-item">
              <el-icon><Connection /></el-icon>
              <span>房贷计算器</span>
            </router-link>
          </div>
        </div>
      </nav>
    </div>
  </el-aside>
</template>

<script setup>
import { Monitor, Collection, Switch, Operation, Location, Connection, Key, Search } from '@element-plus/icons-vue'
</script>

<style scoped>
/* 左侧导航栏样式 */
.app-sidebar {
  width: var(--sidebar-width);
  background: var(--sidebar-gradient);
  border-right: 1px solid rgba(226, 232, 240, 0.8);
  box-shadow: 
    4px 0 24px rgba(0, 0, 0, 0.04),
    0 0 0 1px rgba(255, 255, 255, 0.8);
  position: fixed;
  height: 100vh;
  z-index: 1000;
  overflow-y: auto;
  overflow-x: hidden;
  backdrop-filter: blur(20px);
}

.sidebar-header {
  padding: 20px 24px;
  border-bottom: none;
  background: var(--primary-gradient);
  position: relative;
  overflow: hidden;
}

.sidebar-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(circle at 30% 20%, rgba(255, 255, 255, 0.15) 0%, transparent 50%),
    radial-gradient(circle at 70% 80%, rgba(255, 255, 255, 0.1) 0%, transparent 50%);
  pointer-events: none;
}

.sidebar-header::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 20px;
  right: 20px;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent);
}

.sidebar-content {
  padding: 0;
  height: calc(100vh - 80px);
  display: flex;
  flex-direction: column;
  overflow-y: hidden;
}

/* 导航菜单样式 */
.nav-menu {
  flex: 1;
  padding: 24px 0 32px 0;
  animation: slideInLeft 0.6s ease-out;
  overflow-y: auto;
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.nav-menu::-webkit-scrollbar {
  display: none;
}

@keyframes slideInLeft {
  from {
    opacity: 0;
    transform: translateX(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.menu-group {
  margin-bottom: 28px;
  padding: 0 8px;
  position: relative;
}

.menu-group:last-child {
  margin-bottom: 0;
}

.menu-group:last-child::after {
  display: none;
}

.menu-group::after {
  content: '';
  position: absolute;
  bottom: -14px;
  left: 20px;
  right: 20px;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(148, 163, 184, 0.3), transparent);
}

.menu-group-title {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 22px;
  font-size: 11px;
  font-weight: 700;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  margin-bottom: 18px;
  background: rgba(100, 116, 139, 0.12);
  border-radius: 12px;
  margin: 0 12px 20px 12px;
  border-left: 4px solid #3b82f6;
}

.menu-group-title .el-icon {
  font-size: 15px;
  opacity: 0.8;
}

.menu-items {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 0 4px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 22px;
  background: rgba(255, 255, 255, 0.85);
  border-radius: 14px;
  margin: 0 12px 4px 12px;
  color: #475569;
  text-decoration: none;
  transition: background-color 0.2s ease, color 0.2s ease;
  font-size: 14px;
  font-weight: 500;
  border: 1px solid rgba(255, 255, 255, 0.6);
}



.menu-item:hover {
  background: rgba(59, 130, 246, 0.15);
  color: #3b82f6;
}

.menu-item.router-link-active {
  background: #3b82f6;
  color: white;
  font-weight: 600;
}

.menu-item .el-icon {
  font-size: 16px;
}

.menu-item:hover .el-icon {
  color: #3b82f6;
}

.menu-item.router-link-active .el-icon {
  color: white;
}

.logo {
  display: flex;
  align-items: center;
  gap: 16px;
  position: relative;
  z-index: 1;
}

.logo-icon {
  width: 40px;
  height: 40px;
  color: white;
}

.logo-icon svg {
  width: 100%;
  height: 100%;
}

.logo-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.logo-main {
  font-size: 20px;
  font-weight: 700;
  color: white;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.logo-sub {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.8);
  font-weight: 400;
}
</style>
