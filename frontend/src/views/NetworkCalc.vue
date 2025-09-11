<template>
  <div class="page-container">
    <div class="page-header">
      <h2>
        <el-icon><Tools /></el-icon>
        网络计算工具
      </h2>
      <p class="page-description">计算IP地址的网络信息，支持IPv4和IPv6地址</p>
    </div>

    <el-form :model="form" @submit.prevent="calculate" class="page-form">
      <el-row :gutter="20">
        <el-col :span="24">
          <el-form-item label="网络地址 (CIDR格式)" required>
            <el-input 
              v-model="form.network" 
              placeholder="例如: 192.168.201.1/24 或 240F:01FE:4021:0006::/64"
              @keyup.enter="calculate"
              clearable>
              <template #prefix>
                <el-icon><Location /></el-icon>
              </template>
            </el-input>
          </el-form-item>
        </el-col>
      </el-row>
      
      <el-form-item class="button-group">
        <el-button type="primary" @click="calculate" :loading="loading">
          <el-icon><Tools /></el-icon>
          计算网段
        </el-button>
        <el-button @click="clearForm">
          <el-icon><Refresh /></el-icon>
          清空
        </el-button>
      </el-form-item>
    </el-form>

    <div v-if="result" class="result-section">
      <el-card class="result-card">
        <template #header>
          <div class="result-header">
            <el-icon><InfoFilled /></el-icon>
            <span>网络计算结果</span>
            <div class="header-actions">
              <el-button size="small" type="success" plain @click="copyAllResults">
                <el-icon><CopyDocument /></el-icon>
                复制全部
              </el-button>
            </div>
          </div>
        </template>
        
        <el-row :gutter="20" class="result-grid">
          <el-col :span="12">
            <div class="result-item">
              <label>网络地址:</label>
              <div class="result-value">
                {{ result.network_address }}
                <el-button size="small" text @click="copyValue(result.network_address, '网络地址')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="result-item">
              <label>广播地址:</label>
              <div class="result-value">
                {{ result.broadcast_address }}
                <el-button size="small" text @click="copyValue(result.broadcast_address, '广播地址')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="result-item">
              <label>子网掩码:</label>
              <div class="result-value">
                {{ result.netmask }}
                <el-button size="small" text @click="copyValue(result.netmask, '子网掩码')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="result-item">
              <label>可用主机数:</label>
              <div class="result-value">
                {{ result.usable_ips?.toLocaleString() }}
                <el-button size="small" text @click="copyValue(result.usable_ips, '可用主机数')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="result-item">
              <label>第一个可用IP:</label>
              <div class="result-value">
                {{ result.first_usable }}
                <el-button size="small" text @click="copyValue(result.first_usable, '第一个可用IP')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="result-item">
              <label>最后一个可用IP:</label>
              <div class="result-value">
                {{ result.last_usable }}
                <el-button size="small" text @click="copyValue(result.last_usable, '最后一个可用IP')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="result-item">
              <label>CIDR表示法:</label>
              <div class="result-value">
                {{ result.network_cidr }}
                <el-button size="small" text @click="copyValue(result.network_cidr, 'CIDR表示法')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
          <el-col :span="12">
            <div class="result-item">
              <label>主机掩码:</label>
              <div class="result-value">
                {{ result.hostmask }}
                <el-button size="small" text @click="copyValue(result.hostmask, '主机掩码')" class="copy-btn">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </div>
            </div>
          </el-col>
        </el-row>
      </el-card>
    </div>
  </div>
</template>

<script>
import { calculateNetwork } from '../api/ip'
import { ElMessage } from 'element-plus'
import { Location, Grid, Tools, Refresh, InfoFilled, CopyDocument } from '@element-plus/icons-vue'

export default {
  name: 'NetworkCalc',
  components: {
    Location,
    Grid,
    Tools,
    Refresh,
    InfoFilled,
    CopyDocument
  },
  data() {
    return {
      form: {
        network: ''
      },
      result: null,
      loading: false
    }
  },
  methods: {
    async calculate() {
      if (!this.form.network) {
        ElMessage.warning('请输入网络地址')
        return
      }

      // 验证CIDR格式
      if (!this.form.network.includes('/')) {
        ElMessage.warning('请输入CIDR格式的网络地址，例如: 192.168.1.1/24')
        return
      }

      this.loading = true
      try {
        // 解析CIDR格式
        const [ip, mask] = this.form.network.split('/')
        const requestData = {
          ip: ip.trim(),
          mask: mask.trim()
        }
        
        const res = await calculateNetwork(requestData)
        this.result = res.data
        ElMessage.success('网段计算完成')
      } catch (error) {
        // 错误已在请求拦截器中处理
      } finally {
        this.loading = false
      }
    },
    
    clearForm() {
      this.form.network = ''
      this.result = null
    },
    
    async copyValue(value, label) {
      try {
        await navigator.clipboard.writeText(value.toString())
        ElMessage.success(`已复制${label}: ${value}`)
      } catch (error) {
        console.error('复制失败:', error)
        ElMessage.error('复制失败，请手动选择复制')
      }
    },
    
    async copyAllResults() {
      if (!this.result) {
        ElMessage.warning('没有可复制的数据')
        return
      }
      
      try {
        const text = [
          `网络地址: ${this.result.network_address}`,
          `广播地址: ${this.result.broadcast_address}`,
          `子网掩码: ${this.result.netmask}`,
          `可用主机数: ${this.result.usable_ips?.toLocaleString()}`,
          `第一个可用IP: ${this.result.first_usable}`,
          `最后一个可用IP: ${this.result.last_usable}`,
          `CIDR表示法: ${this.result.network_cidr}`,
          `主机掩码: ${this.result.hostmask}`
        ].join('\n')
        
        await navigator.clipboard.writeText(text)
        ElMessage.success('已复制所有网络计算结果到剪贴板')
      } catch (error) {
        console.error('复制失败:', error)
        ElMessage.error('复制失败，请手动选择复制')
      }
    }
  }
}
</script>

<style scoped>
.page-container {
  padding: 20px;
  max-width: 1200px;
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

.result-grid {
  padding: 16px 0;
}

.result-item {
  margin-bottom: 16px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 6px;
  border-left: 4px solid #409eff;
}

.result-item label {
  display: block;
  font-weight: 600;
  color: #606266;
  margin-bottom: 8px;
  font-size: 14px;
}

.result-value {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 14px;
  color: #303133;
  word-break: break-all;
}

.copy-btn {
  margin-left: 8px;
  opacity: 0.7;
  transition: opacity 0.2s;
}

.copy-btn:hover {
  opacity: 1;
}

@media (max-width: 768px) {
  .page-container {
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
  
  .result-value {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .copy-btn {
    margin-left: 0;
  }
}
</style>
