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