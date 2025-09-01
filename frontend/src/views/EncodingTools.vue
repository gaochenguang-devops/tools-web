<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <h2 class="page-title">编码转换工具</h2>
      </template>

      <el-tabs v-model="activeTab" class="encoding-tabs">
        <!-- 文本编码转换 -->
        <el-tab-pane label="文本编码" name="text">
          <el-form @submit.prevent="convertText" class="page-form">
            <el-form-item class="radio-group-item">
              <el-radio-group v-model="textOperation" class="format-radio">
                <el-radio value="base64_encode">Base64编码</el-radio>
                <el-radio value="base64_decode">Base64解码</el-radio>
                <el-radio value="url_encode">URL编码</el-radio>
                <el-radio value="url_decode">URL解码</el-radio>
                <el-radio value="html_encode">HTML编码</el-radio>
                <el-radio value="html_decode">HTML解码</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item class="textarea-item">
              <el-input
                v-model="textInput"
                type="textarea"
                :rows="8"
                :placeholder="textPlaceholder"
                @keyup.ctrl.enter="convertText">
              </el-input>
            </el-form-item>

            <el-form-item class="button-group">
              <el-button type="primary" @click="convertText" :loading="textLoading">转换</el-button>
              <el-button @click="clearTextInput">清空输入</el-button>
              <el-button type="success" @click="copyTextResult" :disabled="!textResults.length">复制结果</el-button>
            </el-form-item>
          </el-form>

          <div v-if="textResults.length" class="result">
            <h3 class="result-title">转换结果:</h3>
            <el-table :data="textResults" border stripe>
              <el-table-column prop="index" label="序号" width="80" align="center"></el-table-column>
              <el-table-column prop="input" label="输入内容" min-width="200" show-overflow-tooltip></el-table-column>
              <el-table-column prop="output" label="转换结果" min-width="200" show-overflow-tooltip></el-table-column>
              <el-table-column prop="status" label="状态" width="100" align="center">
                <template #default="scope">
                  <el-tag :type="scope.row.status === 'success' ? 'success' : 'danger'">
                    {{ scope.row.status === 'success' ? '成功' : '失败' }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>

        <!-- 哈希计算 -->
        <el-tab-pane label="哈希计算" name="hash">
          <el-form @submit.prevent="calculateHash" class="page-form">
            <el-form-item label="哈希类型">
              <el-select v-model="hashType" placeholder="选择哈希类型">
                <el-option label="MD5" value="md5"></el-option>
                <el-option label="SHA1" value="sha1"></el-option>
                <el-option label="SHA256" value="sha256"></el-option>
                <el-option label="SHA512" value="sha512"></el-option>
              </el-select>
            </el-form-item>

            <el-form-item class="textarea-item">
              <el-input
                v-model="hashInput"
                type="textarea"
                :rows="8"
                placeholder="请输入需要计算哈希的文本，每行一个"
                @keyup.ctrl.enter="calculateHash">
              </el-input>
            </el-form-item>

            <el-form-item class="button-group">
              <el-button type="primary" @click="calculateHash" :loading="hashLoading">计算哈希</el-button>
              <el-button @click="clearHashInput">清空输入</el-button>
              <el-button type="success" @click="copyHashResult" :disabled="!hashResults.length">复制结果</el-button>
            </el-form-item>
          </el-form>

          <div v-if="hashResults.length" class="result">
            <h3 class="result-title">哈希结果:</h3>
            <el-table :data="hashResults" border stripe>
              <el-table-column prop="index" label="序号" width="80" align="center"></el-table-column>
              <el-table-column prop="input" label="输入文本" min-width="150" show-overflow-tooltip></el-table-column>
              <el-table-column prop="output" label="哈希值" min-width="300" show-overflow-tooltip>
                <template #default="scope">
                  <code class="hash-value">{{ scope.row.output }}</code>
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="100" align="center">
                <template #default="scope">
                  <el-tag :type="scope.row.status === 'success' ? 'success' : 'danger'">
                    {{ scope.row.status === 'success' ? '成功' : '失败' }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>

        <!-- 密码生成器 -->
        <el-tab-pane label="密码生成" name="password">
          <el-form @submit.prevent="generatePasswords" class="page-form">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="密码长度">
                  <el-input-number v-model="passwordLength" :min="4" :max="128" :step="1"></el-input-number>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="生成数量">
                  <el-input-number v-model="passwordCount" :min="1" :max="100" :step="1"></el-input-number>
                </el-form-item>
              </el-col>
            </el-row>

            <el-form-item label="字符类型">
              <el-checkbox-group v-model="passwordOptions">
                <el-checkbox value="uppercase">大写字母 (A-Z)</el-checkbox>
                <el-checkbox value="lowercase">小写字母 (a-z)</el-checkbox>
                <el-checkbox value="numbers">数字 (0-9)</el-checkbox>
                <el-checkbox value="symbols">特殊符号 (!@#$%^&*)</el-checkbox>
              </el-checkbox-group>
            </el-form-item>

            <el-form-item class="button-group">
              <el-button type="primary" @click="generatePasswords" :loading="passwordLoading">生成密码</el-button>
              <el-button @click="clearPasswordResult">清空结果</el-button>
              <el-button type="success" @click="copyPasswordResult" :disabled="!passwords.length">复制全部</el-button>
            </el-form-item>
          </el-form>

          <div v-if="passwords.length" class="result">
            <h3 class="result-title">生成的密码:</h3>
            <el-table :data="passwordTableData" border stripe>
              <el-table-column prop="index" label="序号" width="80" align="center"></el-table-column>
              <el-table-column prop="password" label="密码" min-width="300">
                <template #default="scope">
                  <code class="password-value">{{ scope.row.password }}</code>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="120" align="center">
                <template #default="scope">
                  <el-button type="text" @click="copyPassword(scope.row.password)">复制</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>

        <!-- JSON处理 -->
        <el-tab-pane label="JSON处理" name="json">
          <el-form @submit.prevent="processJson" class="page-form">
            <el-form-item class="radio-group-item">
              <el-radio-group v-model="jsonOperation" class="format-radio">
                <el-radio value="json_format">JSON格式化</el-radio>
                <el-radio value="json_compress">JSON压缩</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item class="textarea-item">
              <el-input
                v-model="jsonInput"
                type="textarea"
                :rows="12"
                placeholder="请输入JSON字符串"
                @keyup.ctrl.enter="processJson">
              </el-input>
            </el-form-item>

            <el-form-item class="button-group">
              <el-button type="primary" @click="processJson" :loading="jsonLoading">处理</el-button>
              <el-button @click="clearJsonInput">清空输入</el-button>
              <el-button type="success" @click="copyJsonResult" :disabled="!jsonResult">复制结果</el-button>
            </el-form-item>
          </el-form>

          <div v-if="jsonResult" class="result">
            <h3 class="result-title">处理结果:</h3>
            <el-input
              v-model="jsonResult"
              type="textarea"
              :rows="12"
              readonly>
            </el-input>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script>
import { convertEncoding, generatePassword, convertBase } from '../api/encoding'
import { ElMessage } from 'element-plus'

export default {
  name: 'EncodingTools',
  data() {
    return {
      activeTab: 'text',
      
      // 文本编码
      textOperation: 'base64_encode',
      textInput: '',
      textResults: [],
      textLoading: false,
      
      // 哈希计算
      hashType: 'md5',
      hashInput: '',
      hashResults: [],
      hashLoading: false,
      
      // 密码生成
      passwordLength: 12,
      passwordCount: 5,
      passwordOptions: ['uppercase', 'lowercase', 'numbers', 'symbols'],
      passwords: [],
      passwordLoading: false,
      
      // JSON处理
      jsonOperation: 'json_format',
      jsonInput: '',
      jsonResult: '',
      jsonLoading: false
    }
  },
  computed: {
    textPlaceholder() {
      const placeholders = {
        base64_encode: '请输入需要Base64编码的文本，每行一个',
        base64_decode: '请输入Base64编码的字符串，每行一个',
        url_encode: '请输入需要URL编码的文本，每行一个',
        url_decode: '请输入URL编码的字符串，每行一个',
        html_encode: '请输入需要HTML编码的文本，每行一个',
        html_decode: '请输入HTML实体编码的字符串，每行一个'
      }
      return placeholders[this.textOperation]
    },
    passwordTableData() {
      return this.passwords.map((password, index) => ({
        index: index + 1,
        password
      }))
    }
  },
  methods: {
    // 文本编码转换
    async convertText() {
      if (!this.textInput.trim()) {
        ElMessage.warning('请输入需要转换的文本')
        return
      }

      const texts = this.textInput.split('\n').filter(text => text.trim())
      
      this.textLoading = true
      try {
        const response = await convertEncoding({
          texts,
          operation: this.textOperation,
          encodingType: 'text'
        })
        this.textResults = response.data
        ElMessage.success('转换完成')
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '转换失败')
      } finally {
        this.textLoading = false
      }
    },
    
    // 哈希计算
    async calculateHash() {
      if (!this.hashInput.trim()) {
        ElMessage.warning('请输入需要计算哈希的文本')
        return
      }

      const texts = this.hashInput.split('\n').filter(text => text.trim())
      
      this.hashLoading = true
      try {
        const response = await convertEncoding({
          texts,
          operation: 'hash',
          encodingType: 'hash',
          options: { hash_type: this.hashType }
        })
        this.hashResults = response.data
        ElMessage.success('哈希计算完成')
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '哈希计算失败')
      } finally {
        this.hashLoading = false
      }
    },
    
    // 密码生成
    async generatePasswords() {
      if (this.passwordOptions.length === 0) {
        ElMessage.warning('请至少选择一种字符类型')
        return
      }

      this.passwordLoading = true
      try {
        const response = await generatePassword({
          length: this.passwordLength,
          count: this.passwordCount,
          includeUppercase: this.passwordOptions.includes('uppercase'),
          includeLowercase: this.passwordOptions.includes('lowercase'),
          includeNumbers: this.passwordOptions.includes('numbers'),
          includeSymbols: this.passwordOptions.includes('symbols')
        })
        this.passwords = response.data
        ElMessage.success(`成功生成${this.passwords.length}个密码`)
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '密码生成失败')
      } finally {
        this.passwordLoading = false
      }
    },
    
    // JSON处理
    async processJson() {
      if (!this.jsonInput.trim()) {
        ElMessage.warning('请输入JSON字符串')
        return
      }

      this.jsonLoading = true
      try {
        const response = await convertEncoding({
          texts: [this.jsonInput],
          operation: this.jsonOperation,
          encodingType: 'json',
          options: { indent: 2 }
        })
        
        if (response.data.length > 0 && response.data[0].status === 'success') {
          this.jsonResult = response.data[0].output
          ElMessage.success('JSON处理完成')
        } else {
          ElMessage.error(response.data[0]?.error || 'JSON处理失败')
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.error || 'JSON处理失败')
      } finally {
        this.jsonLoading = false
      }
    },
    
    // 清空输入
    clearTextInput() {
      this.textInput = ''
      this.textResults = []
    },
    clearHashInput() {
      this.hashInput = ''
      this.hashResults = []
    },
    clearPasswordResult() {
      this.passwords = []
    },
    clearJsonInput() {
      this.jsonInput = ''
      this.jsonResult = ''
    },
    
    // 复制结果
    async copyTextResult() {
      const result = this.textResults.map(item => item.output).join('\n')
      await this.copyToClipboard(result)
    },
    async copyHashResult() {
      const result = this.hashResults.map(item => item.output).join('\n')
      await this.copyToClipboard(result)
    },
    async copyPasswordResult() {
      const result = this.passwords.join('\n')
      await this.copyToClipboard(result)
    },
    async copyJsonResult() {
      await this.copyToClipboard(this.jsonResult)
    },
    async copyPassword(password) {
      await this.copyToClipboard(password)
    },
    
    // 复制到剪贴板
    async copyToClipboard(text) {
      try {
        await navigator.clipboard.writeText(text)
        ElMessage.success('已复制到剪贴板')
      } catch (error) {
        ElMessage.error('复制失败')
      }
    }
  }
}
</script>

<style scoped>
.encoding-tabs {
  margin-top: 20px;
}

.hash-value, .password-value {
  font-family: 'Courier New', monospace;
  font-size: 14px;
  background: #f5f5f5;
  padding: 2px 4px;
  border-radius: 3px;
}

.password-value {
  letter-spacing: 1px;
}

.result {
  margin-top: 30px;
}

.result-title {
  margin-bottom: 15px;
  color: #409eff;
}
</style>
