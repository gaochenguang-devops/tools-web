import request from '../utils/request'

// 编码转换
export function convertEncoding(data) {
  return request({
    url: '/encoding/convert',
    method: 'post',
    data
  })
}

// 生成密码
export function generatePassword(data) {
  return request({
    url: '/encoding/password',
    method: 'post',
    data
  })
}

// 进制转换
export function convertBase(data) {
  return request({
    url: '/encoding/base-convert',
    method: 'post',
    data
  })
}

// 获取编码工具信息
export function getEncodingInfo() {
  return request({
    url: '/encoding/info',
    method: 'get'
  })
}
