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
                <el-radio value="unicode_encode">Unicode编码</el-radio>
                <el-radio value="unicode_decode">Unicode解码</el-radio>
                <el-radio value="hex_encode">十六进制编码</el-radio>
                <el-radio value="hex_decode">十六进制解码</el-radio>
                <el-radio value="char_to_ascii">字符转ASCII</el-radio>
                <el-radio value="ascii_to_char">ASCII转字符</el-radio>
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

        <!-- 时间戳转换 -->
        <el-tab-pane label="时间戳转换" name="timestamp">
          <el-form @submit.prevent="convertTimestamp" class="page-form">
            <el-form-item class="radio-group-item">
              <el-radio-group v-model="timestampOperation" class="format-radio">
                <el-radio value="timestamp_to_datetime">时间戳转日期</el-radio>
                <el-radio value="datetime_to_timestamp">日期转时间戳</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="时间戳类型" v-if="timestampOperation === 'timestamp_to_datetime'">
              <el-select v-model="timestampType" placeholder="选择时间戳类型">
                <el-option label="秒 (Unix时间戳)" value="seconds"></el-option>
                <el-option label="毫秒 (JavaScript时间戳)" value="milliseconds"></el-option>
                <el-option label="微秒" value="microseconds"></el-option>
              </el-select>
            </el-form-item>

            <el-form-item class="textarea-item">
              <el-input
                v-model="timestampInput"
                type="textarea"
                :rows="8"
                :placeholder="timestampPlaceholder"
                @keyup.ctrl.enter="convertTimestamp">
              </el-input>
            </el-form-item>

            <el-form-item class="button-group">
              <el-button type="primary" @click="convertTimestamp" :loading="timestampLoading">转换</el-button>
              <el-button @click="clearTimestampInput">清空输入</el-button>
              <el-button type="success" @click="copyTimestampResult" :disabled="!timestampResults.length">复制结果</el-button>
            </el-form-item>
          </el-form>

          <div v-if="timestampResults.length" class="result">
            <h3 class="result-title">转换结果:</h3>
            <el-table :data="timestampResults" border stripe>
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

        <!-- 颜色转换 -->
        <el-tab-pane label="颜色转换" name="color">
          <el-form @submit.prevent="convertColor" class="page-form">
            <el-form-item class="radio-group-item">
              <el-radio-group v-model="colorOperation" class="format-radio">
                <el-radio value="hex_to_rgb">HEX转RGB</el-radio>
                <el-radio value="rgb_to_hex">RGB转HEX</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item class="textarea-item">
              <el-input
                v-model="colorInput"
                type="textarea"
                :rows="8"
                :placeholder="colorPlaceholder"
                @keyup.ctrl.enter="convertColor">
              </el-input>
            </el-form-item>

            <el-form-item class="button-group">
              <el-button type="primary" @click="convertColor" :loading="colorLoading">转换</el-button>
              <el-button @click="clearColorInput">清空输入</el-button>
              <el-button type="success" @click="copyColorResult" :disabled="!colorResults.length">复制结果</el-button>
            </el-form-item>
          </el-form>

          <div v-if="colorResults.length" class="result">
            <h3 class="result-title">转换结果:</h3>
            <el-table :data="colorResults" border stripe>
              <el-table-column prop="index" label="序号" width="80" align="center"></el-table-column>
              <el-table-column prop="input" label="输入内容" min-width="150" show-overflow-tooltip></el-table-column>
              <el-table-column prop="output" label="转换结果" min-width="150" show-overflow-tooltip>
                <template #default="scope">
                  <div style="display: flex; align-items: center; gap: 10px;">
                    <span>{{ scope.row.output }}</span>
                    <div v-if="scope.row.status === 'success'" 
                         :style="{width: '20px', height: '20px', backgroundColor: getColorPreview(scope.row), border: '1px solid #ddd', borderRadius: '3px'}"></div>
                  </div>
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

        <!-- 进制转换 -->
        <el-tab-pane label="进制转换" name="base">
          <el-form @submit.prevent="convertBase" class="page-form">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="源进制">
                  <el-select v-model="fromBase" placeholder="选择源进制">
                    <el-option label="二进制 (2)" :value="2"></el-option>
                    <el-option label="八进制 (8)" :value="8"></el-option>
                    <el-option label="十进制 (10)" :value="10"></el-option>
                    <el-option label="十六进制 (16)" :value="16"></el-option>
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="目标进制">
                  <el-select v-model="toBase" placeholder="选择目标进制">
                    <el-option label="二进制 (2)" :value="2"></el-option>
                    <el-option label="八进制 (8)" :value="8"></el-option>
                    <el-option label="十进制 (10)" :value="10"></el-option>
                    <el-option label="十六进制 (16)" :value="16"></el-option>
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>

            <el-form-item class="textarea-item">
              <el-input
                v-model="baseInput"
                type="textarea"
                :rows="8"
                :placeholder="basePlaceholder"
                @keyup.ctrl.enter="convertBase">
              </el-input>
            </el-form-item>

            <el-form-item class="button-group">
              <el-button type="primary" @click="convertBase" :loading="baseLoading">转换</el-button>
              <el-button @click="clearBaseInput">清空输入</el-button>
              <el-button type="success" @click="copyBaseResult" :disabled="!baseResults.length">复制结果</el-button>
            </el-form-item>
          </el-form>

          <div v-if="baseResults.length" class="result">
            <h3 class="result-title">转换结果:</h3>
            <el-table :data="baseResults" border stripe>
              <el-table-column prop="index" label="序号" width="80" align="center"></el-table-column>
              <el-table-column prop="input" label="输入数值" min-width="150" show-overflow-tooltip></el-table-column>
              <el-table-column prop="output" label="转换结果" min-width="150" show-overflow-tooltip>
                <template #default="scope">
                  <code class="base-value">{{ scope.row.output }}</code>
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
      
      // 时间戳转换
      timestampOperation: 'timestamp_to_datetime',
      timestampType: 'seconds',
      timestampInput: '',
      timestampResults: [],
      timestampLoading: false,
      
      // 颜色转换
      colorOperation: 'hex_to_rgb',
      colorInput: '',
      colorResults: [],
      colorLoading: false,
      
      // 进制转换
      fromBase: 10,
      toBase: 16,
      baseInput: '',
      baseResults: [],
      baseLoading: false,
      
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
        html_decode: '请输入HTML实体编码的字符串，每行一个',
        unicode_encode: '请输入需要Unicode编码的文本，每行一个\n示例：你好 → \\u4f60\\u597d',
        unicode_decode: '请输入Unicode编码的字符串，每行一个\n示例：\\u4f60\\u597d → 你好',
        hex_encode: '请输入需要十六进制编码的文本，每行一个\n示例：Hello → 48656c6c6f',
        hex_decode: '请输入十六进制编码的字符串，每行一个\n示例：48656c6c6f → Hello',
        char_to_ascii: '请输入需要转换为ASCII码的字符，每行一个\n示例：ABC → 65,66,67',
        ascii_to_char: '请输入ASCII码（逗号分隔），每行一个\n示例：65,66,67 → ABC'
      }
      return placeholders[this.textOperation]
    },
    timestampPlaceholder() {
      const placeholders = {
        timestamp_to_datetime: '请输入时间戳，每行一个\n示例：1693574400 → 2023-09-01 16:00:00',
        datetime_to_timestamp: '请输入日期时间，每行一个\n示例：2023-09-01 16:00:00 → 1693574400'
      }
      return placeholders[this.timestampOperation]
    },
    colorPlaceholder() {
      const placeholders = {
        hex_to_rgb: '请输入HEX颜色代码，每行一个\n示例：#FF5733 → rgb(255, 87, 51)',
        rgb_to_hex: '请输入RGB颜色值，每行一个\n示例：rgb(255, 87, 51) → #FF5733'
      }
      return placeholders[this.colorOperation]
    },
    basePlaceholder() {
      const baseNames = {2: '二进制', 8: '八进制', 10: '十进制', 16: '十六进制'}
      return `请输入${baseNames[this.fromBase]}数值，每行一个\n将转换为${baseNames[this.toBase]}格式`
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
    
    // 时间戳转换
    async convertTimestamp() {
      if (!this.timestampInput.trim()) {
        ElMessage.warning('请输入需要转换的时间戳或日期')
        return
      }

      const texts = this.timestampInput.split('\n').filter(text => text.trim())
      
      this.timestampLoading = true
      try {
        const response = await convertEncoding({
          texts,
          operation: this.timestampOperation,
          encodingType: 'timestamp',
          options: { timestamp_type: this.timestampType }
        })
        this.timestampResults = response.data
        ElMessage.success('时间戳转换完成')
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '时间戳转换失败')
      } finally {
        this.timestampLoading = false
      }
    },
    
    // 颜色转换
    async convertColor() {
      if (!this.colorInput.trim()) {
        ElMessage.warning('请输入需要转换的颜色代码')
        return
      }

      const texts = this.colorInput.split('\n').filter(text => text.trim())
      
      this.colorLoading = true
      try {
        const response = await convertEncoding({
          texts,
          operation: this.colorOperation,
          encodingType: 'color'
        })
        this.colorResults = response.data
        ElMessage.success('颜色转换完成')
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '颜色转换失败')
      } finally {
        this.colorLoading = false
      }
    },
    
    // 进制转换
    async convertBase() {
      if (!this.baseInput.trim()) {
        ElMessage.warning('请输入需要转换的数值')
        return
      }

      const numbers = this.baseInput.split('\n').filter(text => text.trim())
      
      this.baseLoading = true
      try {
        const response = await convertBase({
          numbers,
          fromBase: this.fromBase,
          toBase: this.toBase
        })
        this.baseResults = response.data
        ElMessage.success('进制转换完成')
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '进制转换失败')
      } finally {
        this.baseLoading = false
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
    clearTimestampInput() {
      this.timestampInput = ''
      this.timestampResults = []
    },
    clearColorInput() {
      this.colorInput = ''
      this.colorResults = []
    },
    clearBaseInput() {
      this.baseInput = ''
      this.baseResults = []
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
    async copyTimestampResult() {
      const result = this.timestampResults.map(item => item.output).join('\n')
      await this.copyToClipboard(result)
    },
    async copyColorResult() {
      const result = this.colorResults.map(item => item.output).join('\n')
      await this.copyToClipboard(result)
    },
    async copyBaseResult() {
      const result = this.baseResults.map(item => item.output).join('\n')
      await this.copyToClipboard(result)
    },
    async copyJsonResult() {
      await this.copyToClipboard(this.jsonResult)
    },
    async copyPassword(password) {
      await this.copyToClipboard(password)
    },
    
    // 获取颜色预览
    getColorPreview(row) {
      if (row.status !== 'success') return 'transparent'
      
      if (this.colorOperation === 'hex_to_rgb') {
        // RGB格式转换为CSS可用格式
        return row.output
      } else {
        // HEX格式
        return row.output
      }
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

.hash-value, .password-value, .base-value {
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
