<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <h2 class="page-title">IP汇总</h2>
      </template>

      <el-form @submit.prevent="summarize" class="page-form">
        <el-form-item class="textarea-item">
          <el-input
            v-model="ipInput"
            type="textarea"
            :rows="8"
            placeholder="请输入IP地址列表，每行一个IP或IP段&#10;支持格式：&#10;- 单个IP：192.168.1.1&#10;- IP范围：192.168.1.1-192.168.1.10&#10;- CIDR网段：192.168.1.0/24"
            @keyup.ctrl.enter="summarize">
          </el-input>
        </el-form-item>

        <el-form-item class="button-group">
          <el-button type="primary" @click="summarize" :loading="loading">汇总</el-button>
          <el-button @click="clearInput">清空输入</el-button>
          <el-button type="success" @click="copyRangeResult" :disabled="!result.length">复制范围格式</el-button>
          <el-button type="info" @click="copyCidrResult" :disabled="!result.length">复制CIDR格式</el-button>
        </el-form-item>
      </el-form>

      <div v-if="result.length" class="result">
        <h3 class="result-title">汇总结果 (共 {{ result.length }} 个网段):</h3>
        
        <!-- 结果表格 -->
        <el-table :data="result" border style="width: 100%; margin-bottom: 20px;" size="default" :table-layout="'auto'">
          <el-table-column prop="range" label="IP范围" min-width="300" show-overflow-tooltip>
            <template #default="scope">
              <div class="ip-range-cell">
                <div class="ip-text-wrapper">
                  {{ scope.row.range }}
                </div>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="cidr" label="CIDR网段" min-width="280" show-overflow-tooltip>
            <template #default="scope">
              <div class="cidr-cell">
                <div class="ip-text-wrapper cidr-text">
                  {{ scope.row.cidr }}
                </div>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="count" label="IP数量" width="120" align="center">
            <template #default="scope">
              <el-tag type="info" size="default">{{ formatNumber(scope.row.count) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" align="center" fixed="right">
            <template #default="scope">
              <el-button-group>
                <el-button size="small" type="primary" plain @click="copyRow(scope.row, 'range')" :title="`复制范围: ${scope.row.range}`">
                  <el-icon><CopyDocument /></el-icon>
                  范围
                </el-button>
                <el-button size="small" type="success" plain @click="copyRow(scope.row, 'cidr')" :title="`复制CIDR: ${scope.row.cidr}`">
                  <el-icon><CopyDocument /></el-icon>
                  CIDR
                </el-button>
              </el-button-group>
            </template>
          </el-table-column>
        </el-table>

        <!-- 文本格式结果 -->
        <el-tabs v-model="activeTab" type="card">
          <el-tab-pane label="范围格式" name="range">
            <el-input
              v-model="rangeResultText"
              type="textarea"
              :rows="6"
              readonly
              placeholder="范围格式结果"
            ></el-input>
          </el-tab-pane>
          <el-tab-pane label="CIDR格式" name="cidr">
            <el-input
              v-model="cidrResultText"
              type="textarea"
              :rows="6"
              readonly
              placeholder="CIDR格式结果"
            ></el-input>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
  </div>
</template>

<script>
import { summarizeIps } from '../api/ip'
import { ElMessage } from 'element-plus'
import { CopyDocument } from '@element-plus/icons-vue'

export default {
  name: 'IpSummary',
  components: {
    CopyDocument
  },
  data() {
    return {
      ipInput: '',
      result: [],
      loading: false,
      activeTab: 'range'
    }
  },
  computed: {
    resultText() {
      return this.result.map(item => item.range).join('\n')
    },
    rangeResultText() {
      return this.result.map(item => item.range).join('\n')
    },
    cidrResultText() {
      return this.result.map(item => item.cidr).join('\n')
    }
  },
  mounted() {
    window.addEventListener('keydown', this.handleKeydown)
  },
  unmounted() {
    window.removeEventListener('keydown', this.handleKeydown)
  },
  methods: {
    async summarize() {
      if (!this.ipInput.trim()) {
        ElMessage.warning('请输入IP地址')
        return
      }

      const ipRanges = this.ipInput.split('\n').filter(ip => ip.trim())
      
      this.loading = true
      try {
        const res = await summarizeIps({ ipRanges })
        this.result = res.data
        ElMessage.success('汇总成功')
      } catch (error) {
        // 错误已在请求拦截器中处理
      } finally {
        this.loading = false
      }
    },
    clearInput() {
      this.ipInput = ''
      this.result = []
    },
    async copyRangeResult() {
      try {
        await navigator.clipboard.writeText(this.rangeResultText)
        ElMessage.success('复制范围格式成功')
      } catch (err) {
        this.fallbackCopy(this.rangeResultText, '复制范围格式成功')
      }
    },
    async copyCidrResult() {
      try {
        await navigator.clipboard.writeText(this.cidrResultText)
        ElMessage.success('复制CIDR格式成功')
      } catch (err) {
        this.fallbackCopy(this.cidrResultText, '复制CIDR格式成功')
      }
    },
    async copyRow(row, type) {
      const text = type === 'range' ? row.range : row.cidr
      try {
        await navigator.clipboard.writeText(text)
        ElMessage.success(`复制${type === 'range' ? '范围' : 'CIDR'}成功`)
      } catch (err) {
        this.fallbackCopy(text, `复制${type === 'range' ? '范围' : 'CIDR'}成功`)
      }
    },
    formatNumber(num) {
      // 格式化数字，添加千分位分隔符
      return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',')
    },
    fallbackCopy(text, successMessage) {
      // 如果 clipboard API 失败，使用传统方法
      const textarea = document.createElement('textarea')
      textarea.value = text
      document.body.appendChild(textarea)
      textarea.select()
      try {
        document.execCommand('copy')
        ElMessage.success(successMessage)
      } catch (e) {
        ElMessage.error('复制失败')
      } finally {
        document.body.removeChild(textarea)
      }
    },
    handleKeydown(e) {
      if (e.ctrlKey && e.key === 'Enter') {
        this.summarize()
      }
    }
  }
}
</script>

<style scoped>
@import '../assets/styles/common.css';

/* IP汇总页面样式优化 */
.ip-range-cell, .cidr-cell {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  padding: 4px 0;
}

.ip-text-wrapper {
  word-break: break-all;
  white-space: normal;
  line-height: 1.4;
  font-weight: 500;
  color: #2c3e50;
  background: #f8f9fa;
  padding: 6px 10px;
  border-radius: 4px;
  border: 1px solid #e4e7ed;
  min-height: 24px;
  display: flex;
  align-items: center;
}

.cidr-text {
  background: #f0f9ff;
  border-color: #67c23a;
  color: #529b2e;
}

.ip-range-cell .el-tag {
  font-weight: 500;
  letter-spacing: 0.5px;
}

.cidr-cell .el-tag {
  font-weight: 600;
  letter-spacing: 0.3px;
}

.result-title {
  color: #409EFF;
  font-weight: 600;
  margin-bottom: 16px;
  border-left: 4px solid #409EFF;
  padding-left: 12px;
}

/* 表格样式优化 */
:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-table th) {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #2c3e50;
}

:deep(.el-table td) {
  padding: 12px 0;
}

:deep(.el-button-group .el-button) {
  margin: 0;
}

/* 标签页样式 */
:deep(.el-tabs__header) {
  margin-bottom: 16px;
}

:deep(.el-tabs__item) {
  font-weight: 500;
}

/* 表格单元格样式优化 */
:deep(.el-table .cell) {
  padding: 8px 12px;
  overflow: visible;
}

:deep(.el-table td) {
  padding: 8px 0;
  vertical-align: top;
}

/* IPv6地址显示优化 */
:deep(.el-table__body-wrapper) {
  overflow-x: auto;
}

:deep(.el-table) {
  table-layout: auto;
  min-width: 800px;
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  :deep(.el-textarea__inner) {
    min-height: 120px !important;
  }
  
  :deep(.el-table) {
    min-width: 600px;
  }
  
  .ip-text-wrapper {
    font-size: 11px;
    padding: 4px 6px;
    min-height: 20px;
  }
  
  :deep(.el-button-group .el-button) {
    padding: 4px 6px;
    font-size: 10px;
  }
  
  :deep(.el-button-group .el-button .el-icon) {
    margin-right: 2px;
  }
  
  .ip-range-cell, .cidr-cell {
    font-size: 11px;
  }
}

/* 超宽屏幕优化 */
@media screen and (min-width: 1400px) {
  .ip-text-wrapper {
    font-size: 14px;
    padding: 8px 12px;
  }
  
  :deep(.el-table) {
    font-size: 14px;
  }
}
</style> 