<template>
  <!-- 移动端底部导航 -->
  <div class="mobile-footer">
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
      
      <router-link to="/encoding-tools" class="nav-item" custom v-slot="{ navigate, isActive }">
        <div class="nav-item" :class="{ active: isActive }" @click="navigate">
          <el-icon><Key /></el-icon>
          <span>编码工具</span>
        </div>
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { Monitor, Collection, Connection, Key } from '@element-plus/icons-vue'
</script>

<style scoped>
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
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  z-index: 1000;
}

.mobile-nav {
  display: flex;
  height: 100%;
  justify-content: space-around;
  align-items: center;
  padding: 0 10px;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 8px 12px;
  color: #666;
  font-size: 11px;
  text-decoration: none;
  transition: all 0.3s ease;
  min-width: 50px;
  border-radius: 12px;
  position: relative;
  font-weight: 500;
  cursor: pointer;
}

.nav-item .el-icon {
  font-size: 20px;
  margin-bottom: 4px;
  transition: all 0.3s ease;
}

.nav-item:hover {
  color: #409EFF;
  background: rgba(64, 158, 255, 0.1);
}

.nav-item.active {
  color: #409EFF;
  font-weight: 600;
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

@media screen and (max-width: 768px) {
  .mobile-footer {
    display: block !important;
  }
}
</style>
