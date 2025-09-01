<template>
  <div class="page-container">
    <el-tabs v-model="activeTab" type="border-card">
      <!-- 网段计算 -->
      <el-tab-pane label="网段计算" name="calc">
        <el-form :model="form" @submit.prevent="calculate" class="page-form">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="IP地址" required>
                <el-input 
                  v-model="form.ip" 
                  placeholder="例如: 192.168.1.100"
                  @keyup.enter="calculate"
                  clearable>
                  <template #prefix>
                    <el-icon><Location /></el-icon>
                  </template>
                </el-input>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="子网掩码" required>
                <el-input 
                  v-model="form.mask" 
                  placeholder="例如: 255.255.255.0 或 24"
                  @keyup.enter="calculate"
                  clearable>
                  <template #prefix>
                    <el-icon><Grid /></el-icon>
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
                <span>网段信息</span>
                <el-tag :type="result.is_private ? 'success' : 'warning'" size="small">
                  {{ result.is_private ? '私有网段' : '公有网段' }}
                </el-tag>
              </div>
            </template>
            
            <el-row :gutter="20">
              <el-col :span="12">
                <div class="info-item">
                  <label>网络地址</label>
                  <div class="info-value network-addr">{{ result.network_address }}</div>
                </div>
                <div class="info-item">
                  <label>广播地址</label>
                  <div class="info-value broadcast-addr">{{ result.broadcast_address }}</div>
                </div>
                <div class="info-item">
                  <label>子网掩码</label>
                  <div class="info-value">{{ result.netmask }}</div>
                </div>
                <div class="info-item">
                  <label>CIDR表示</label>
                  <div class="info-value">{{ result.network_cidr }}</div>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="info-item">
                  <label>总IP数量</label>
                  <div class="info-value highlight">{{ result.total_ips.toLocaleString() }}</div>
                </div>
                <div class="info-item">
                  <label>可用IP数量</label>
                  <div class="info-value highlight">{{ result.usable_ips.toLocaleString() }}</div>
                </div>
                <div class="info-item">
                  <label>可用IP范围</label>
                  <div class="info-value ip-range">
                    {{ result.first_usable }} ~ {{ result.last_usable }}
                  </div>
                </div>
                <div class="info-item">
                  <label>主机掩码</label>
                  <div class="info-value">{{ result.hostmask }}</div>
                </div>
              </el-col>
            </el-row>
          </el-card>
        </div>
      </el-tab-pane>

      <!-- 子网划分 -->
      <el-tab-pane label="子网划分" name="divide">
        <el-form :model="divideForm" @submit.prevent="divideNetwork" class="page-form">
          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item label="主网段" required>
                <el-input 
                  v-model="divideForm.network" 
                  placeholder="例如: 192.168.1.0/24"
                  @keyup.enter="divideNetwork"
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
              <el-form-item label="划分方式">
                <el-radio-group v-model="divideForm.type">
                  <el-radio value="count">按子网数量</el-radio>
                  <el-radio value="hosts">按主机数量</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item :label="divideForm.type === 'count' ? '子网数量' : '每子网主机数'">
                <el-input-number 
                  v-model="divideForm.value" 
                  :min="1" 
                  :max="divideForm.type === 'count' ? 1024 : 65534"
                  placeholder="请输入数量"
                  style="width: 100%">
                </el-input-number>
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-form-item class="button-group">
            <el-button type="primary" @click="divideNetwork" :loading="divideLoading">
              <el-icon><Operation /></el-icon>
              划分子网
            </el-button>
            <el-button @click="clearDivideForm">
              <el-icon><Refresh /></el-icon>
              清空
            </el-button>
          </el-form-item>
        </el-form>

        <div v-if="divideResult && divideResult.length > 0" class="result-section">
          <el-card class="result-card">
            <template #header>
              <div class="result-header">
                <el-icon><Grid /></el-icon>
                <span>子网划分结果 ({{ divideResult.length }}个子网)</span>
              </div>
            </template>
            
            <el-table :data="divideResult" stripe border>
              <el-table-column prop="subnet" label="子网" width="160" />
              <el-table-column prop="netmask" label="子网掩码" width="140" />
              <el-table-column prop="network" label="网络地址" width="140" />
              <el-table-column prop="broadcast" label="广播地址" width="140" />
              <el-table-column prop="hosts" label="可用主机数" width="100" align="center" />
              <el-table-column prop="range" label="可用IP范围" min-width="200" />
            </el-table>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script>
import { calculateNetwork, divideNetwork } from '../api/ip'
import { ElMessage } from 'element-plus'
import { Location, Grid, Tools, Refresh, InfoFilled, Connection, Operation } from '@element-plus/icons-vue'

export default {
  name: 'NetworkCalc',
  components: {
    Location,
    Grid,
    Tools,
    Refresh,
    InfoFilled,
    Connection,
    Operation
  },
  data() {
    return {
      activeTab: 'calc',
      form: {
        ip: '',
        mask: ''
      },
      divideForm: {
        network: '',
        type: 'count',
        value: 2
      },
      result: null,
      divideResult: null,
      loading: false,
      divideLoading: false
    }
  },
  methods: {
    async calculate() {
      if (!this.form.ip || !this.form.mask) {
        ElMessage.warning('请输入IP地址和掩码')
        return
      }

      this.loading = true
      try {
        const res = await calculateNetwork(this.form)
        this.result = res.data
        ElMessage.success('网段计算完成')
      } catch (error) {
        // 错误已在请求拦截器中处理
      } finally {
        this.loading = false
      }
    },
    
    async divideNetwork() {
      if (!this.divideForm.network || !this.divideForm.value) {
        ElMessage.warning('请输入完整的划分参数')
        return
      }

      this.divideLoading = true
      try {
        const res = await divideNetwork(this.divideForm)
        this.divideResult = res.data
        ElMessage.success(`成功划分出 ${res.data.length} 个子网`)
      } catch (error) {
        // 错误已在请求拦截器中处理
      } finally {
        this.divideLoading = false
      }
    },
    
    clearForm() {
      this.form.ip = ''
      this.form.mask = ''
      this.result = null
    },
    
    clearDivideForm() {
      this.divideForm.network = ''
      this.divideForm.type = 'count'
      this.divideForm.value = 2
      this.divideResult = null
    }
  }
}
</script>

<style scoped>
@import '../assets/styles/common.css';

/* 结果展示样式 */
.result-section {
  margin-top: 20px;
}

.result-card {
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.result-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.info-item {
  margin-bottom: 16px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 6px;
  border-left: 3px solid #409eff;
}

.info-item label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
  font-weight: 500;
}

.info-value {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.info-value.highlight {
  color: #409eff;
  font-size: 16px;
}

.info-value.network-addr {
  color: #67c23a;
}

.info-value.broadcast-addr {
  color: #e6a23c;
}

.info-value.ip-range {
  font-size: 12px;
  line-height: 1.4;
}

/* 按钮组样式 */
.button-group {
  margin-top: 20px;
}

.button-group :deep(.el-form-item__content) {
  display: flex;
  gap: 12px;
}

/* 表格样式优化 */
:deep(.el-table) {
  font-family: 'Consolas', 'Monaco', monospace;
}

:deep(.el-table th) {
  background-color: #f5f7fa;
  font-weight: 600;
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  :deep(.el-col) {
    margin-bottom: 0;
  }
  
  .info-item {
    margin-bottom: 12px;
    padding: 10px;
  }
  
  .info-value {
    font-size: 13px;
  }
  
  .info-value.highlight {
    font-size: 15px;
  }
  
  .button-group :deep(.el-form-item__content) {
    flex-direction: column;
    gap: 8px;
  }
  
  .button-group .el-button {
    width: 100%;
  }
  
  :deep(.el-table) {
    font-size: 12px;
  }
  
  :deep(.el-tabs__content) {
    padding: 10px;
  }
}
</style>