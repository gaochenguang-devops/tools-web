<template>
  <div class="app-layout">
    <!-- 左侧导航栏 -->
    <Sidebar />
    
    <!-- 主内容容器 -->
    <div class="main-container">
      <!-- 主内容区域 -->
      <main class="app-main">
        <router-view />
      </main>

    </div>

    <!-- 移动端底部导航 -->
    <MobileNavigation />

  </div>
</template>

<script>
import Sidebar from './components/Sidebar.vue'
import MobileNavigation from './components/MobileNavigation.vue'

export default {
  name: 'App',
  components: {
    Sidebar,
    MobileNavigation
  }
}
</script>

<style>
:root {
  --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  --secondary-gradient: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
  --sidebar-gradient: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
  --card-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
  --hover-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
  --transition-cubic: cubic-bezier(0.4, 0, 0.2, 1);
  --sidebar-width: 240px;
}

body {
  margin: 0;
  padding: 0;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  min-height: 100vh;
}

.app-layout {
  display: flex;
  min-height: 100vh;
  background: transparent;
}

.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}


/* 主内容区域样式 */
.app-main {
  flex: 1;
  padding: 30px 40px;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  border-radius: 20px 0 0 0;
  margin: 20px 20px 0 0;
  box-shadow: 
    0 4px 20px rgba(0, 0, 0, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
  position: relative;
  overflow: hidden;
}

.app-main::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg, 
    transparent 0%, 
    rgba(99, 102, 241, 0.2) 50%, 
    transparent 100%);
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






@media screen and (max-width: 768px) {
  /* 隐藏左侧导航栏 */
  .app-layout .app-sidebar {
    display: none;
  }
  
  .main-container {
    margin-left: 0;
    padding-bottom: 70px;
    width: 100%;
  }
  
  .app-main {
    margin: 20px;
    border-radius: 20px;
    padding: 20px;
  }
}
</style> 