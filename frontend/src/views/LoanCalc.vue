<template>
  <div class="page-container">
    <div class="loan-calc">
      <!-- 输入表单组件 -->
      <LoanInputForm 
        :calculating="calculating"
        :has-result="!!result.monthlyPayment"
        @calculate="handleCalculate"
        @reset="handleReset"
        @export="handleExport"
        ref="inputFormRef" />

      <!-- 结果展示组件 -->
      <LoanResultDisplay 
        :result="result"
        :payment-type="currentPaymentType"
        ref="resultDisplayRef" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import LoanInputForm from '../components/loan/LoanInputForm.vue'
import LoanResultDisplay from '../components/loan/LoanResultDisplay.vue'
import { useLoanCalculator } from '../composables/useLoanCalculator.js'

const { result, calculate, resetResult, exportResult } = useLoanCalculator()

const calculating = ref(false)
const inputFormRef = ref(null)
const resultDisplayRef = ref(null)

// 当前还款方式
const currentPaymentType = computed(() => {
  return inputFormRef.value?.form?.paymentType || 1
})

// 处理计算
const handleCalculate = async (formData) => {
  calculating.value = true
  try {
    await calculate(formData)
  } finally {
    calculating.value = false
  }
}

// 处理重置
const handleReset = () => {
  resetResult()
  resultDisplayRef.value?.resetDisplay()
}

// 处理导出
const handleExport = (formData) => {
  exportResult(formData)
}
</script>

<style scoped>
@import '../assets/styles/loan-calculator.css';

.loan-calc {
  max-width: 1200px;
  margin: 0 auto;
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  .loan-calc {
    margin: 0 16px;
  }
}
</style>