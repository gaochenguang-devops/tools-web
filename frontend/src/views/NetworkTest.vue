<template>
  <div class="network-test">
    <el-card class="main-card">
      <template #header>
        <div class="card-header">
          <el-icon><Monitor /></el-icon>
          <span>网络连通性测试</span>
        </div>
      </template>

      <el-tabs v-model="activeTab" type="border-card">
        <!-- Ping测试 -->
        <el-tab-pane label="Ping测试" name="ping">
          <div class="tab-content">
            <el-form :model="pingForm" label-width="100px">
              <el-form-item label="目标主机">
                <el-input
                  v-model="pingForm.hosts"
                  type="textarea"
                  :rows="4"
                  placeholder="请输入IP地址或域名，每行一个&#10;支持IPv4、IPv6地址和域名&#10;例如：&#10;8.8.8.8&#10;2001:4860:4860::8888&#10;fe80::1%eth0&#10;baidu.com"
                />
              </el-form-item>
              <el-form-item label="Ping次数">
                <el-input-number v-model="pingForm.count" :min="1" :max="10" />
              </el-form-item>
              <el-form-item label="超时时间">
                <el-input-number v-model="pingForm.timeout" :min="1" :max="10" />
                <span class="unit">秒</span>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="startPing" :loading="pingLoading">
                  <el-icon><Connection /></el-icon>
                  开始Ping测试
                </el-button>
                <el-button @click="clearPingResults">清空结果</el-button>
              </el-form-item>
            </el-form>

            <!-- Ping结果 -->
            <div v-if="pingResults.length > 0" class="results-section">
              <h3>Ping测试结果</h3>
              <div v-for="result in pingResults" :key="result.host" class="ping-result">
                <el-card :class="['result-card', result.status]">
                  <div class="result-header">
                    <div class="host-info">
                      <h4>{{ result.host }}</h4>
                      <el-tag v-if="result.host" :type="getIPType(result.host) === 'IPv6' ? 'warning' : getIPType(result.host) === 'IPv4' ? 'success' : 'info'" size="small">
                        {{ getIPType(result.host) }}
                      </el-tag>
                    </div>
                    <el-tag :type="getStatusType(result.status)">{{ getStatusText(result.status) }}</el-tag>
                  </div>
                  <div class="result-stats">
                    <div class="stat-item">
                      <span class="label">发送:</span>
                      <span class="value">{{ result.packets_sent }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">接收:</span>
                      <span class="value">{{ result.packets_received }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">丢包率:</span>
                      <span class="value">{{ result.packet_loss }}%</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">平均延迟:</span>
                      <span class="value">{{ result.avg_time }}ms</span>
                    </div>
                  </div>
                  <div v-if="result.details && result.details.length > 0" class="ping-details">
                    <el-collapse>
                      <el-collapse-item title="详细信息">
                        <div class="detail-list">
                          <div v-for="detail in result.details" :key="detail.sequence" class="detail-item">
                            <span>序号{{ detail.sequence }}: </span>
                            <span v-if="detail.success" class="success">{{ detail.time }}ms</span>
                            <span v-else class="failed">{{ detail.message || '超时' }}</span>
                          </div>
                        </div>
                      </el-collapse-item>
                    </el-collapse>
                  </div>
                </el-card>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <!-- 端口扫描 -->
        <el-tab-pane label="端口扫描" name="port">
          <div class="tab-content">
            <el-form :model="portForm" label-width="100px">
              <el-form-item label="目标主机">
                <el-input v-model="portForm.host" placeholder="请输入IP地址或域名&#10;支持IPv4、IPv6地址和域名&#10;例如：192.168.1.1 或 2001:db8::1" />
              </el-form-item>
              <el-form-item label="端口设置">
                <el-radio-group v-model="portForm.mode">
                  <el-radio value="common">常用端口</el-radio>
                  <el-radio value="range">端口范围</el-radio>
                  <el-radio value="custom">自定义端口</el-radio>
                </el-radio-group>
              </el-form-item>
              <el-form-item v-if="portForm.mode === 'range'" label="端口范围">
                <div class="port-range-input">
                  <el-input-number v-model="portForm.startPort" :min="1" :max="65535" placeholder="起始端口" />
                  <span style="margin: 0 10px;">-</span>
                  <el-input-number v-model="portForm.endPort" :min="1" :max="65535" placeholder="结束端口" />
                </div>
                <div class="port-limit-hint">
                  <el-text type="info" size="small">
                    <el-icon><InfoFilled /></el-icon>
                    最多支持扫描200个端口，当前范围: {{ getPortRangeCount() }}个端口
                  </el-text>
                </div>
              </el-form-item>
              <el-form-item v-if="portForm.mode === 'custom'" label="自定义端口">
                <el-input
                  v-model="portForm.customPorts"
                  placeholder="请输入端口号，用逗号分隔，如：80,443,8080"
                />
                <div class="port-limit-hint">
                  <el-text type="info" size="small">
                    <el-icon><InfoFilled /></el-icon>
                    最多支持扫描200个端口，请合理控制端口数量
                  </el-text>
                </div>
              </el-form-item>
              <el-form-item label="超时时间">
                <el-input-number v-model="portForm.timeout" :min="1" :max="10" />
                <span class="unit">秒</span>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="startPortScan" :loading="portLoading" :disabled="portLoading">
                  <el-icon><Search /></el-icon>
                  {{ portLoading ? '扫描中...' : '开始端口扫描' }}
                </el-button>
                <el-button v-if="portLoading" type="danger" @click="stopPortScan">
                  停止扫描
                </el-button>
                <el-button @click="clearPortResults" :disabled="portLoading">清空结果</el-button>
              </el-form-item>
            </el-form>

            <!-- 端口扫描结果 -->
            <div v-if="portScanResult" class="results-section">
              <div class="results-header">
                <h3>端口扫描结果</h3>
                <div class="filter-controls">
                  <el-radio-group v-model="portFilter" size="small">
                    <el-radio-button value="all">全部 ({{ portScanResult.results.length }})</el-radio-button>
                    <el-radio-button value="open">开放 ({{ portScanResult.open_ports }})</el-radio-button>
                    <el-radio-button value="closed">关闭 ({{ portScanResult.closed_ports }})</el-radio-button>
                  </el-radio-group>
                </div>
              </div>
              <el-card class="scan-summary">
                <div class="summary-stats">
                  <div class="stat-item">
                    <span class="label">目标主机:</span>
                    <span class="value">{{ portScanResult.host }}</span>
                  </div>
                  <div class="stat-item">
                    <span class="label">扫描时间:</span>
                    <span class="value">{{ portScanResult.scan_time }}秒</span>
                  </div>
                  <div class="stat-item">
                    <span class="label">总端口:</span>
                    <span class="value">{{ portScanResult.total_ports }}</span>
                  </div>
                  <div class="stat-item">
                    <span class="label">开放:</span>
                    <span class="value success">{{ portScanResult.open_ports }}</span>
                  </div>
                  <div class="stat-item">
                    <span class="label">关闭:</span>
                    <span class="value">{{ portScanResult.closed_ports }}</span>
                  </div>
                </div>
              </el-card>

              <el-table :data="filteredPortResults" style="width: 100%; margin-top: 20px;">
                <el-table-column prop="port" label="端口" width="80" />
                <el-table-column prop="service" label="服务" width="120" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === 'open' ? 'success' : 'info'">
                      {{ scope.row.status === 'open' ? '开放' : '关闭' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="response_time" label="响应时间" width="120">
                  <template #default="scope">
                    {{ scope.row.response_time }}ms
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </div>
        </el-tab-pane>

        <!-- 路由追踪 -->
        <el-tab-pane label="路由追踪" name="traceroute">
          <div class="tab-content">
            <el-form :model="traceForm" label-width="100px">
              <el-form-item label="目标主机">
                <el-input v-model="traceForm.host" placeholder="请输入IP地址或域名&#10;支持IPv4、IPv6地址和域名&#10;例如：8.8.8.8 或 2001:4860:4860::8888" />
              </el-form-item>
              <el-form-item label="最大跳数">
                <el-input-number v-model="traceForm.maxHops" :min="1" :max="64" />
              </el-form-item>
              <el-form-item label="超时时间">
                <el-input-number v-model="traceForm.timeout" :min="1" :max="30" />
                <span style="margin-left: 10px; color: #999;">秒</span>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="startTraceroute" :loading="traceLoading" :disabled="traceLoading">
                  <el-icon><Position /></el-icon>
                  {{ traceLoading ? '追踪中...' : '开始路由追踪' }}
                </el-button>
                <el-button v-if="traceLoading" type="danger" @click="stopTraceroute">
                  停止追踪
                </el-button>
                <el-button @click="clearTraceResults" :disabled="traceLoading">清空结果</el-button>
              </el-form-item>
              
              <!-- 进度条 -->
              <el-form-item v-if="traceLoading">
                <el-progress :percentage="traceProgress" :show-text="true" :format="(percentage) => `${percentage}% (${Math.round(percentage * traceForm.maxHops / 100)} / ${traceForm.maxHops} 跳)`" />
              </el-form-item>
            </el-form>

            <!-- 路由追踪结果 -->
            <div v-if="traceResult" class="results-section">
              <h3>路由追踪结果</h3>
              <el-card>
                <div class="trace-header">
                  <h4>到 {{ traceResult.host }} 的路由追踪</h4>
                </div>
                <el-table :data="traceResult.hops" style="width: 100%;">
                  <el-table-column prop="hop" label="跳数" width="80" />
                  <el-table-column label="IP地址" width="200">
                    <template #default="scope">
                      <div class="ip-cell">
                        <span class="ip-address">{{ scope.row.ip }}</span>
                        <el-tag v-if="scope.row.ip && scope.row.ip !== '*'" :type="getIPType(scope.row.ip) === 'IPv6' ? 'warning' : 'success'" size="small">
                          {{ getIPType(scope.row.ip) }}
                        </el-tag>
                      </div>
                    </template>
                  </el-table-column>
                  <el-table-column prop="hostname" label="主机名" />
                  <el-table-column label="响应时间">
                    <template #default="scope">
                      <span v-for="(time, index) in scope.row.times" :key="index" class="time-item">
                        {{ time }}
                      </span>
                    </template>
                  </el-table-column>
                </el-table>
              </el-card>
            </div>
          </div>
        </el-tab-pane>

        <!-- TCPing测试 -->
        <el-tab-pane label="TCPing测试" name="tcping">
          <div class="tab-content">
            <el-form :model="tcpingForm" label-width="100px">
              <el-form-item label="目标主机">
                <el-input
                  v-model="tcpingForm.host"
                  placeholder="请输入IP地址或域名，支持IPv4、IPv6地址和域名，例如：8.8.8.8、2001:4860:4860::8888、baidu.com"
                />
              </el-form-item>
              <el-form-item label="目标端口">
                <el-input-number v-model="tcpingForm.port" :min="1" :max="65535" placeholder="请输入端口号" />
              </el-form-item>
              <el-form-item label="测试次数">
                <el-input-number v-model="tcpingForm.count" :min="1" :max="10" />
              </el-form-item>
              <el-form-item label="超时时间">
                <el-input-number v-model="tcpingForm.timeout" :min="1" :max="10" />
                <span class="unit">秒</span>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="startTcping" :loading="tcpingLoading">
                  <el-icon><Connection /></el-icon>
                  开始TCPing测试
                </el-button>
                <el-button @click="clearTcpingResults">清空结果</el-button>
              </el-form-item>
            </el-form>

            <!-- TCPing结果 -->
            <div v-if="tcpingResults.length > 0" class="results-section">
              <h3>TCPing测试结果</h3>
              <div v-for="result in tcpingResults" :key="`${result.host}:${result.port}`" class="tcping-result">
                <el-card :class="['result-card', result.status]">
                  <div class="result-header">
                    <div class="host-info">
                      <h4>{{ result.host }}:{{ result.port }}</h4>
                      <el-tag v-if="result.host" :type="getIPType(result.host) === 'IPv6' ? 'warning' : getIPType(result.host) === 'IPv4' ? 'success' : 'info'" size="small">
                        {{ getIPType(result.host) }}
                      </el-tag>
                    </div>
                    <div class="status-info">
                      <el-tag :type="result.success ? 'success' : 'danger'" size="large">
                        {{ result.success ? '连接成功' : '连接失败' }}
                      </el-tag>
                    </div>
                  </div>
                  
                  <div class="result-content">
                    <div class="stats-grid">
                      <div class="stat-item">
                        <span class="label">成功次数:</span>
                        <span class="value">{{ result.success_count }}/{{ result.total_count }}</span>
                      </div>
                      <div class="stat-item">
                        <span class="label">成功率:</span>
                        <span class="value">{{ result.success_rate }}%</span>
                      </div>
                      <div class="stat-item">
                        <span class="label">平均响应时间:</span>
                        <span class="value">{{ result.avg_time }}ms</span>
                      </div>
                      <div class="stat-item">
                        <span class="label">最小响应时间:</span>
                        <span class="value">{{ result.min_time }}ms</span>
                      </div>
                      <div class="stat-item">
                        <span class="label">最大响应时间:</span>
                        <span class="value">{{ result.max_time }}ms</span>
                      </div>
                    </div>

                    <!-- 详细测试结果 -->
                    <div v-if="result.details && result.details.length > 0" class="details-section">
                      <h4>详细测试结果</h4>
                      <el-table :data="result.details" size="small" stripe>
                        <el-table-column prop="sequence" label="序号" width="80" />
                        <el-table-column prop="status" label="状态" width="100">
                          <template #default="scope">
                            <el-tag :type="scope.row.success ? 'success' : 'danger'" size="small">
                              {{ scope.row.success ? '成功' : '失败' }}
                            </el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="time" label="响应时间" width="120">
                          <template #default="scope">
                            {{ scope.row.success ? scope.row.time + 'ms' : '-' }}
                          </template>
                        </el-table-column>
                        <el-table-column prop="error" label="错误信息" min-width="200">
                          <template #default="scope">
                            {{ scope.row.error || '-' }}
                          </template>
                        </el-table-column>
                      </el-table>
                    </div>
                  </div>
                </el-card>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Monitor, Connection, Search, Position, InfoFilled } from '@element-plus/icons-vue'
import { networkTest } from '../api/network'

// IPv6地址验证函数
const isValidIPv6 = (ip) => {
  const ipv6Regex = /^(([0-9a-fA-F]{1,4}:){7,7}[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,7}:|([0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,5}(:[0-9a-fA-F]{1,4}){1,2}|([0-9a-fA-F]{1,4}:){1,4}(:[0-9a-fA-F]{1,4}){1,3}|([0-9a-fA-F]{1,4}:){1,3}(:[0-9a-fA-F]{1,4}){1,4}|([0-9a-fA-F]{1,4}:){1,2}(:[0-9a-fA-F]{1,4}){1,5}|[0-9a-fA-F]{1,4}:((:[0-9a-fA-F]{1,4}){1,6})|:((:[0-9a-fA-F]{1,4}){1,7}|:)|fe80:(:[0-9a-fA-F]{0,4}){0,4}%[0-9a-zA-Z]{1,}|::(ffff(:0{1,4}){0,1}:){0,1}((25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9])\.){3,3}(25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9])|([0-9a-fA-F]{1,4}:){1,4}:((25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9])\.){3,3}(25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9]))$/
  return ipv6Regex.test(ip)
}

// IPv4地址验证函数
const isValidIPv4 = (ip) => {
  const ipv4Regex = /^(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$/
  return ipv4Regex.test(ip)
}

// 检测IP地址类型
const getIPType = (ip) => {
  if (isValidIPv4(ip)) return 'IPv4'
  if (isValidIPv6(ip)) return 'IPv6'
  return 'Domain'
}

export default {
  name: 'NetworkTest',
  components: {
    Monitor,
    Connection,
    Search,
    Position,
    InfoFilled
  },
  setup() {
    const activeTab = ref('ping')
    
    // Ping测试相关
    const pingForm = reactive({
      hosts: '',
      count: 4,
      timeout: 3
    })
    const pingLoading = ref(false)
    const pingResults = ref([])
    
    // 端口扫描相关
    const portForm = reactive({
      host: '',
      mode: 'common',
      startPort: 1,
      endPort: 200,
      customPorts: '',
      timeout: 3
    })
    const portLoading = ref(false)
    const portScanResult = ref(null)
    const portEventSource = ref(null)
    const portFilter = ref('all') // 端口筛选: all, open, closed
    
    // 路由追踪相关
    const traceForm = reactive({
      host: '',
      maxHops: 30,
      timeout: 5
    })
    const traceLoading = ref(false)
    const traceResult = ref(null)
    const traceProgress = ref(0)
    const traceEventSource = ref(null)
    
    // TCPing测试相关
    const tcpingForm = reactive({
      host: '',
      port: 80,
      count: 4,
      timeout: 3
    })
    const tcpingLoading = ref(false)
    const tcpingResults = ref([])
    const tcpingEventSource = ref(null)
    
    // 常用端口列表
    const commonPorts = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3389, 5432, 3306, 1433, 6379, 27017, 8080, 8443]
    
    // Ping测试
    const startPing = async () => {
      if (!pingForm.hosts.trim()) {
        ElMessage.warning('请输入目标主机')
        return
      }
      
      const hosts = pingForm.hosts.split('\n').filter(host => host.trim())
      if (hosts.length === 0) {
        ElMessage.warning('请输入有效的主机地址')
        return
      }
      
      pingLoading.value = true
      pingResults.value = []
      
      try {
        // 为每个主机启动流式Ping测试
        const { pingStream } = await import('../api/network')
        
        for (const host of hosts) {
          const hostResult = {
            host: host,
            status: 'running',
            packets_sent: 0,
            packets_received: 0,
            packet_loss: 0,
            avg_time: 0,
            min_time: 0,
            max_time: 0,
            details: []
          }
          
          pingResults.value.push(hostResult)
          const hostIndex = pingResults.value.length - 1
          
          pingStream(
            host,
            pingForm.count,
            pingForm.timeout,
            // onMessage
            (data) => {
              if (data.type === 'start') {
                ElMessage.info(`开始Ping ${data.host}`)
              } else if (data.type === 'ping') {
                pingResults.value[hostIndex].details.push(data.data)
                pingResults.value[hostIndex].packets_sent = data.progress
              }
            },
            // onError
            (error) => {
              pingResults.value[hostIndex].status = 'error'
              pingResults.value[hostIndex].message = error
              ElMessage.error(`Ping ${host} 失败: ${error}`)
            },
            // onComplete
            (data) => {
              Object.assign(pingResults.value[hostIndex], data.summary)
              pingResults.value[hostIndex].status = 'completed'
              ElMessage.success(`Ping ${host} 完成`)
            }
          )
        }
        
      } catch (error) {
        ElMessage.error(error.message || 'Ping测试失败')
      } finally {
        // 等待所有测试完成
        setTimeout(() => {
          pingLoading.value = false
        }, pingForm.count * pingForm.timeout * 1000 + 2000)
      }
    }
    
    // 端口扫描
    const startPortScan = async () => {
      if (!portForm.host.trim()) {
        ElMessage.warning('请输入目标主机')
        return
      }
      
      let ports = []
      if (portForm.mode === 'common') {
        ports = commonPorts
      } else if (portForm.mode === 'range') {
        if (portForm.startPort > portForm.endPort) {
          ElMessage.warning('起始端口不能大于结束端口')
          return
        }
        const portCount = portForm.endPort - portForm.startPort + 1
        if (portCount > 200) {
          ElMessage.warning(`端口范围过大，最多支持200个端口，当前范围包含${portCount}个端口`)
          return
        }
        for (let i = portForm.startPort; i <= portForm.endPort; i++) {
          ports.push(i)
        }
      } else if (portForm.mode === 'custom') {
        if (!portForm.customPorts.trim()) {
          ElMessage.warning('请输入自定义端口')
          return
        }
        try {
          ports = portForm.customPorts.split(',').map(p => parseInt(p.trim())).filter(p => p > 0 && p <= 65535)
          if (ports.length === 0) {
            ElMessage.warning('请输入有效的端口号')
            return
          }
          if (ports.length > 200) {
            ElMessage.warning(`自定义端口数量过多，最多支持200个端口，当前输入${ports.length}个端口`)
            return
          }
        } catch (error) {
          ElMessage.warning('端口格式错误')
          return
        }
      }
      
      portLoading.value = true
      portScanResult.value = {
        host: portForm.host,
        total_ports: ports.length,
        open_ports: 0,
        closed_ports: 0,
        error_ports: 0,
        results: []
      }
      
      try {
        const { portScanStream } = await import('../api/network')
        
        portEventSource.value = portScanStream(
          portForm.host,
          ports,
          portForm.timeout,
          20, // maxThreads
          // onMessage
          (data) => {
            if (data.type === 'start') {
              ElMessage.info(`开始扫描 ${data.host} 的 ${data.total_ports} 个端口`)
            } else if (data.type === 'port') {
              portScanResult.value.results.push(data.data)
              // 更新统计信息
              if (data.data.status === 'open') {
                portScanResult.value.open_ports++
              } else if (data.data.status === 'closed') {
                portScanResult.value.closed_ports++
              } else if (data.data.status === 'error') {
                portScanResult.value.error_ports++
              }
            }
          },
          // onError
          (error) => {
            ElMessage.error(`端口扫描失败: ${error}`)
            portLoading.value = false
            portEventSource.value = null
          },
          // onComplete
          (data) => {
            portScanResult.value = data.summary
            ElMessage.success('端口扫描完成')
            portLoading.value = false
            portEventSource.value = null
          }
        )
        
      } catch (error) {
        ElMessage.error(error.message || '端口扫描失败')
        portLoading.value = false
      }
    }
    
    // 路由追踪
    const startTraceroute = async () => {
      if (!traceForm.host.trim()) {
        ElMessage.warning('请输入目标主机')
        return
      }
      
      // 如果已有连接，先关闭
      if (traceEventSource.value) {
        traceEventSource.value.close()
      }
      
      traceLoading.value = true
      traceProgress.value = 0
      traceResult.value = {
        host: traceForm.host,
        max_hops: traceForm.maxHops,
        hops: []
      }
      
      try {
        const { tracerouteStream } = await import('../api/network')
        traceEventSource.value = tracerouteStream(
          traceForm.host,
          traceForm.maxHops,
          traceForm.timeout,
          // onMessage
          (data) => {
            if (data.type === 'start') {
              ElMessage.info(`开始追踪路由到 ${data.host}`)
            } else if (data.type === 'hop') {
              traceResult.value.hops.push(data.data)
              traceProgress.value = Math.round((data.data.hop / traceForm.maxHops) * 100)
            }
          },
          // onError
          (error) => {
            ElMessage.error(error || '路由追踪失败')
            traceLoading.value = false
          },
          // onComplete
          (data) => {
            ElMessage.success('路由追踪完成')
            traceLoading.value = false
            traceProgress.value = 100
          }
        )
      } catch (error) {
        ElMessage.error(error.message || '路由追踪失败')
        traceLoading.value = false
      }
    }
    
    // 停止路由追踪
    const stopTraceroute = () => {
      if (traceEventSource.value) {
        traceEventSource.value.close()
        traceEventSource.value = null
      }
      traceLoading.value = false
      ElMessage.info('已停止路由追踪')
    }
    
    // 清空结果
    const clearPingResults = () => {
      pingResults.value = []
    }
    
    const clearPortResults = () => {
      if (portEventSource.value) {
        portEventSource.value.close()
        portEventSource.value = null
      }
      portScanResult.value = null
      portFilter.value = 'all'
    }
    
    // 停止端口扫描
    const stopPortScan = async () => {
      if (portEventSource.value) {
        // 如果有会话ID，调用后端停止接口
        if (portEventSource.value.sessionId) {
          try {
            const { stopPortScan: stopPortScanAPI } = await import('../api/network')
            await stopPortScanAPI(portEventSource.value.sessionId)
            ElMessage.info('已停止端口扫描')
          } catch (error) {
            ElMessage.warning('停止扫描请求失败，但已关闭前端连接')
          }
        }
        
        portEventSource.value.close()
        portEventSource.value = null
      }
      portLoading.value = false
    }
    
    const clearTraceResults = () => {
      if (traceEventSource.value) {
        traceEventSource.value.close()
        traceEventSource.value = null
      }
      traceResult.value = null
      traceProgress.value = 0
    }
    
    // 计算端口范围数量
    const getPortRangeCount = () => {
      if (portForm.startPort && portForm.endPort && portForm.startPort <= portForm.endPort) {
        return portForm.endPort - portForm.startPort + 1
      }
      return 0
    }
    
    // 筛选端口扫描结果
    const filteredPortResults = computed(() => {
      if (!portScanResult.value || !portScanResult.value.results) {
        return []
      }
      
      const results = portScanResult.value.results
      switch (portFilter.value) {
        case 'open':
          return results.filter(result => result.status === 'open')
        case 'closed':
          return results.filter(result => result.status === 'closed')
        default:
          return results
      }
    })
    
    // 获取状态类型
    const getStatusType = (status) => {
      switch (status) {
        case 'success': return 'success'
        case 'failed': return 'danger'
        case 'timeout': return 'warning'
        default: return 'info'
      }
    }
    
    // 获取状态文本
    const getStatusText = (status) => {
      switch (status) {
        case 'success': return '成功'
        case 'failed': return '失败'
        case 'timeout': return '超时'
        default: return '未知'
      }
    }
    
    // TCPing测试
    const startTcping = async () => {
      if (!tcpingForm.host.trim()) {
        ElMessage.warning('请输入目标主机')
        return
      }
      
      if (!tcpingForm.port || tcpingForm.port < 1 || tcpingForm.port > 65535) {
        ElMessage.warning('请输入有效的端口号(1-65535)')
        return
      }
      
      tcpingLoading.value = true
      tcpingResults.value = []
      
      try {
        // 启动流式TCPing测试
        const { tcpingStream } = await import('../api/network')
        
        const tcpingResult = {
          host: tcpingForm.host,
          port: tcpingForm.port,
          status: 'running',
          success: false,
          success_count: 0,
          total_count: 0,
          success_rate: 0,
          avg_time: 0,
          min_time: 0,
          max_time: 0,
          details: []
        }
        
        tcpingResults.value.push(tcpingResult)
        const resultIndex = tcpingResults.value.length - 1
        
        tcpingEventSource.value = tcpingStream(
          tcpingForm.host,
          tcpingForm.port,
          tcpingForm.count,
          tcpingForm.timeout,
          // onMessage
          (data) => {
            if (data.type === 'start') {
              tcpingResults.value[resultIndex].status = 'running'
            } else if (data.type === 'tcping') {
              // 更新详细结果
              tcpingResults.value[resultIndex].details.push({
                sequence: data.sequence,
                success: data.success,
                time: data.time,
                error: data.error
              })
            }
          },
          // onError
          (error) => {
            ElMessage.error(`TCPing测试失败: ${error}`)
            tcpingResults.value[resultIndex].status = 'error'
            tcpingLoading.value = false
          },
          // onComplete
          (data) => {
            // 更新最终统计结果
            tcpingResults.value[resultIndex] = {
              ...tcpingResults.value[resultIndex],
              status: data.success ? 'success' : 'failed',
              success: data.success,
              success_count: data.success_count,
              total_count: data.total_count,
              success_rate: data.success_rate,
              avg_time: data.avg_time,
              min_time: data.min_time,
              max_time: data.max_time
            }
            tcpingLoading.value = false
            tcpingEventSource.value = null
          }
        )
        
      } catch (error) {
        ElMessage.error(`TCPing测试失败: ${error.message}`)
        tcpingLoading.value = false
      }
    }
    
    // 清空TCPing结果
    const clearTcpingResults = () => {
      tcpingResults.value = []
      if (tcpingEventSource.value) {
        tcpingEventSource.value.close()
        tcpingEventSource.value = null
      }
    }
    
    return {
      activeTab,
      pingForm,
      pingLoading,
      pingResults,
      portForm,
      portLoading,
      portScanResult,
      traceForm,
      traceLoading,
      traceResult,
      traceProgress,
      tcpingForm,
      tcpingLoading,
      tcpingResults,
      startPing,
      startPortScan,
      startTraceroute,
      startTcping,
      stopTraceroute,
      clearPingResults,
      clearPortResults,
      clearTraceResults,
      clearTcpingResults,
      stopPortScan,
      getPortRangeCount,
      filteredPortResults,
      portFilter,
      getStatusType,
      getStatusText,
      getIPType,
      isValidIPv4,
      isValidIPv6
    }
  }
}
</script>

<style scoped>
.network-test {
  padding: 20px;
}

.main-card {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
}

.tab-content {
  padding: 20px 0;
}

.unit {
  margin-left: 8px;
  color: #909399;
}

.results-section {
  margin-top: 30px;
}

.results-section h3 {
  margin-bottom: 20px;
  color: #303133;
}

.ping-result {
  margin-bottom: 20px;
}

.result-card {
  border-left: 4px solid #dcdfe6;
}

.result-card.success {
  border-left-color: #67c23a;
}

.result-card.failed {
  border-left-color: #f56c6c;
}

.result-card.timeout {
  border-left-color: #e6a23c;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.result-header h4 {
  margin: 0;
  color: #303133;
}

.result-stats {
  display: flex;
  gap: 20px;
  margin-bottom: 15px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-item .label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.stat-item .value {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.ping-details {
  margin-top: 15px;
}

.detail-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 10px;
}

.detail-item {
  padding: 8px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 14px;
}

.detail-item .success {
  color: #67c23a;
  font-weight: 600;
}

.detail-item .failed {
  color: #f56c6c;
  font-weight: 600;
}

.scan-summary {
  margin-bottom: 20px;
}

.summary-stats {
  display: flex;
  gap: 30px;
  flex-wrap: wrap;
}

.summary-stats .stat-item {
  flex-direction: row;
  gap: 8px;
}

.summary-stats .value.success {
  color: #67c23a;
  font-weight: 600;
}

.trace-header {
  margin-bottom: 20px;
}

.trace-header h4 {
  margin: 0;
  color: #303133;
}

.time-item {
  margin-right: 8px;
  padding: 2px 6px;
  background: #f0f0f0;
  border-radius: 3px;
  font-size: 12px;
}

.host-info {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.host-info h4 {
  margin: 0;
  word-break: break-all;
  max-width: 300px;
}

.ip-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.ip-address {
  word-break: break-all;
  font-family: 'Courier New', monospace;
  font-size: 13px;
}

.port-range-input {
  display: flex;
  align-items: center;
  gap: 10px;
}

.port-limit-hint {
  margin-top: 8px;
  padding: 8px 12px;
  background: #f0f9ff;
  border: 1px solid #e1f5fe;
  border-radius: 4px;
  color: #0288d1;
}

.port-limit-hint .el-icon {
  margin-right: 4px;
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 15px;
}

.results-header h3 {
  margin: 0;
  color: #303133;
}

.filter-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

@media (max-width: 768px) {
  .network-test {
    padding: 10px;
  }
  
  .result-stats {
    flex-wrap: wrap;
    gap: 10px;
  }
  
  .summary-stats {
    gap: 15px;
  }
  
  .detail-list {
    grid-template-columns: 1fr;
  }
  
  .results-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .port-range-input {
    flex-direction: column;
    gap: 5px;
  }
}
</style>
