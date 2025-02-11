<template>
    <div class="loan-calc">
      <el-card>
        <template #header>
          <h2>房贷计算器</h2>
        </template>
  
        <el-form :model="form" label-width="120px">
          <el-form-item label="贷款总额">
            <el-input-number 
              v-model="form.totalAmount" 
              :min="0" 
              :step="10000"
              :precision="2"
              controls-position="right"
              style="width: 200px">
              <template #append>万元</template>
            </el-input-number>
          </el-form-item>
  
          <el-form-item label="贷款年限">
            <el-select v-model="form.years">
              <el-option 
                v-for="year in loanYears" 
                :key="year" 
                :label="`${year}年`" 
                :value="year" />
            </el-select>
          </el-form-item>
  
          <el-form-item label="贷款利率">
            <el-input-number 
              v-model="form.rate" 
              :min="0" 
              :max="20"
              :step="0.01"
              :precision="2"
              controls-position="right"
              style="width: 200px">
              <template #append>%</template>
            </el-input-number>
          </el-form-item>
  
          <el-form-item label="还款方式">
            <el-radio-group v-model="form.paymentType">
              <el-radio :value="1">等额本息</el-radio>
              <el-radio :value="2">等额本金</el-radio>
            </el-radio-group>
          </el-form-item>
  
          <el-form-item>
            <el-button type="primary" @click="calculate">计算</el-button>
            <el-button @click="reset">重置</el-button>
          </el-form-item>
        </el-form>
  
        <div v-if="result.monthlyPayment" class="result-section">
          <el-divider>计算结果</el-divider>
          
          <div class="result-grid">
            <div class="result-item">
              <div class="label">每月还款</div>
              <div class="value">{{ formatMoney(result.monthlyPayment) }}元</div>
            </div>
            
            <div class="result-item">
              <div class="label">总还款额</div>
              <div class="value">{{ formatMoney(result.totalPayment) }}元</div>
            </div>
            
            <div class="result-item">
              <div class="label">支付利息</div>
              <div class="value">{{ formatMoney(result.totalInterest) }}元</div>
            </div>
          </div>
  
          <el-table 
            v-if="result.details"
            :data="result.details"
            stripe
            style="width: 100%; margin-top: 20px">
            <el-table-column prop="month" label="期数" width="80" />
            <el-table-column prop="payment" label="月供" />
            <el-table-column prop="principal" label="本金" />
            <el-table-column prop="interest" label="利息" />
            <el-table-column prop="remainingPrincipal" label="剩余本金" />
          </el-table>
        </div>
      </el-card>
    </div>
  </template>
  
  <script setup>
  import { ref, reactive } from 'vue'
  import { ElMessage } from 'element-plus'
  
  const form = reactive({
    totalAmount: 100,
    years: 30,
    rate: 4.1,
    paymentType: 1
  })
  
  const loanYears = [5, 10, 15, 20, 25, 30]
  
  const result = reactive({
    monthlyPayment: 0,
    totalPayment: 0,
    totalInterest: 0,
    details: []
  })
  
  const calculate = () => {
    if (!validateForm()) return
    
    const monthlyRate = form.rate / 12 / 100
    const totalMonths = form.years * 12
    const principal = form.totalAmount * 10000
    
    if (form.paymentType === 1) {
      // 等额本息
      calculateEqualPayment(principal, monthlyRate, totalMonths)
    } else {
      // 等额本金
      calculateEqualPrincipal(principal, monthlyRate, totalMonths)
    }
  }
  
  const calculateEqualPayment = (principal, monthlyRate, totalMonths) => {
    // 每月还款额 = [贷款本金 × 月利率 × (1 + 月利率)^还款月数] ÷ [(1 + 月利率)^还款月数 - 1]
    const monthlyPayment = (principal * monthlyRate * Math.pow(1 + monthlyRate, totalMonths)) / 
                          (Math.pow(1 + monthlyRate, totalMonths) - 1)
    
    let remainingPrincipal = principal
    const details = []
    
    for (let month = 1; month <= totalMonths; month++) {
      const interest = remainingPrincipal * monthlyRate
      const principalPayment = monthlyPayment - interest
      remainingPrincipal -= principalPayment
      
      details.push({
        month,
        payment: formatMoney(monthlyPayment),
        principal: formatMoney(principalPayment),
        interest: formatMoney(interest),
        remainingPrincipal: formatMoney(Math.max(0, remainingPrincipal))
      })
    }
    
    result.monthlyPayment = monthlyPayment
    result.totalPayment = monthlyPayment * totalMonths
    result.totalInterest = result.totalPayment - principal
    result.details = details
  }
  
  const calculateEqualPrincipal = (principal, monthlyRate, totalMonths) => {
    const monthlyPrincipal = principal / totalMonths
    const details = []
    let remainingPrincipal = principal
    let totalPayment = 0
    
    for (let month = 1; month <= totalMonths; month++) {
      const interest = remainingPrincipal * monthlyRate
      const payment = monthlyPrincipal + interest
      remainingPrincipal -= monthlyPrincipal
      totalPayment += payment
      
      details.push({
        month,
        payment: formatMoney(payment),
        principal: formatMoney(monthlyPrincipal),
        interest: formatMoney(interest),
        remainingPrincipal: formatMoney(Math.max(0, remainingPrincipal))
      })
    }
    
    result.monthlyPayment = details[0].payment
    result.totalPayment = totalPayment
    result.totalInterest = totalPayment - principal
    result.details = details
  }
  
  const validateForm = () => {
    if (form.totalAmount <= 0) {
      ElMessage.warning('请输入正确的贷款金额')
      return false
    }
    if (form.rate <= 0) {
      ElMessage.warning('请输入正确的利率')
      return false
    }
    return true
  }
  
  const reset = () => {
    form.totalAmount = 100
    form.years = 30
    form.rate = 4.1
    form.paymentType = 1
    result.monthlyPayment = 0
    result.totalPayment = 0
    result.totalInterest = 0
    result.details = []
  }
  
  const formatMoney = (num) => {
  // 确保处理的是数值类型
  const number = Number(num);
  if (isNaN(number)) {
    return '0.00';
  }
  return number.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
};
  </script>
  
  <style scoped>
  .loan-calc {
    max-width: 1000px;
    margin: 0 auto;
  }
  
  .result-section {
    margin-top: 20px;
  }
  
  .result-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin: 20px 0;
  }
  
  .result-item {
    text-align: center;
    padding: 20px;
    background: var(--el-bg-color-page);
    border-radius: 8px;
    box-shadow: var(--card-shadow);
  }
  
  .result-item .label {
    color: var(--el-text-color-secondary);
    margin-bottom: 10px;
  }
  
  .result-item .value {
    font-size: 1.5em;
    color: var(--el-color-primary);
    font-weight: bold;
  }
  
  @media screen and (max-width: 768px) {
    .result-grid {
      grid-template-columns: 1fr;
    }
  }
  </style>