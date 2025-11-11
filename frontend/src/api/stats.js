import request from '../utils/request'

// 管理员密码验证
export function adminVerify(data) {
  return request({
    url: '/stats/admin/verify',
    method: 'post',
    data
  })
}

// 获取查询历史
export function getHistory(params) {
  return request({
    url: '/stats/history',
    method: 'get',
    params
  })
}

// 获取统计数据
export function getStatistics(params) {
  return request({
    url: '/stats/statistics',
    method: 'get',
    params
  })
}

// 获取热门查询
export function getPopular(params) {
  return request({
    url: '/stats/popular',
    method: 'get',
    params
  })
}

// 获取概况
export function getSummary() {
  return request({
    url: '/stats/summary',
    method: 'get'
  })
}

// 清理旧记录
export function cleanRecords(data) {
  return request({
    url: '/stats/clean',
    method: 'post',
    data
  })
}
