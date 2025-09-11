import request from '../utils/request'

export function calculateNetwork(data) {
  return request({
    url: '/network/calculate',
    method: 'post',
    data
  })
}

export function summarizeIps(data) {
  return request({
    url: '/ip/summary',
    method: 'post',
    data
  })
}

export function convertIp(data) {
  return request({
    url: '/ip/convert',
    method: 'post',
    data
  })
}

export function formatIp(data) {
  return request({
    url: '/ip/format',
    method: 'post',
    data
  })
}

export function divideNetwork(data) {
  return request({
    url: '/network/divide',
    method: 'post',
    data
  })
}

export function queryIpLocation(data) {
  return request({
    url: '/ip/location',
    method: 'post',
    data
  })
}

export function queryDns(data) {
  return request({
    url: '/dns/query',
    method: 'post',
    data
  })
}

// 获取当前IP归属地
export function getCurrentIpLocation() {
  return request({
    url: '/ip/current-location',
    method: 'get'
  })
}

// IP包含检查
export function checkIpContains(data) {
  return request({
    url: '/ip/contains',
    method: 'post',
    data
  })
}

// 网段包含检查
export function checkNetworkContains(data) {
  return request({
    url: '/network/contains',
    method: 'post',
    data
  })
}

// IP批量比较
export function batchCompareIp(data) {
  return request({
    url: '/ip/batch-compare',
    method: 'post',
    data
  })
}

// 网段批量比较
export function batchCompareNetwork(data) {
  return request({
    url: '/network/batch-compare',
    method: 'post',
    data
  })
} 