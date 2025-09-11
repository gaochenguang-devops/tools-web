<template>
  <div class="ip-contains">
    <el-card class="main-card">
      <template #header>
        <div class="card-header">
          <el-icon><Search /></el-icon>
          <span>IP地址包含计算器</span>
        </div>
      </template>

      <el-tabs v-model="activeTab" type="border-card">
        <!-- IP包含检查 -->
        <el-tab-pane label="IP包含检查" name="ip-contains">
          <div class="tab-content">
            <el-form @submit.prevent="handleNetworkContainsCheck" class="page-form" label-width="120px">
              <el-form-item label="网段地址">
                <el-input
                  v-model="ipContainsForm.network"
                  placeholder="请输入网段地址，支持CIDR格式，如：192.168.1.0/24 或 2001:db8::/32"
                />
              </el-form-item>
              <el-form-item label="IP地址">
                <el-input
                  v-model="ipContainsForm.ip"
                  placeholder="请输入要检查的IP地址，如：192.168.1.100 或 2001:db8::1"
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleIpContainsCheck" :loading="ipContainsLoading">
                  检查包含关系
                  <el-icon><Search /></el-icon>
                </el-button>
                <el-button @click="clearIpContainsResult">清空结果</el-button>
              </el-form-item>
            </el-form>

            <!-- IP包含检查结果 -->
            <div v-if="ipContainsResult" class="results-section">
              <h3>检查结果</h3>
              <el-card :class="['result-card', ipContainsResult.contains ? 'success' : 'failed']">
                <div class="result-header">
                  <div class="result-title">
                    <h4>{{ ipContainsResult.ip }} {{ ipContainsResult.contains ? '包含在' : '不包含在' }} {{ ipContainsResult.network }}</h4>
                  </div>
                  <div class="result-status">
                    <el-tag :type="ipContainsResult.contains ? 'success' : 'danger'" size="large">
                      {{ ipContainsResult.contains ? '包含' : '不包含' }}
                    </el-tag>
                  </div>
                </div>

                <div v-if="ipContainsResult.success" class="result-details">
                  <div class="info-grid">
                    <div class="info-section">
                      <h4>网段信息</h4>
                      <div class="info-item">
                        <span class="label">网络地址:</span>
                        <span class="value">{{ ipContainsResult.network_info.network }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">广播地址:</span>
                        <span class="value">{{ ipContainsResult.network_info.broadcast }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">子网掩码:</span>
                        <span class="value">{{ ipContainsResult.network_info.netmask }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">前缀长度:</span>
                        <span class="value">/{{ ipContainsResult.network_info.prefix_length }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">IP版本:</span>
                        <span class="value">{{ ipContainsResult.network_info.version }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">总地址数:</span>
                        <span class="value">{{ formatNumber(ipContainsResult.network_info.total_addresses) }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">可用地址数:</span>
                        <span class="value">{{ formatNumber(ipContainsResult.network_info.usable_addresses) }}</span>
                      </div>
                    </div>

                    <div class="info-section">
                      <h4>IP地址信息</h4>
                      <div class="info-item">
                        <span class="label">地址:</span>
                        <span class="value">{{ ipContainsResult.ip_info.address }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">版本:</span>
                        <span class="value">{{ ipContainsResult.ip_info.version }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">私有地址:</span>
                        <span class="value">{{ ipContainsResult.ip_info.is_private ? '是' : '否' }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">全球地址:</span>
                        <span class="value">{{ ipContainsResult.ip_info.is_global ? '是' : '否' }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">回环地址:</span>
                        <span class="value">{{ ipContainsResult.ip_info.is_loopback ? '是' : '否' }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">组播地址:</span>
                        <span class="value">{{ ipContainsResult.ip_info.is_multicast ? '是' : '否' }}</span>
                      </div>
                    </div>
                  </div>
                </div>

                <div v-if="!ipContainsResult.success" class="error-message">
                  <el-alert :title="ipContainsResult.error" type="error" show-icon />
                </div>
              </el-card>
            </div>
          </div>
        </el-tab-pane>

        <!-- 网段包含检查 -->
        <el-tab-pane label="网段包含检查" name="network-contains">
          <div class="tab-content">
            <el-form :model="networkContainsForm" label-width="120px">
              <el-form-item label="父网段">
                <el-input
                  v-model="networkContainsForm.parentNetwork"
                  placeholder="请输入父网段，如：192.168.0.0/16 或 2001:db8::/32"
                />
              </el-form-item>
              <el-form-item label="子网段">
                <el-input
                  v-model="networkContainsForm.childNetwork"
                  placeholder="请输入子网段，如：192.168.1.0/24 或 2001:db8:1::/48"
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleNetworkContainsCheck" :loading="networkContainsLoading">
                  <el-icon><Search /></el-icon>
                  检查网段关系
                </el-button>
                <el-button @click="clearNetworkContainsResult">清空结果</el-button>
              </el-form-item>
            </el-form>

            <!-- 网段包含检查结果 -->
            <div v-if="networkContainsResult" class="results-section">
              <h3>网段关系检查结果</h3>
              <el-card :class="['result-card', getRelationshipClass(networkContainsResult.relationship)]">
                <div class="result-header">
                  <div class="result-title">
                    <h4>{{ networkContainsResult.parent_network }} 与 {{ networkContainsResult.child_network }}</h4>
                  </div>
                  <div class="result-status">
                    <el-tag :type="getRelationshipTagType(networkContainsResult.relationship)" size="large">
                      {{ getRelationshipText(networkContainsResult.relationship) }}
                    </el-tag>
                  </div>
                </div>

                <div v-if="networkContainsResult.success" class="result-details">
                  <div class="info-grid">
                    <div class="info-section">
                      <h4>父网段信息</h4>
                      <div class="info-item">
                        <span class="label">网络地址:</span>
                        <span class="value">{{ networkContainsResult.parent_info.network }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">广播地址:</span>
                        <span class="value">{{ networkContainsResult.parent_info.broadcast }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">子网掩码:</span>
                        <span class="value">{{ networkContainsResult.parent_info.netmask }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">前缀长度:</span>
                        <span class="value">/{{ networkContainsResult.parent_info.prefix_length }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">总地址数:</span>
                        <span class="value">{{ formatNumber(networkContainsResult.parent_info.total_addresses) }}</span>
                      </div>
                    </div>

                    <div class="info-section">
                      <h4>子网段信息</h4>
                      <div class="info-item">
                        <span class="label">网络地址:</span>
                        <span class="value">{{ networkContainsResult.child_info.network }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">广播地址:</span>
                        <span class="value">{{ networkContainsResult.child_info.broadcast }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">子网掩码:</span>
                        <span class="value">{{ networkContainsResult.child_info.netmask }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">前缀长度:</span>
                        <span class="value">/{{ networkContainsResult.child_info.prefix_length }}</span>
                      </div>
                      <div class="info-item">
                        <span class="label">总地址数:</span>
                        <span class="value">{{ formatNumber(networkContainsResult.child_info.total_addresses) }}</span>
                      </div>
                    </div>
                  </div>
                </div>

                <div v-if="!networkContainsResult.success" class="error-message">
                  <el-alert :title="networkContainsResult.error" type="error" show-icon />
                </div>
              </el-card>
            </div>
          </div>
        </el-tab-pane>

        <!-- 批量比较 -->
        <el-tab-pane label="批量比较" name="batch-compare">
          <div class="tab-content">
            <el-form :model="batchCompareForm" label-width="120px">
              <el-form-item label="比较模式">
                <el-radio-group v-model="batchCompareForm.mode">
                  <el-radio value="ip-network">IP地址与网段比较</el-radio>
                  <el-radio value="network-network">网段与网段比较</el-radio>
                </el-radio-group>
              </el-form-item>
              
              <!-- IP地址与网段比较模式 -->
              <template v-if="batchCompareForm.mode === 'ip-network'">
                <el-form-item label="网段列表">
                  <el-input
                    v-model="batchCompareForm.networks"
                    type="textarea"
                    :rows="6"
                    placeholder="请输入网段列表，每行一个&#10;支持IPv4和IPv6格式&#10;例如：&#10;192.168.1.0/24&#10;10.0.0.0/8&#10;2001:db8::/32"
                  />
                </el-form-item>
                <el-form-item label="IP地址列表">
                  <el-input
                    v-model="batchCompareForm.ips"
                    type="textarea"
                    :rows="6"
                    placeholder="请输入IP地址列表，每行一个&#10;支持IPv4和IPv6地址&#10;例如：&#10;192.168.1.100&#10;10.0.0.1&#10;2001:db8::1"
                  />
                </el-form-item>
              </template>
              
              <!-- 网段与网段比较模式 -->
              <template v-if="batchCompareForm.mode === 'network-network'">
                <el-form-item label="父网段列表">
                  <el-input
                    v-model="batchCompareForm.parentNetworks"
                    type="textarea"
                    :rows="6"
                    placeholder="请输入父网段列表，每行一个&#10;支持IPv4和IPv6格式&#10;例如：&#10;192.168.0.0/16&#10;10.0.0.0/8&#10;2001:db8::/32"
                  />
                </el-form-item>
                <el-form-item label="子网段列表">
                  <el-input
                    v-model="batchCompareForm.childNetworks"
                    type="textarea"
                    :rows="6"
                    placeholder="请输入子网段列表，每行一个&#10;支持IPv4和IPv6格式&#10;例如：&#10;192.168.1.0/24&#10;10.1.0.0/16&#10;2001:db8:1::/48"
                  />
                </el-form-item>
              </template>
              
              <el-form-item>
                <el-button type="primary" @click="handleBatchCompare" :loading="batchCompareLoading">
                  <el-icon><Search /></el-icon>
                  开始批量比较
                </el-button>
                <el-button @click="clearBatchCompareResult">清空结果</el-button>
              </el-form-item>
            </el-form>

            <!-- 批量比较结果 -->
            <div v-if="batchCompareResult" class="results-section">
              <h3>批量比较结果</h3>
              
              <!-- 统计信息 -->
              <el-card class="stats-card">
                <div class="stats-grid">
                  <!-- IP与网段比较模式的统计 -->
                  <template v-if="batchCompareForm.mode === 'ip-network'">
                    <div class="stat-item">
                      <span class="label">网段数量:</span>
                      <span class="value">{{ batchCompareResult.statistics.total_networks }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">IP地址数量:</span>
                      <span class="value">{{ batchCompareResult.statistics.total_ips }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">总比较次数:</span>
                      <span class="value">{{ batchCompareResult.statistics.total_comparisons }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">包含次数:</span>
                      <span class="value">{{ batchCompareResult.statistics.contains_count }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">包含率:</span>
                      <span class="value">{{ batchCompareResult.statistics.contains_rate }}%</span>
                    </div>
                  </template>
                  
                  <!-- 网段与网段比较模式的统计 -->
                  <template v-if="batchCompareForm.mode === 'network-network'">
                    <div class="stat-item">
                      <span class="label">父网段数量:</span>
                      <span class="value">{{ batchCompareResult.statistics?.total_parent_networks || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">子网段数量:</span>
                      <span class="value">{{ batchCompareResult.statistics?.total_child_networks || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">总比较次数:</span>
                      <span class="value">{{ batchCompareResult.statistics?.total_comparisons || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">包含关系:</span>
                      <span class="value">{{ batchCompareResult.statistics?.contains_count || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">被包含关系:</span>
                      <span class="value">{{ batchCompareResult.statistics?.contained_by_count || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">相等关系:</span>
                      <span class="value">{{ batchCompareResult.statistics?.equal_count || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">重叠关系:</span>
                      <span class="value">{{ batchCompareResult.statistics?.overlaps_count || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">分离关系:</span>
                      <span class="value">{{ batchCompareResult.statistics?.separate_count || 0 }}</span>
                    </div>
                  </template>
                  
                  <div class="stat-item">
                    <span class="label">成功率:</span>
                    <span class="value">{{ batchCompareResult.statistics?.success_rate || 0 }}%</span>
                  </div>
                </div>
              </el-card>

              <!-- 比较结果 -->
              <el-card class="result-card">
                <template #header>
                  <div class="result-header">
                    <el-icon><Grid /></el-icon>
                    <span v-if="batchCompareForm.mode === 'ip-network'">
                      IP包含关系结果 ({{ batchCompareResult.statistics?.total_comparisons || 0 }}次比较)
                    </span>
                    <span v-else>
                      网段包含关系结果 ({{ batchCompareResult.statistics?.total_comparisons || 0 }}次比较)
                    </span>
                    <div class="header-actions">
                      <el-button size="small" type="success" plain @click="exportResults">
                        <el-icon><CopyDocument /></el-icon>
                        导出结果
                      </el-button>
                    </div>
                  </div>
                </template>
                
                <div class="result-container">
                  <!-- IP与网段比较模式的详细结果表格 -->
                  <template v-if="batchCompareForm.mode === 'ip-network'">
                    <el-table 
                      :data="detailedIpResults" 
                      border 
                      stripe 
                      :table-layout="'auto'" 
                      style="min-width: 600px;"
                      max-height="500"
                    >
                      <el-table-column prop="network" label="网段" min-width="180" show-overflow-tooltip>
                        <template #default="scope">
                          <div class="network-cell">{{ scope.row.network }}</div>
                        </template>
                      </el-table-column>
                      <el-table-column prop="ip" label="IP地址" min-width="150" show-overflow-tooltip>
                        <template #default="scope">
                          <div class="ip-cell">{{ scope.row.ip }}</div>
                        </template>
                      </el-table-column>
                      <el-table-column prop="contains" label="包含关系" width="120" align="center">
                        <template #default="scope">
                          <el-tag 
                            :type="scope.row.contains ? 'success' : 'danger'"
                            size="small"
                          >
                            {{ scope.row.contains ? '包含' : '不包含' }}
                          </el-tag>
                        </template>
                      </el-table-column>
                      <el-table-column prop="ip_type" label="IP类型" width="100" align="center">
                        <template #default="scope">
                          <el-tag 
                            :type="scope.row.ip_type === 'IPv4' ? 'success' : 'warning'"
                            size="small"
                          >
                            {{ scope.row.ip_type }}
                          </el-tag>
                        </template>
                      </el-table-column>
                      <el-table-column prop="network_info" label="网段信息" min-width="200" show-overflow-tooltip>
                        <template #default="scope">
                          <div class="network-info-cell">{{ scope.row.network_info }}</div>
                        </template>
                      </el-table-column>
                    </el-table>
                  </template>
                  
                  <!-- 网段与网段比较模式的详细结果表格 -->
                  <template v-if="batchCompareForm.mode === 'network-network'">
                    <el-table 
                      :data="detailedNetworkResults" 
                      border 
                      stripe 
                      :table-layout="'auto'" 
                      style="min-width: 800px;"
                      max-height="500"
                    >
                      <el-table-column prop="parent_network" label="父网段" min-width="180" show-overflow-tooltip>
                        <template #default="scope">
                          <div class="parent-network-cell">{{ scope.row.parent_network }}</div>
                        </template>
                      </el-table-column>
                      <el-table-column prop="child_network" label="子网段" min-width="180" show-overflow-tooltip>
                        <template #default="scope">
                          <div class="child-network-cell">{{ scope.row.child_network }}</div>
                        </template>
                      </el-table-column>
                      <el-table-column prop="relationship" label="包含关系" width="120" align="center">
                        <template #default="scope">
                          <el-tag 
                            :type="getRelationshipTagType(scope.row.relationship)"
                            size="small"
                          >
                            {{ getRelationshipText(scope.row.relationship) }}
                          </el-tag>
                        </template>
                      </el-table-column>
                      <el-table-column prop="ip_type" label="IP类型" width="100" align="center">
                        <template #default="scope">
                          <el-tag 
                            :type="scope.row.ip_type === 'IPv4' ? 'success' : 'warning'"
                            size="small"
                          >
                            {{ scope.row.ip_type }}
                          </el-tag>
                        </template>
                      </el-table-column>
                      <el-table-column prop="overlaps" label="是否重叠" width="100" align="center">
                        <template #default="scope">
                          <el-tag 
                            :type="scope.row.overlaps ? 'warning' : 'info'"
                            size="small"
                          >
                            {{ scope.row.overlaps ? '重叠' : '不重叠' }}
                          </el-tag>
                        </template>
                      </el-table-column>
                      <el-table-column prop="description" label="关系描述" min-width="200" show-overflow-tooltip>
                        <template #default="scope">
                          <div class="description-cell">{{ scope.row.description }}</div>
                        </template>
                      </el-table-column>
                    </el-table>
                  </template>
                </div>
              </el-card>

              <!-- 错误信息 -->
              <div v-if="batchCompareResult.errors && batchCompareResult.errors.length > 0" class="errors-section">
                <el-card class="errors-card">
                  <template #header>
                    <span>错误信息 ({{ batchCompareResult.errors.length }})</span>
                  </template>
                  <div class="errors-list">
                    <div v-for="(error, index) in batchCompareResult.errors" :key="index" class="error-item">
                      <el-alert 
                        :title="`${error.network} - ${error.ip}: ${error.error}`" 
                        type="error" 
                        show-icon 
                        :closable="false"
                      />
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
import { Grid, CopyDocument, Search } from '@element-plus/icons-vue'
import { checkIpContains, checkNetworkContains, batchCompareIp, batchCompareNetwork } from '../api/ip'

export default {
  name: 'IpContains',
  components: {
    Grid,
    CopyDocument,
    Search
  },
  setup() {
    // ==================== 响应式数据 ====================
    const activeTab = ref('ip-contains')
    
    // IP包含检查表单
    const ipContainsForm = reactive({
      network: '',
      ip: ''
    })
    const ipContainsLoading = ref(false)
    const ipContainsResult = ref(null)
    
    // 网段包含检查表单
    const networkContainsForm = reactive({
      parentNetwork: '',
      childNetwork: ''
    })
    const networkContainsLoading = ref(false)
    const networkContainsResult = ref(null)
    
    // 批量比较表单
    const batchCompareForm = reactive({
      mode: 'ip-network',
      networks: '',
      ips: '',
      parentNetworks: '',
      childNetworks: ''
    })
    const batchCompareLoading = ref(false)
    const batchCompareResult = ref(null)
    
    // ==================== 计算属性 ====================
    // 获取详细的IP比较结果
    const detailedIpResults = computed(() => {
      if (!batchCompareResult.value?.comparison_matrix) return []
      
      const results = []
      batchCompareResult.value.comparison_matrix.forEach(networkRow => {
        networkRow.ip_results?.forEach((result) => {
          if (result.ip) {
            results.push({
              network: networkRow.network,
              ip: result.ip,
              contains: result.contains || false,
              ip_type: result.ip.includes(':') ? 'IPv6' : 'IPv4',
              network_info: `网段: ${networkRow.network}`,
              success: result.success || false,
              error: result.error || null
            })
          }
        })
      })
      return results
    })
    
    // 获取详细的网段比较结果
    const detailedNetworkResults = computed(() => {
      if (!batchCompareResult.value?.comparison_matrix) return []
      
      const results = []
      batchCompareResult.value.comparison_matrix.forEach(parentRow => {
        parentRow.child_results?.forEach((result, index) => {
          const childNetwork = batchCompareResult.value.child_networks?.[index]
          if (childNetwork) {
            const relationship = result.relationship || 'unknown'
            let description = ''
            
            switch (relationship) {
              case 'contains':
                description = `父网段完全包含子网段`
                break
              case 'contained_by':
                description = `父网段被子网段包含`
                break
              case 'equal':
                description = `父网段与子网段相等`
                break
              case 'overlaps':
                description = `父网段与子网段部分重叠`
                break
              case 'separate':
                description = `父网段与子网段完全分离`
                break
              default:
                description = `关系未知`
            }
            
            results.push({
              parent_network: parentRow.parent_network,
              child_network: childNetwork,
              relationship: relationship,
              ip_type: childNetwork.includes(':') ? 'IPv6' : 'IPv4',
              overlaps: result.overlaps || false,
              contains: result.contains || false,
              description: description,
              success: result.success || false,
              error: result.error || null
            })
          }
        })
      })
      return results
    })
    
    // ==================== API调用方法 ====================
    // IP包含检查
    const handleIpContainsCheck = async () => {
      if (!ipContainsForm.network.trim() || !ipContainsForm.ip.trim()) {
        ElMessage.warning('请输入网段和IP地址')
        return
      }
      
      ipContainsLoading.value = true
      
      try {
        const result = await checkIpContains({
          network: ipContainsForm.network.trim(),
          ip: ipContainsForm.ip.trim()
        })
        
        ipContainsResult.value = result.data
        ElMessage.success('检查完成')
      } catch (error) {
        console.error('IP包含检查失败:', error)
        ElMessage.error(`检查失败: ${error.message || '未知错误'}`)
      } finally {
        ipContainsLoading.value = false
      }
    }
    
    // 网段包含检查
    const handleNetworkContainsCheck = async () => {
      if (!networkContainsForm.parentNetwork.trim()) {
        ElMessage.warning('请输入父网段')
        return
      }
      
      if (!networkContainsForm.childNetwork.trim()) {
        ElMessage.warning('请输入子网段')
        return
      }
      
      networkContainsLoading.value = true
      
      try {
        const result = await checkNetworkContains({
          parent_network: networkContainsForm.parentNetwork.trim(),
          child_network: networkContainsForm.childNetwork.trim()
        })
        
        networkContainsResult.value = result.data
        ElMessage.success('检查完成')
      } catch (error) {
        console.error('网段包含检查失败:', error)
        ElMessage.error(`检查失败: ${error.message || '未知错误'}`)
      } finally {
        networkContainsLoading.value = false
      }
    }
    
    // 批量比较
    const handleBatchCompare = async () => {
      if (batchCompareForm.mode === 'ip-network') {
        await handleIpNetworkBatchCompare()
      } else if (batchCompareForm.mode === 'network-network') {
        await handleNetworkNetworkBatchCompare()
      }
    }
    
    // IP与网段批量比较
    const handleIpNetworkBatchCompare = async () => {
      if (!batchCompareForm.networks.trim()) {
        ElMessage.warning('请输入网段列表')
        return
      }
      
      if (!batchCompareForm.ips.trim()) {
        ElMessage.warning('请输入IP地址列表')
        return
      }
      
      batchCompareLoading.value = true
      
      try {
        const result = await batchCompareIp({
          networks: batchCompareForm.networks.trim().split('\n').filter(line => line.trim()),
          ips: batchCompareForm.ips.trim().split('\n').filter(line => line.trim())
        })
        
        batchCompareResult.value = result.data
        ElMessage.success('IP地址批量比较完成')
      } catch (error) {
        console.error('IP批量比较失败:', error)
        ElMessage.error(`批量比较失败: ${error.message || '未知错误'}`)
      } finally {
        batchCompareLoading.value = false
      }
    }
    
    // 网段与网段批量比较
    const handleNetworkNetworkBatchCompare = async () => {
      if (!batchCompareForm.parentNetworks.trim()) {
        ElMessage.warning('请输入父网段列表')
        return
      }
      
      if (!batchCompareForm.childNetworks.trim()) {
        ElMessage.warning('请输入子网段列表')
        return
      }
      
      batchCompareLoading.value = true
      
      try {
        const result = await batchCompareNetwork({
          parent_networks: batchCompareForm.parentNetworks.trim().split('\n').filter(line => line.trim()),
          child_networks: batchCompareForm.childNetworks.trim().split('\n').filter(line => line.trim())
        })
        
        batchCompareResult.value = result.data
        ElMessage.success('网段批量比较完成')
      } catch (error) {
        console.error('网段批量比较失败:', error)
        ElMessage.error(`批量比较失败: ${error.message || '未知错误'}`)
      } finally {
        batchCompareLoading.value = false
      }
    }
    
    // 清空结果
    const clearIpContainsResult = () => {
      ipContainsResult.value = null
    }
    
    const clearNetworkContainsResult = () => {
      networkContainsResult.value = null
    }
    
    const clearBatchCompareResult = () => {
      batchCompareResult.value = null
    }
    
    // 格式化数字
    const formatNumber = (num) => {
      return new Intl.NumberFormat().format(num)
    }
    
    // 获取关系类型对应的样式类
    const getRelationshipClass = (relationship) => {
      switch (relationship) {
        case 'contains': return 'success'
        case 'contained_by': return 'warning'
        case 'equal': return 'info'
        case 'overlaps': return 'warning'
        case 'separate': return 'failed'
        default: return 'failed'
      }
    }
    
    // 获取关系类型对应的标签类型
    const getRelationshipTagType = (relationship) => {
      switch (relationship) {
        case 'contains': return 'success'
        case 'contained_by': return 'primary'
        case 'equal': return 'info'
        case 'overlaps': return 'warning'
        case 'separate': return 'danger'
        default: return 'danger'
      }
    }
    
    // 获取关系类型的文本描述
    const getRelationshipText = (relationship) => {
      switch (relationship) {
        case 'contains': return '包含'
        case 'contained_by': return '被包含'
        case 'equal': return '相等'
        case 'overlaps': return '重叠'
        case 'separate': return '分离'
        default: return '未知'
      }
    }
    
    // 获取包含关系的标签类型
    const getContainsTagType = (result) => {
      if (!result?.success) return 'danger'
      return result.contains ? 'success' : 'warning'
    }
    
    // 获取包含关系的文本
    const getContainsText = (result) => {
      if (!result?.success) return '错误'
      return result.contains ? '包含' : '不包含'
    }
    
    // 导出结果
    const exportResults = () => {
      if (!batchCompareResult.value) {
        ElMessage.warning('没有可导出的结果')
        return
      }
      
      try {
        let csvContent = 'data:text/csv;charset=utf-8,'
        
        if (batchCompareForm.mode === 'ip-network') {
          // IP与网段比较模式的导出
          csvContent += '网段,IP地址,包含关系,IP类型\n'
          detailedIpResults.value.forEach(row => {
            csvContent += `${row.network},${row.ip},${row.contains ? '包含' : '不包含'},${row.ip_type}\n`
          })
        } else {
          // 网段与网段比较模式的导出
          csvContent += '父网段,子网段,包含关系,IP类型,关系描述\n'
          detailedNetworkResults.value.forEach(row => {
            csvContent += `${row.parent_network},${row.child_network},${getRelationshipText(row.relationship)},${row.ip_type},${row.description}\n`
          })
        }
        
        // 创建下载链接
        const encodedUri = encodeURI(csvContent)
        const link = document.createElement('a')
        link.setAttribute('href', encodedUri)
        link.setAttribute('download', `ip_contains_comparison_${Date.now()}.csv`)
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        
        ElMessage.success('结果已导出')
      } catch (error) {
        console.error('导出失败:', error)
        ElMessage.error('导出失败')
      }
    }

    // ==================== 返回组件接口 ====================
    return {
      // 响应式数据
      activeTab,
      ipContainsForm,
      ipContainsLoading,
      ipContainsResult,
      networkContainsForm,
      networkContainsLoading,
      networkContainsResult,
      batchCompareForm,
      batchCompareLoading,
      batchCompareResult,
      
      // 计算属性
      detailedIpResults,
      detailedNetworkResults,
      
      // 方法
      handleIpContainsCheck,
      handleNetworkContainsCheck,
      handleBatchCompare,
      clearIpContainsResult,
      clearNetworkContainsResult,
      clearBatchCompareResult,
      getContainsTagType,
      getContainsText,
      getRelationshipTagType,
      getRelationshipText,
      exportResults,
      formatNumber,
      getRelationshipClass
    }
  }
}
</script>

<style scoped>
.ip-contains {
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
  font-size: 16px;
  font-weight: 600;
}

.tab-content {
  padding: 20px 0;
}

.results-section {
  margin-top: 30px;
}

.results-section h3 {
  margin-bottom: 20px;
  color: #303133;
  font-size: 18px;
}

.result-card {
  margin-bottom: 20px;
}

.result-card.success {
  border-left: 4px solid #67c23a;
}

.result-card.failed {
  border-left: 4px solid #f56c6c;
}

.result-card.warning {
  border-left: 4px solid #e6a23c;
}

.result-card.info {
  border-left: 4px solid #409eff;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.result-title h4 {
  margin: 0;
  color: #303133;
  font-size: 16px;
}

.result-details {
  margin-top: 20px;
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
}

.info-section h4 {
  margin: 0 0 15px 0;
  color: #409eff;
  font-size: 14px;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 8px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f5f7fa;
}

.info-item:last-child {
  border-bottom: none;
}

.info-item .label {
  color: #606266;
  font-size: 13px;
  min-width: 100px;
}

.info-item .value {
  color: #303133;
  font-size: 13px;
  font-family: 'Courier New', monospace;
  word-break: break-all;
}

.error-message {
  margin-top: 15px;
}

.stats-card {
  margin-bottom: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-item .label {
  color: #606266;
  font-size: 14px;
}

.stat-item .value {
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

.matrix-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.matrix-container {
  max-height: 500px;
  overflow: auto;
}

.errors-section {
  margin-top: 20px;
}

.errors-list {
  max-height: 300px;
  overflow-y: auto;
}

.error-item {
  margin-bottom: 10px;
}

.error-item:last-child {
  margin-bottom: 0;
}

.matrix-card .result-container {
  overflow-x: auto;
}

.result-container .el-table {
  font-size: 13px;
}

.result-container .el-table .el-table__cell {
  padding: 10px 8px;
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.result-header .el-icon {
  margin-right: 8px;
  color: #409eff;
}

.header-actions {
  display: flex;
  gap: 8px;
}

/* 表格单元格样式 */
.network-cell, .ip-cell, .parent-network-cell, .child-network-cell {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 12px;
  color: #2c3e50;
  word-break: break-all;
}

.network-info-cell, .description-cell {
  font-size: 12px;
  color: #606266;
  line-height: 1.4;
}

.errors-section {
  margin-top: 20px;
}

.errors-list {
  max-height: 300px;
  overflow-y: auto;
}

.error-item {
  margin-bottom: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .result-container .el-table {
    font-size: 11px;
  }
  
  .result-container .el-table .el-table__cell {
    padding: 6px 4px;
  }
  
  .network-cell, .ip-cell, .parent-network-cell, .child-network-cell {
    font-size: 10px;
  }
}

.error-item:last-child {
  margin-bottom: 0;
}

@media (max-width: 768px) {
  .ip-contains {
    padding: 10px;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }
  
  .result-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
</style>
