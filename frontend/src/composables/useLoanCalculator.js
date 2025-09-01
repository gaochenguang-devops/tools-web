import { reactive } from 'vue'
import { ElMessage } from 'element-plus'

export function useLoanCalculator() {
  const result = reactive({
    monthlyPayment: 0,
    totalPayment: 0,
    totalInterest: 0,
    firstMonthPayment: 0,
    interestRatio: 0,
    paymentType: 1,
    schedule: []
  })

  // 等额本息计算
  const calculateEqualPayment = (principal, monthlyRate, totalMonths, paymentType) => {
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
        period: month,
        monthlyPayment: monthlyPayment,
        principal: principalPayment,
        interest: interest,
        remainingPrincipal: Math.max(0, remainingPrincipal)
      })
    }
    
    result.monthlyPayment = monthlyPayment
    result.totalPayment = monthlyPayment * totalMonths
    result.totalInterest = result.totalPayment - principal
    result.interestRatio = ((result.totalInterest / result.totalPayment) * 100).toFixed(2)
    result.paymentType = paymentType
    result.schedule = details
  }

  // 等额本金计算
  const calculateEqualPrincipal = (principal, monthlyRate, totalMonths, paymentType) => {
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
        period: month,
        monthlyPayment: payment,
        principal: monthlyPrincipal,
        interest: interest,
        remainingPrincipal: Math.max(0, remainingPrincipal)
      })
    }
    
    result.monthlyPayment = details[0].monthlyPayment
    result.firstMonthPayment = details[0].monthlyPayment
    result.totalPayment = totalPayment
    result.totalInterest = totalPayment - principal
    result.interestRatio = ((result.totalInterest / result.totalPayment) * 100).toFixed(2)
    result.paymentType = paymentType
    result.schedule = details
  }

  // 主计算函数
  const calculate = async (form) => {
    try {
      // 添加计算动画效果
      await new Promise(resolve => setTimeout(resolve, 500))
      
      const monthlyRate = form.annualRate / 12 / 100
      const totalMonths = form.loanYears * 12
      const principal = form.totalAmount * 10000
      
      if (form.paymentType === 1) {
        // 等额本息
        calculateEqualPayment(principal, monthlyRate, totalMonths, form.paymentType)
      } else {
        // 等额本金
        calculateEqualPrincipal(principal, monthlyRate, totalMonths, form.paymentType)
      }
      
      ElMessage.success('计算完成！')
      return true
    } catch (error) {
      ElMessage.error('计算出错，请检查输入参数')
      return false
    }
  }

  // 重置结果
  const resetResult = () => {
    result.monthlyPayment = 0
    result.totalPayment = 0
    result.totalInterest = 0
    result.firstMonthPayment = 0
    result.interestRatio = 0
    result.paymentType = 1
    result.schedule = []
  }

  // 导出CSV格式
  const exportCSV = (form) => {
    const interestRatio = result.totalPayment === 0 ? '0.00' : 
      ((result.totalInterest / result.totalPayment) * 100).toFixed(2)

    // CSV内容
    let csvContent = '\uFEFF' // BOM for UTF-8
    
    // 基本信息
    csvContent += '房贷计算结果\n\n'
    csvContent += '贷款参数\n'
    csvContent += `贷款金额,${form.totalAmount}万元\n`
    csvContent += `贷款年限,${form.loanYears}年\n`
    csvContent += `年利率,${form.annualRate}%\n`
    csvContent += `还款方式,${form.paymentType === 1 ? '等额本息' : '等额本金'}\n\n`
    
    // 汇总信息
    csvContent += '计算结果\n'
    csvContent += `月还款额,"${formatMoney(result.monthlyPayment)}元"\n`
    csvContent += `还款总额,"${formatMoney(result.totalPayment)}元"\n`
    csvContent += `总利息,"${formatMoney(result.totalInterest)}元"\n`
    csvContent += `利息占比,${interestRatio}%\n\n`
    
    // 还款明细表头
    csvContent += '还款明细\n'
    csvContent += '期数,月还款额,本金,利息,剩余本金\n'
    
    // 还款明细数据
    result.schedule.forEach(item => {
      csvContent += `${item.period},"${formatMoney(item.monthlyPayment)}","${formatMoney(item.principal)}","${formatMoney(item.interest)}","${formatMoney(item.remainingPrincipal)}"\n`
    })
    
    // 下载CSV文件
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `房贷计算结果_${new Date().toISOString().slice(0, 10)}.csv`
    a.click()
    URL.revokeObjectURL(url)
    
    ElMessage.success('CSV文件已导出')
  }

  // 导出JSON格式
  const exportJSON = (form) => {
    const interestRatio = result.totalPayment === 0 ? '0.00' : 
      ((result.totalInterest / result.totalPayment) * 100).toFixed(2)

    const data = {
      parameters: {
        loanAmount: `${form.totalAmount}万元`,
        loanYears: `${form.loanYears}年`,
        interestRate: `${form.annualRate}%`,
        paymentType: form.paymentType === 1 ? '等额本息' : '等额本金'
      },
      summary: {
        monthlyPayment: `${formatMoney(result.monthlyPayment)}元`,
        totalPayment: `${formatMoney(result.totalPayment)}元`,
        totalInterest: `${formatMoney(result.totalInterest)}元`,
        interestRatio: `${interestRatio}%`
      },
      details: result.schedule.map(item => ({
        period: item.period,
        monthlyPayment: `${formatMoney(item.monthlyPayment)}元`,
        principal: `${formatMoney(item.principal)}元`,
        interest: `${formatMoney(item.interest)}元`,
        remainingPrincipal: `${formatMoney(item.remainingPrincipal)}元`
      }))
    }
    
    const jsonStr = JSON.stringify(data, null, 2)
    const blob = new Blob([jsonStr], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `房贷计算结果_${new Date().toISOString().slice(0, 10)}.json`
    a.click()
    URL.revokeObjectURL(url)
    
    ElMessage.success('JSON文件已导出')
  }

  // 导出结果（默认CSV格式）
  const exportResult = (form, format = 'csv') => {
    if (format === 'json') {
      exportJSON(form)
    } else {
      exportCSV(form)
    }
  }

  // 格式化金额
  const formatMoney = (num) => {
    const number = Number(num)
    if (isNaN(number)) {
      return '0.00'
    }
    return number.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
  }

  return {
    result,
    calculate,
    resetResult,
    exportResult,
    formatMoney
  }
}
