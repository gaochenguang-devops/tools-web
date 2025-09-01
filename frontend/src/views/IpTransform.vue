<template>
  <div class="page-container">
    <el-tabs v-model="activeTab" type="border-card">
      <!-- IP版本转换 -->
      <el-tab-pane label="IP版本转换" name="version">
        <el-form @submit.prevent="convertVersion" class="page-form">
          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item label="转换方向">
                <el-radio-group v-model="versionForm.direction">
                  <el-radio value="v4tov6">IPv4 转 IPv6</el-radio>
                  <el-radio value="v6tov4">IPv6 转 IPv4</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20" v-if="versionForm.direction === 'v4tov6'">
            <el-col :span="24">
              <el-form-item label="IPv6前缀" required>
                <el-input
                  v-model="versionForm.ipv6Prefix"
                  placeholder="例如: 2409:8C20:28C1:0400::"
                  clearable>
                  <template #prefix>
                    <el-icon><Connection /></el-icon>
                  </template>
                </el-input>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item :label="versionForm.direction === 'v4tov6' ? 'IPv4地址列表' : 'IPv6地址列表'">
                <el-input
                  v-model="versionForm.input"
                  type="textarea"
                  :rows="8"
                  :placeholder="versionPlaceholder"
                  clearable>
                </el-input>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item class="button-group">
            <el-button type="primary" @click="convertVersion" :loading="versionLoading">
              <el-icon><Switch /></el-icon>
              转换
            </el-button>
            <el-button @click="clearVersionForm">
              <el-icon><Refresh /></el-icon>
              清空
            </el-button>
            <el-button type="success" @click="copyResult(versionResult)" :disabled="!versionResult.length">
              <el-icon><CopyDocument /></el-icon>
              复制结果
            </el-button>
          </el-form-item>
        </el-form>

        <div v-if="versionResult.length" class="result-section">
          <el-card class="result-card">
            <template #header>
              <div class="result-header">
                <el-icon><InfoFilled /></el-icon>
                <span>转换结果</span>
              </div>
            </template>
            <el-input
              v-model="versionResultText"
              type="textarea"
              :rows="8"
              readonly>
            </el-input>
          </el-card>
        </div>
      </el-tab-pane>

      <!-- IP格式转换 -->
      <el-tab-pane label="IP格式转换" name="format">
        <el-form @submit.prevent="convertFormat" class="page-form">
          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item label="转换类型">
                <el-select v-model="formatForm.type" placeholder="请选择转换类型" style="width: 100%">
                  <el-option label="十进制 → 二进制" value="dec2bin" />
                  <el-option label="二进制 → 十进制" value="bin2dec" />
                  <el-option label="十进制 → 十六进制" value="dec2hex" />
                  <el-option label="十六进制 → 十进制" value="hex2dec" />
                  <el-option label="子网掩码 → CIDR" value="mask2cidr" />
                  <el-option label="CIDR → 子网掩码" value="cidr2mask" />
                  <el-option label="MAC地址 → 二进制" value="mac2bin" />
                  <el-option label="二进制 → MAC地址" value="bin2mac" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item label="输入内容">
                <el-input
                  v-model="formatForm.input"
                  type="textarea"
                  :rows="8"
                  :placeholder="formatPlaceholder"
                  clearable>
                </el-input>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item class="button-group">
            <el-button type="primary" @click="convertFormat" :loading="formatLoading">
              <el-icon><Tools /></el-icon>
              转换
            </el-button>
            <el-button @click="clearFormatForm">
              <el-icon><Refresh /></el-icon>
              清空
            </el-button>
            <el-button type="success" @click="copyResult(formatResult)" :disabled="!formatResult.length">
              <el-icon><CopyDocument /></el-icon>
              复制结果
            </el-button>
          </el-form-item>
        </el-form>

        <div v-if="formatResult.length" class="result-section">
          <el-card class="result-card">
            <template #header>
              <div class="result-header">
                <el-icon><InfoFilled /></el-icon>
                <span>转换结果</span>
              </div>
            </template>
            <el-input
              v-model="formatResultText"
              type="textarea"
              :rows="8"
              readonly>
            </el-input>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script>
import { convertIp, formatIp } from '../api/ip'
import { ElMessage } from 'element-plus'
import { Connection, Switch, Refresh, InfoFilled, Tools, CopyDocument } from '@element-plus/icons-vue'

export default {
  name: 'IpTransform',
  components: {
    Connection,
    Switch,
    Refresh,
    InfoFilled,
    Tools,
    CopyDocument
  },
  data() {
    return {
      activeTab: 'version',
      versionForm: {
        direction: 'v4tov6',
        ipv6Prefix: '2409:8C20:28C1:0400::',
        input: ''
      },
      formatForm: {
        type: 'dec2bin',
        input: ''
      },
      versionResult: [],
      formatResult: [],
      versionLoading: false,
      formatLoading: false
    }
  },
  computed: {
    versionPlaceholder() {
      return this.versionForm.direction === 'v4tov6' 
        ? '请输入IPv4地址列表，每行一个\n例如：\n192.168.1.1\n10.0.0.1' 
        : '请输入IPv6地址列表，每行一个\n例如：\n2409:8c20:28c1:400::c0a8:c801'
    },
    formatPlaceholder() {
      const placeholders = {
        dec2bin: '请输入十进制IP地址，每行一个\n例如：\n192.168.1.1\n10.0.0.1',
        bin2dec: '请输入二进制IP地址，每行一个\n例如：\n11000000.10101000.00000001.00000001\n00001010.00000000.00000000.00000001',
        dec2hex: '请输入十进制IP地址，每行一个\n例如：\n192.168.1.1\n10.0.0.1',
        hex2dec: '请输入十六进制IP地址，每行一个\n例如：\nC0.A8.01.01\n0A.00.00.01',
        mask2cidr: '请输入子网掩码，每行一个\n例如：\n255.255.255.0\n255.255.0.0',
        cidr2mask: '请输入CIDR格式，每行一个\n例如：\n24\n16',
        mac2bin: '请输入MAC地址，每行一个\n支持格式：\nAA:BB:CC:DD:EE:FF\nAA-BB-CC-DD-EE-FF\nAABB.CCDD.EEFF\nAABBCCDDEEFF',
        bin2mac: '请输入二进制MAC地址，每行一个\n例如：\n10101010:10111011:11001100:11011101:11101110:11111111\n10101010101110111100110011011101111011101111111'
      }
      return placeholders[this.formatForm.type] || '请输入需要转换的内容'
    },
    versionResultText() {
      return this.versionResult.join('\n')
    },
    formatResultText() {
      return this.formatResult.join('\n')
    }
  },
  watch: {
    'versionForm.direction'() {
      this.versionForm.input = ''
      this.versionResult = []
    },
    'formatForm.type'() {
      this.formatForm.input = ''
      this.formatResult = []
    }
  },
  methods: {
    async convertVersion() {
      if (!this.versionForm.input.trim()) {
        ElMessage.warning('请输入IP地址')
        return
      }

      if (this.versionForm.direction === 'v4tov6' && !this.versionForm.ipv6Prefix) {
        ElMessage.warning('请输入IPv6前缀')
        return
      }

      const ips = this.versionForm.input.split('\n').filter(ip => ip.trim())
      
      this.versionLoading = true
      try {
        const res = await convertIp({
          direction: this.versionForm.direction,
          ips,
          ipv6Prefix: this.versionForm.ipv6Prefix
        })
        this.versionResult = res.data
        ElMessage.success('IP版本转换成功')
      } catch (error) {
        // 错误已在请求拦截器中处理
      } finally {
        this.versionLoading = false
      }
    },

    async convertFormat() {
      if (!this.formatForm.input.trim()) {
        ElMessage.warning('请输入需要转换的内容')
        return
      }

      const inputs = this.formatForm.input.split('\n').filter(item => item.trim())
      
      this.formatLoading = true
      try {
        const res = await formatIp({
          type: this.formatForm.type,
          inputs
        })
        this.formatResult = Array.isArray(res) ? res : res.data || []
        ElMessage.success('IP格式转换成功')
      } catch (error) {
        // 错误已在请求拦截器中处理
      } finally {
        this.formatLoading = false
      }
    },

    clearVersionForm() {
      this.versionForm.input = ''
      this.versionResult = []
    },

    clearFormatForm() {
      this.formatForm.input = ''
      this.formatResult = []
    },

    async copyResult(result) {
      if (!result.length) {
        ElMessage.warning('没有可复制的结果')
        return
      }

      const text = result.join('\n')
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(text)
          ElMessage.success('复制成功')
          return
        }
        
        const textarea = document.createElement('textarea')
        textarea.value = text
        textarea.style.position = 'fixed'
        textarea.style.opacity = '0'
        document.body.appendChild(textarea)
        
        textarea.select()
        const success = document.execCommand('copy')
        document.body.removeChild(textarea)
        
        if (success) {
          ElMessage.success('复制成功')
        } else {
          throw new Error('复制操作失败')
        }
      } catch (err) {
        console.error('Copy failed:', err)
        ElMessage.error('复制失败')
      }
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

/* 按钮组样式 */
.button-group {
  margin-top: 20px;
}

.button-group :deep(.el-form-item__content) {
  display: flex;
  gap: 12px;
}

/* 文本域样式 */
:deep(.el-textarea__inner) {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  .button-group :deep(.el-form-item__content) {
    flex-direction: column;
    gap: 8px;
  }
  
  .button-group .el-button {
    width: 100%;
  }
  
  :deep(.el-tabs__content) {
    padding: 10px;
  }
  
  :deep(.el-textarea__inner) {
    font-size: 13px;
  }
}
</style>
