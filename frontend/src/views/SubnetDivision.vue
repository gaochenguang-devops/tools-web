<template>
  <div class="subnet-division-page">
    <div class="page-header">
      <h2>
        <el-icon><Operation /></el-icon>
        子网划分工具
      </h2>
      <p class="page-description">支持IPv4和IPv6网络的子网划分，提供多种划分方式和高效分页加载</p>
    </div>

    <el-form :model="form" @submit.prevent="handleSubmit" class="page-form">
      <el-row :gutter="20">
        <el-col :span="24">
          <el-form-item label="主网段 (CIDR格式)" required>
            <el-input 
              v-model="form.network" 
              placeholder="例如: 192.168.1.0/24 或 2001:db8::/32"
              @keyup.enter="handleSubmit"
              clearable>
              <template #prefix>
                <el-icon><Connection /></el-icon>
              </template>
            </el-input>
          </el-form-item>
        </el-col>
      </el-row>
      
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="划分方式" required>
            <el-select v-model="form.type" style="width: 100%" @change="handleTypeChange">
              <el-option label="按子网数量" value="count">
                <div class="option-content">
                  <span>按子网数量</span>
                  <small>指定要划分的子网数量</small>
                </div>
              </el-option>
              <el-option label="按主机数量" value="hosts">
                <div class="option-content">
                  <span>按主机数量</span>
                  <small>指定每个子网的主机数量</small>
                </div>
              </el-option>
              <el-option label="按前缀长度" value="prefix">
                <div class="option-content">
                  <span>按前缀长度</span>
                  <small>指定新的子网前缀长度</small>
                </div>
              </el-option>
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item :label="getValueLabel()" required>
            <el-input-number 
              v-model="form.value" 
              :min="getMinValue()" 
              :max="getMaxValue()"
              :placeholder="getPlaceholderText()"
              style="width: 100%">
            </el-input-number>
          </el-form-item>
        </el-col>
      </el-row>
      
      <el-form-item class="button-group">
        <el-button type="primary" @click="handleSubmit" :loading="loading">
          <el-icon><Operation /></el-icon>
          划分子网
        </el-button>
        <el-button @click="clearForm">
          <el-icon><Refresh /></el-icon>
          清空
        </el-button>
      </el-form-item>
    </el-form>

    <!-- 结果展示区域 -->
    <div v-if="subnets.length > 0" class="result-section">
      <el-card class="result-card">
        <template #header>
          <div class="result-header">
            <el-icon><Grid /></el-icon>
            <span v-if="pagination">
              子网划分结果 (显示 {{ subnets.length.toLocaleString() }} / {{ pagination.total_subnets.toLocaleString() }} 个子网)
            </span>
            <span v-else>
              子网划分结果 ({{ subnets.length }}个子网)
            </span>
            <div class="header-actions">
              <el-button size="small" type="success" plain @click="copyAllSubnets">
                <el-icon><CopyDocument /></el-icon>
                复制当前页
              </el-button>
              <el-button size="small" type="primary" plain @click="exportAsCSV">
                <el-icon><Download /></el-icon>
                导出CSV
              </el-button>
            </div>
          </div>
        </template>
        
        <el-table :data="subnets" stripe border style="width: 100%">
          <el-table-column prop="subnet" label="子网" min-width="200" show-overflow-tooltip>
            <template #default="scope">
              <div class="subnet-cell">{{ scope.row.subnet }}</div>
            </template>
          </el-table-column>
          <el-table-column prop="network" label="网络地址" min-width="180" show-overflow-tooltip>
            <template #default="scope">
              <div class="ip-cell">{{ scope.row.network }}</div>
            </template>
          </el-table-column>
          <el-table-column prop="broadcast" label="广播地址" min-width="180" show-overflow-tooltip>
            <template #default="scope">
              <div class="ip-cell">{{ scope.row.broadcast }}</div>
            </template>
          </el-table-column>
          <el-table-column prop="hosts" label="主机数量" width="120" align="center">
            <template #default="scope">
              <el-tag type="info" size="small">{{ scope.row.hosts?.toLocaleString() || '0' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="range" label="地址范围" min-width="300" show-overflow-tooltip>
            <template #default="scope">
              <div class="range-cell">{{ scope.row.range }}</div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120" align="center" fixed="right">
            <template #default="scope">
              <el-button size="small" type="primary" plain @click="copySubnet(scope.row.subnet)">
                <el-icon><CopyDocument /></el-icon>
                复制
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <!-- 分页信息和加载更多 -->
        <div v-if="pagination" class="pagination-info">
          <div class="pagination-stats">
            <el-tag type="info" size="small">
              第 {{ pagination.start_index }} - {{ pagination.end_index }} 项，共 {{ pagination.total_subnets.toLocaleString() }} 项
            </el-tag>
            <el-tag v-if="pagination.total_pages > 1" type="warning" size="small">
              第 {{ pagination.current_page }} / {{ pagination.total_pages }} 页
            </el-tag>
          </div>
          
          <div v-if="pagination.has_next" class="load-more-section">
            <el-button 
              type="primary" 
              plain 
              @click="loadMoreSubnets" 
              :loading="loadingMore"
              size="small"
            >
              <el-icon><ArrowDown /></el-icon>
              加载更多 ({{ Math.min(pageSize, pagination.total_subnets - subnets.length).toLocaleString() }} 项)
            </el-button>
          </div>
          
          <div v-if="pagination.total_subnets > 10000" class="performance-warning">
            <el-alert
              title="性能提示"
              type="warning"
              :closable="false"
              show-icon
            >
              <template #default>
                子网数量较大，建议分批加载。如需查看所有结果，请使用"复制当前页"功能逐页导出。
              </template>
            </el-alert>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script>
import { divideNetwork } from '../api/ip'
import { ElMessage } from 'element-plus'
import { Grid, Refresh, Connection, Operation, CopyDocument, ArrowDown, Download } from '@element-plus/icons-vue'

export default {
  name: 'SubnetDivision',
  components: {
    Grid,
    Refresh,
    Connection,
    Operation,
    CopyDocument,
    ArrowDown,
    Download
  },
  data() {
    return {
      form: {
        network: '',
        type: 'count',
        value: 2
      },
      subnets: [],
      pagination: null,
      currentPage: 1,
      pageSize: 1000,
      loading: false,
      loadingMore: false
    }
  },
  methods: {
    // 处理表单提交
    async handleSubmit() {
      if (!this.validateForm()) return
      
      this.resetPagination()
      await this.fetchSubnets()
    },
    
    // 表单验证
    validateForm() {
      if (!this.form.network || !this.form.value) {
        ElMessage.warning('请输入完整的划分参数')
        return false
      }
      
      if (!this.form.network.includes('/')) {
        ElMessage.warning('请输入CIDR格式的网络地址，例如: 192.168.1.0/24')
        return false
      }
      
      // 按前缀长度划分时的额外验证
      if (this.form.type === 'prefix') {
        const currentPrefix = this.getCurrentNetworkPrefix()
        if (currentPrefix && this.form.value <= currentPrefix) {
          ElMessage.warning(`新前缀长度必须大于当前网段的前缀长度 /${currentPrefix}`)
          return false
        }
      }
      
      return true
    },
    
    // 获取子网数据
    async fetchSubnets(isLoadMore = false) {
      const loadingKey = isLoadMore ? 'loadingMore' : 'loading'
      this[loadingKey] = true
      
      try {
        const requestData = {
          ...this.form,
          page: this.currentPage,
          page_size: this.pageSize
        }
        
        const res = await divideNetwork(requestData)
        
        if (isLoadMore) {
          this.subnets = [...this.subnets, ...res.data.subnets]
        } else {
          this.subnets = res.data.subnets
          ElMessage.success(`成功划分出 ${res.data.pagination.total_subnets.toLocaleString()} 个子网`)
        }
        
        this.pagination = res.data.pagination
        
      } catch (error) {
        if (isLoadMore) {
          this.currentPage--
        }
        // 错误已在请求拦截器中处理
      } finally {
        this[loadingKey] = false
      }
    },
    
    // 加载更多子网
    async loadMoreSubnets() {
      if (!this.pagination?.has_next) {
        ElMessage.warning('没有更多数据可加载')
        return
      }
      
      this.currentPage++
      await this.fetchSubnets(true)
    },
    
    // 重置分页状态
    resetPagination() {
      this.currentPage = 1
      this.subnets = []
      this.pagination = null
    },
    
    // 处理划分方式变化
    handleTypeChange() {
      this.resetPagination()
    },
    
    // 清空表单
    clearForm() {
      this.form.network = ''
      this.form.type = 'count'
      this.form.value = 2
      this.resetPagination()
    },
    
    // 获取当前网络前缀长度
    getCurrentNetworkPrefix() {
      if (!this.form.network) return null
      const parts = this.form.network.split('/')
      return parts.length === 2 ? parseInt(parts[1]) : null
    },
    
    // 获取数值标签
    getValueLabel() {
      const labels = {
        count: '子网数量',
        hosts: '每个子网主机数',
        prefix: '新前缀长度'
      }
      return labels[this.form.type] || '数值'
    },
    
    // 获取最小值
    getMinValue() {
      const mins = {
        count: 2,
        hosts: 1,
        prefix: 1
      }
      return mins[this.form.type] || 1
    },
    
    // 获取最大值
    getMaxValue() {
      const maxs = {
        count: 1000000,
        hosts: 4294967294,
        prefix: 128
      }
      return maxs[this.form.type] || 1000000
    },
    
    // 获取占位符文本
    getPlaceholderText() {
      const placeholders = {
        count: '要划分的子网数量',
        hosts: '每个子网的主机数量',
        prefix: '新的前缀长度'
      }
      return placeholders[this.form.type] || '请输入数值'
    },
    
    // 复制单个子网
    async copySubnet(subnet) {
      try {
        await navigator.clipboard.writeText(subnet)
        ElMessage.success(`已复制子网: ${subnet}`)
      } catch (error) {
        ElMessage.error('复制失败，请手动选择复制')
      }
    },
    
    // 复制所有当前页子网
    async copyAllSubnets() {
      if (!this.subnets.length) {
        ElMessage.warning('没有可复制的数据')
        return
      }
      
      try {
        const text = this.subnets.map(item => 
          `${item.subnet}\t${item.network}\t${item.broadcast}\t${item.hosts}\t${item.range}`
        ).join('\n')
        
        const header = '子网\t网络地址\t广播地址\t主机数量\t地址范围'
        const fullText = header + '\n' + text
        
        await navigator.clipboard.writeText(fullText)
        ElMessage.success(`已复制 ${this.subnets.length} 个子网信息到剪贴板`)
      } catch (error) {
        ElMessage.error('复制失败，请手动选择复制')
      }
    },
    
    // 导出为CSV格式
    exportAsCSV() {
      if (!this.subnets.length) {
        ElMessage.warning('没有可导出的数据')
        return
      }
      
      const headers = ['子网', '网络地址', '广播地址', '主机数量', '地址范围']
      const csvContent = [
        headers.join(','),
        ...this.subnets.map(item => [
          `"${item.subnet}"`,
          `"${item.network}"`,
          `"${item.broadcast || 'N/A'}"`,
          item.hosts,
          `"${item.range}"`
        ].join(','))
      ].join('\n')
      
      // 添加BOM以支持中文
      const BOM = '\uFEFF'
      const content = BOM + csvContent
      
      const blob = new Blob([content], { type: 'text/csv' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'subnet-division.csv'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      
      ElMessage.success(`已导出 ${this.subnets.length} 个子网为CSV格式`)
    }
  }
}
</script>

<style scoped>
.subnet-division-page {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
  text-align: center;
}

.page-header h2 {
  color: #303133;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.page-description {
  color: #606266;
  font-size: 14px;
  margin: 0;
}

.page-form {
  background: #fff;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.button-group {
  text-align: center;
  margin-top: 20px;
}

.button-group .el-button {
  margin: 0 8px;
}

.option-content {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.option-content small {
  color: #909399;
  font-size: 12px;
}

.result-section {
  margin-top: 20px;
}

.result-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 600;
  color: #303133;
}

.result-header > span {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.subnet-cell, .ip-cell, .range-cell {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  word-break: break-all;
}

.pagination-info {
  margin-top: 16px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 6px;
}

.pagination-stats {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.load-more-section {
  text-align: center;
  margin-bottom: 12px;
}

.performance-warning {
  margin-top: 12px;
}

@media (max-width: 768px) {
  .subnet-division-page {
    padding: 12px;
  }
  
  .page-form {
    padding: 16px;
  }
  
  .result-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
  
  .header-actions {
    width: 100%;
    justify-content: flex-end;
  }
  
  .pagination-stats {
    justify-content: center;
  }
}
</style>
