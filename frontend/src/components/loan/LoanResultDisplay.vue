<template>
  <div class="loan-result-section" v-if="showResult">
    <el-card class="loan-summary-card">
      <template #header>
        <div class="loan-card-header">
          <el-icon><TrendCharts /></el-icon>
          计算结果
        </div>
      </template>
      
      <div class="loan-result-grid">
        <div class="loan-metric-item">
          <div class="loan-metric-label">总利息</div>
          <div class="loan-metric-value">{{ formatCurrency(result.totalInterest) }}</div>
        </div>
        <div class="loan-metric-item">
          <div class="loan-metric-label">还款总额</div>
          <div class="loan-metric-value">{{ formatCurrency(result.totalPayment) }}</div>
        </div>
        <div class="loan-metric-item" v-if="result.paymentType === 1">
          <div class="loan-metric-label">月还款额</div>
          <div class="loan-metric-value">{{ formatCurrency(result.monthlyPayment) }}</div>
        </div>
        <div class="loan-metric-item" v-if="result.paymentType === 2">
          <div class="loan-metric-label">首月还款</div>
          <div class="loan-metric-value">{{ formatCurrency(result.firstMonthPayment) }}</div>
        </div>
        <div class="loan-metric-item">
          <div class="loan-metric-label">利息占比</div>
          <div class="loan-metric-value">{{ result.interestRatio }}%</div>
        </div>
      </div>
    </el-card>

    <!-- 详细数据表格 -->
    <el-card class="loan-summary-card" v-if="result.schedule && result.schedule.length > 0">
      <template #header>
        <div class="loan-card-header">
          <el-icon><List /></el-icon>
          还款明细
        </div>
      </template>

      <div class="loan-table-controls">
        <el-switch
          v-model="showAllRows"
          active-text="显示全部"
          inactive-text="前12期"
        />
      </div>

      <div class="loan-table-container">
        <el-table :data="displayData" stripe border style="width: 100%">
          <el-table-column prop="period" label="期数" width="80" align="center" />
          <el-table-column prop="monthlyPayment" label="月还款额" align="right">
            <template #default="{ row }">
              {{ formatCurrency(row.monthlyPayment) }}
            </template>
          </el-table-column>
          <el-table-column prop="principal" label="本金" align="right">
            <template #default="{ row }">
              {{ formatCurrency(row.principal) }}
            </template>
          </el-table-column>
          <el-table-column prop="interest" label="利息" align="right">
            <template #default="{ row }">
              {{ formatCurrency(row.interest) }}
            </template>
          </el-table-column>
          <el-table-column prop="remainingPrincipal" label="剩余本金" align="right">
            <template #default="{ row }">
              {{ formatCurrency(row.remainingPrincipal) }}
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div v-if="!showAllRows && result.schedule.length > 12" class="table-footer">
        <el-text type="info">仅显示前12期，共{{ result.schedule.length }}期</el-text>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { TrendCharts, List } from '@element-plus/icons-vue'

const props = defineProps({
  result: {
    type: Object,
    required: true,
    default: () => ({
      monthlyPayment: 0,
      totalPayment: 0,
      totalInterest: 0,
      schedule: []
    })
  }
})

const showAllRows = ref(false)

// 判断是否显示结果
const showResult = computed(() => {
  return props.result && (props.result.totalPayment > 0 || props.result.monthlyPayment > 0)
})

// 格式化金额
const formatCurrency = (num) => {
  const number = Number(num)
  if (isNaN(number)) {
    return '0.00'
  }
  return number.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

// 显示的详细数据
const displayData = computed(() => {
  if (!props.result.schedule || props.result.schedule.length === 0) {
    return []
  }
  return showAllRows.value ? props.result.schedule : props.result.schedule.slice(0, 12)
})
</script>

<style scoped>
@import '../../assets/styles/loan-calculator.css';
/* 组件特定样式覆盖 */
.loan-result-section {
  margin-top: 24px;
}

.loan-summary-card {
  margin-bottom: 24px;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.loan-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.loan-result-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin: 20px 0;
}

.loan-metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px;
  background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
  border-radius: 12px;
  border: 1px solid var(--el-border-color-lighter);
  transition: all 0.3s;
  position: relative;
  overflow: hidden;
}

.loan-metric-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, var(--el-color-primary), var(--el-color-primary-light-3));
}

.loan-metric-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
}

.result-icon {
  font-size: 32px;
  color: var(--el-color-primary);
  margin-right: 16px;
  flex-shrink: 0;
}

.result-content {
  flex: 1;
}

.result-item .label {
  font-size: 14px;
  color: var(--el-text-color-secondary);
  margin-bottom: 8px;
  font-weight: 500;
}

.result-item .value {
  font-size: 24px;
  color: var(--el-text-color-primary);
  font-weight: 700;
  line-height: 1.2;
}

.result-item .unit {
  font-size: 14px;
  color: var(--el-text-color-secondary);
  margin-top: 4px;
}

.table-card {
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.header-actions {
  margin-left: auto;
}

.table-footer {
  text-align: center;
  padding: 16px;
  border-top: 1px solid var(--el-border-color-lighter);
  background-color: var(--el-bg-color-page);
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  .result-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .result-item {
    padding: 20px;
  }
  
  .result-item .value {
    font-size: 20px;
  }
  
  .result-icon {
    font-size: 28px;
    margin-right: 12px;
  }
  
  :deep(.el-table) {
    font-size: 12px;
  }
}
</style>
