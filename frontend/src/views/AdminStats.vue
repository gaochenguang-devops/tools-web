<template>
  <div class="admin-stats-container">
    <!-- 密码验证弹窗 -->
    <el-dialog
      v-model="showPasswordDialog"
      title="管理员验证"
      width="400px"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
      :show-close="false"
    >
      <el-form @submit.prevent="verifyPassword">
        <el-form-item label="访问密码">
          <el-input
            v-model="password"
            type="password"
            placeholder="请输入管理密码"
            show-password
            autofocus
            @keyup.enter="verifyPassword"
          />
        </el-form-item>
        <el-form-item>
          <el-button 
            type="primary" 
            @click="verifyPassword" 
            :loading="verifying"
            style="width: 100%"
          >
            {{ verifying ? '验证中...' : '验证' }}
          </el-button>
        </el-form-item>
      </el-form>
      <div style="text-align: center; color: #999; font-size: 12px; margin-top: 10px">
        提示：请联系管理员获取访问密码
      </div>
    </el-dialog>

    <!-- 管理后台内容 -->
    <div v-if="isAuthenticated" class="admin-content">
      <div class="admin-header">
        <h2>📊 数据统计管理后台</h2>
        <el-button type="danger" size="small" @click="logout">退出</el-button>
      </div>

      <!-- 统计卡片 -->
      <el-row :gutter="20" class="stats-cards">
        <el-col :xs="24" :sm="12" :md="6">
          <el-card shadow="hover">
            <div class="stat-card">
              <div class="stat-icon" style="background: #409EFF">
                <el-icon :size="30"><DocumentCopy /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ summary.total_queries || 0 }}</div>
                <div class="stat-label">总查询次数</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card shadow="hover">
            <div class="stat-card">
              <div class="stat-icon" style="background: #67C23A">
                <el-icon :size="30"><Calendar /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ summary.today_queries || 0 }}</div>
                <div class="stat-label">今日查询</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card shadow="hover">
            <div class="stat-card">
              <div class="stat-icon" style="background: #E6A23C">
                <el-icon :size="30"><User /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ summary.unique_users || 0 }}</div>
                <div class="stat-label">独立用户</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card shadow="hover">
            <div class="stat-card">
              <div class="stat-icon" style="background: #F56C6C">
                <el-icon :size="30"><TrendCharts /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ summary.success_rate || 0 }}%</div>
                <div class="stat-label">成功率</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 标签页 -->
      <el-tabs v-model="activeTab" class="admin-tabs">
        <!-- 查询历史 -->
        <el-tab-pane label="查询历史" name="history">
          <div class="tab-header">
            <el-space>
              <el-select v-model="historyFilter.type" placeholder="查询类型" clearable @change="loadHistory">
                <el-option label="全部" value="" />
                <el-option label="Ping测试" value="ping" />
                <el-option label="端口扫描" value="port_scan" />
                <el-option label="DNS查询" value="dns_query" />
                <el-option label="路由追踪" value="traceroute" />
                <el-option label="网络计算" value="network_calc" />
                <el-option label="子网划分" value="subnet_division" />
              </el-select>
              <el-button type="primary" @click="loadHistory">刷新</el-button>
            </el-space>
          </div>

          <el-table :data="historyData" stripe border style="margin-top: 20px" v-loading="loading">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="query_type" label="查询类型" width="150">
              <template #default="{ row }">
                <el-tag>{{ formatQueryType(row.query_type) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'success' ? 'success' : 'danger'">
                  {{ row.status === 'success' ? '成功' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="ip_address" label="客户端IP" width="150" />
            <el-table-column prop="execution_time" label="执行时间" width="120">
              <template #default="{ row }">
                {{ row.execution_time ? row.execution_time.toFixed(3) + 's' : '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="时间" width="180">
              <template #default="{ row }">
                {{ formatTime(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="query_data" label="查询参数" min-width="200">
              <template #default="{ row }">
                <el-text truncated style="max-width: 100%">{{ JSON.stringify(row.query_data) }}</el-text>
              </template>
            </el-table-column>
          </el-table>

          <el-pagination
            v-model:current-page="historyPagination.page"
            v-model:page-size="historyPagination.size"
            :page-sizes="[10, 20, 50, 100]"
            :total="historyPagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="loadHistory"
            @current-change="loadHistory"
            style="margin-top: 20px; justify-content: center"
          />
        </el-tab-pane>

        <!-- 统计数据 -->
        <el-tab-pane label="统计数据" name="statistics">
          <div class="tab-header">
            <el-space>
              <el-select v-model="statsDays" @change="loadStatistics">
                <el-option label="最近7天" :value="7" />
                <el-option label="最近30天" :value="30" />
                <el-option label="最近90天" :value="90" />
              </el-select>
              <el-button type="primary" @click="loadStatistics">刷新</el-button>
            </el-space>
          </div>

          <el-card style="margin-top: 20px">
            <template #header>
              <div style="display: flex; justify-content: space-between; align-items: center">
                <span>汇总数据</span>
                <el-tag>{{ statsDays }}天</el-tag>
              </div>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="总请求数">
                {{ statsData.summary?.total_requests || 0 }}
              </el-descriptions-item>
              <el-descriptions-item label="成功数">
                <el-text type="success">{{ statsData.summary?.total_success || 0 }}</el-text>
              </el-descriptions-item>
              <el-descriptions-item label="失败数">
                <el-text type="danger">{{ statsData.summary?.total_errors || 0 }}</el-text>
              </el-descriptions-item>
              <el-descriptions-item label="成功率">
                <el-text type="primary">{{ statsData.summary?.success_rate || 0 }}%</el-text>
              </el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-tab-pane>

        <!-- 热门查询 -->
        <el-tab-pane label="热门查询" name="popular">
          <div class="tab-header">
            <el-button type="primary" @click="loadPopular">刷新</el-button>
          </div>

          <el-table :data="popularData" stripe border style="margin-top: 20px" v-loading="loading">
            <el-table-column type="index" label="排名" width="80" />
            <el-table-column prop="query_type" label="查询类型" width="150">
              <template #default="{ row }">
                <el-tag>{{ formatQueryType(row.query_type) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="query_value" label="查询目标" min-width="200" />
            <el-table-column prop="query_count" label="查询次数" width="120" sortable>
              <template #default="{ row }">
                <el-tag type="warning">{{ row.query_count }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="last_queried_at" label="最后查询时间" width="180">
              <template #default="{ row }">
                {{ formatTime(row.last_queried_at) }}
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { DocumentCopy, Calendar, User, TrendCharts } from '@element-plus/icons-vue'
import { adminVerify, getHistory, getStatistics, getPopular, getSummary } from '../api/stats'

// 密码验证
const showPasswordDialog = ref(true)
const password = ref('')
const isAuthenticated = ref(false)
const verifying = ref(false)

const verifyPassword = async () => {
  if (!password.value) {
    ElMessage.warning('请输入密码')
    return
  }
  
  verifying.value = true
  try {
    const response = await adminVerify({ password: password.value })
    
    if (response.code === 0 && response.data.authenticated) {
      isAuthenticated.value = true
      showPasswordDialog.value = false
      sessionStorage.setItem('admin_auth', 'true')
      ElMessage.success('验证成功')
      loadData()
    } else {
      ElMessage.error(response.message || '密码错误')
      password.value = ''
    }
  } catch (error) {
    ElMessage.error('验证失败，请检查密码')
    password.value = ''
    console.error('验证错误:', error)
  } finally {
    verifying.value = false
  }
}

const logout = () => {
  isAuthenticated.value = false
  showPasswordDialog.value = true
  password.value = ''
  sessionStorage.removeItem('admin_auth')
  ElMessage.info('已退出')
}

// 数据加载
const activeTab = ref('history')
const loading = ref(false)
const summary = ref({})
const historyData = ref([])
const statsData = ref({})
const popularData = ref([])

const historyFilter = ref({
  type: ''
})

const historyPagination = ref({
  page: 1,
  size: 20,
  total: 0
})

const statsDays = ref(7)

// 加载概况
const loadSummary = async () => {
  try {
    const response = await getSummary()
    if (response.code === 0) {
      summary.value = response.data
    }
  } catch (error) {
    console.error('加载概况失败:', error)
  }
}

// 加载查询历史
const loadHistory = async () => {
  loading.value = true
  try {
    const params = {
      limit: historyPagination.value.size,
      offset: (historyPagination.value.page - 1) * historyPagination.value.size,
    }
    if (historyFilter.value.type) {
      params.type = historyFilter.value.type
    }
    
    const response = await getHistory(params)
    if (response.code === 0) {
      historyData.value = response.data.records
      historyPagination.value.total = response.data.total
    }
  } catch (error) {
    ElMessage.error('加载历史记录失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 加载统计数据
const loadStatistics = async () => {
  loading.value = true
  try {
    const response = await getStatistics({ days: statsDays.value })
    if (response.code === 0) {
      statsData.value = response.data
    }
  } catch (error) {
    ElMessage.error('加载统计数据失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 加载热门查询
const loadPopular = async () => {
  loading.value = true
  try {
    const response = await getPopular({ limit: 20 })
    if (response.code === 0) {
      popularData.value = response.data
    }
  } catch (error) {
    ElMessage.error('加载热门查询失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 加载所有数据
const loadData = () => {
  loadSummary()
  loadHistory()
  loadStatistics()
  loadPopular()
}

// 格式化查询类型
const formatQueryType = (type) => {
  const typeMap = {
    ping: 'Ping测试',
    port_scan: '端口扫描',
    dns_query: 'DNS查询',
    traceroute: '路由追踪',
    tcping: 'TCPing',
    network_calc: '网络计算',
    network_divide: '子网划分',
    ip_summary: 'IP汇总',
    ip_convert: 'IP转换',
    subnet_division: '子网划分',
    encoding: '编码转换',
    password_gen: '密码生成'
  }
  return typeMap[type] || type
}

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return '-'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN')
}

// 组件挂载
onMounted(() => {
  // 检查session中是否已认证
  if (sessionStorage.getItem('admin_auth') === 'true') {
    isAuthenticated.value = true
    showPasswordDialog.value = false
    loadData()
  }
})
</script>

<style scoped>
.admin-stats-container {
  min-height: 100vh;
  background: #f0f2f5;
  padding: 20px;
}

.admin-content {
  max-width: 1400px;
  margin: 0 auto;
}

.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.admin-header h2 {
  margin: 0;
  color: #303133;
}

.stats-cards {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.admin-tabs {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.tab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

@media (max-width: 768px) {
  .admin-stats-container {
    padding: 10px;
  }

  .admin-header {
    flex-direction: column;
    gap: 10px;
  }

  .stat-card {
    flex-direction: column;
    text-align: center;
  }
}
</style>
