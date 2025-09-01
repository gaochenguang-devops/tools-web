<template>
  <el-card class="loan-card">
    <template #header>
      <div class="loan-card-header">
        <el-icon><Money /></el-icon>
        贷款信息
      </div>
    </template>

    <el-form :model="form" class="loan-form" label-width="80px" label-position="top">
      <!-- 第一行：贷款基本信息 -->
      <el-row :gutter="24">
        <el-col :xs="24" :sm="8" :md="8">
          <el-form-item label="贷款总额" required>
            <el-input-number 
              v-model="form.totalAmount" 
              :min="1" 
              :max="10000"
              :step="10"
              :precision="2"
              controls-position="right"
              style="width: 100%"
              placeholder="请输入贷款总额">
              <template #append>万元</template>
            </el-input-number>
          </el-form-item>
        </el-col>

        <el-col :xs="24" :sm="8" :md="8">
          <el-form-item label="贷款年限" required>
            <el-input-number 
              v-model="form.loanYears" 
              :min="1" 
              :max="30"
              :step="1"
              controls-position="right"
              style="width: 100%"
              placeholder="请输入贷款年限">
              <template #append>年</template>
            </el-input-number>
          </el-form-item>
        </el-col>

        <el-col :xs="24" :sm="8" :md="8">
          <el-form-item label="年利率" required>
            <el-input-number 
              v-model="form.annualRate" 
              :min="0.1" 
              :max="20"
              :step="0.01"
              :precision="2"
              controls-position="right"
              style="width: 100%"
              placeholder="请输入年利率">
              <template #append>%</template>
            </el-input-number>
          </el-form-item>
        </el-col>
      </el-row>

      <!-- 第二行：还款方式选择 -->
      <el-row :gutter="24">
        <el-col :xs="24" :sm="12" :md="8">
          <el-form-item label="还款方式" required>
            <el-select 
              v-model="form.paymentType" 
              placeholder="请选择还款方式"
              style="width: 100%">
              <el-option
                :key="1"
                :label="'等额本息'"
                :value="1">
                <div style="display: flex; justify-content: space-between;">
                  <span>等额本息</span>
                  <span style="color: var(--el-text-color-secondary); font-size: 12px;">每月还款额固定</span>
                </div>
              </el-option>
              <el-option
                :key="2"
                :label="'等额本金'"
                :value="2">
                <div style="display: flex; justify-content: space-between;">
                  <span>等额本金</span>
                  <span style="color: var(--el-text-color-secondary); font-size: 12px;">每月本金固定</span>
                </div>
              </el-option>
            </el-select>
          </el-form-item>
        </el-col>
        
        <el-col :xs="24" :sm="12" :md="16">
          <el-form-item label="还款方式说明">
            <div class="payment-description">
              <div class="payment-desc-item" v-if="form.paymentType === 1">
                <el-tag type="success" size="small">等额本息</el-tag>
                <span>每月还款额固定，前期利息多，后期本金多，适合收入稳定的借款人</span>
              </div>
              <div class="payment-desc-item" v-if="form.paymentType === 2">
                <el-tag type="warning" size="small">等额本金</el-tag>
                <span>每月本金固定，前期还款多，后期还款少，总利息较少但前期压力大</span>
              </div>
            </div>
          </el-form-item>
        </el-col>
      </el-row>

      <!-- 快速设置 -->
      <el-row :gutter="24" class="loan-quick-settings">
        <el-col :span="24">
          <el-divider>快速设置</el-divider>
          <div class="loan-quick-buttons">
            <el-button-group>
              <el-button 
                v-for="preset in presets" 
                :key="preset.name"
                size="small"
                @click="applyPreset(preset)">
                {{ preset.name }}
              </el-button>
            </el-button-group>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="24" class="loan-action-buttons">
        <el-col :span="24">
          <el-button type="primary" size="large" @click="handleCalculate" :loading="calculating">
            <el-icon><Operation /></el-icon>
            立即计算
          </el-button>
          <el-button size="large" @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
          <el-button size="large" @click="handleExport" :disabled="!hasResult">
            <el-icon><Download /></el-icon>
            导出结果
          </el-button>
        </el-col>
      </el-row>
    </el-form>
  </el-card>
</template>

<script setup>
import { reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Money, Operation, Refresh, Download } from '@element-plus/icons-vue'

const props = defineProps({
  calculating: {
    type: Boolean,
    default: false
  },
  hasResult: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['calculate', 'reset', 'export'])

const form = reactive({
  totalAmount: 100,
  loanYears: 30,
  annualRate: 4.1,
  paymentType: 1
})

const loanYears = [5, 10, 15, 20, 25, 30]

// 预设方案（基于南京2025年8月最新政策）
const presets = [
  { name: '首套商贷', totalAmount: 200, loanYears: 30, annualRate: 3.5 },
  { name: '二套商贷', totalAmount: 150, loanYears: 25, annualRate: 4.2 },
  { name: '首套公积金', totalAmount: 100, loanYears: 30, annualRate: 2.6 },
  { name: '二套公积金', totalAmount: 80, loanYears: 25, annualRate: 3.075 }
]

// 应用预设方案
const applyPreset = (preset) => {
  form.totalAmount = preset.totalAmount
  form.loanYears = preset.loanYears
  form.annualRate = preset.annualRate
  ElMessage.success(`已应用${preset.name}预设方案`)
}

// 表单验证
const validateForm = () => {
  if (form.totalAmount <= 0) {
    ElMessage.warning('请输入正确的贷款金额')
    return false
  }
  if (form.annualRate <= 0) {
    ElMessage.warning('请输入正确的利率')
    return false
  }
  return true
}

const handleCalculate = () => {
  if (!validateForm()) return
  emit('calculate', { ...form })
}

const handleReset = async () => {
  try {
    await ElMessageBox.confirm('确定要重置所有参数吗？', '确认重置', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    form.totalAmount = 100
    form.loanYears = 30
    form.annualRate = 4.1
    form.paymentType = 1
    
    emit('reset')
    ElMessage.success('已重置所有参数')
  } catch {
    // 用户取消操作
  }
}

const handleExport = () => {
  emit('export', { ...form })
}

// 暴露表单数据给父组件
defineExpose({
  form
})
</script>

<style scoped>
@import '../../assets/styles/loan-calculator.css';
/* 组件特定样式覆盖 */
</style>
