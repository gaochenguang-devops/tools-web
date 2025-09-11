import request from '../utils/request'

export const networkTest = {
  // Ping测试
  ping(data) {
    return request({
      url: '/network/ping',
      method: 'post',
      data
    })
  },

  // 端口扫描
  portScan(data) {
    return request({
      url: '/network/port-scan',
      method: 'post',
      data
    })
  },

  // 路由追踪
  traceroute(data) {
    return request({
      url: '/network/traceroute',
      method: 'post',
      data
    })
  },

  // TCPing测试
  tcping(data) {
    return request({
      url: '/network/tcping',
      method: 'post',
      data
    })
  },
}

// 流式Ping测试
export const pingStream = (host, count = 4, timeout = 3, onMessage, onError, onComplete) => {
  const url = `/api/network/ping-stream?host=${encodeURIComponent(host)}&count=${count}&timeout=${timeout}`
  const eventSource = new EventSource(url)

  eventSource.onmessage = function(event) {
    try {
      const data = JSON.parse(event.data)
      if (data.type === 'start') {
        onMessage && onMessage(data)
      } else if (data.type === 'ping') {
        onMessage && onMessage(data)
      } else if (data.type === 'complete') {
        onComplete && onComplete(data)
        eventSource.close()
      } else if (data.type === 'error') {
        onError && onError(data.message)
        eventSource.close()
      }
    } catch (e) {
      onError && onError('解析响应数据失败')
      eventSource.close()
    }
  }

  eventSource.onerror = function(event) {
    onError && onError('连接失败')
    eventSource.close()
  }

  return eventSource
}

// 流式端口扫描
export const portScanStream = (host, ports, timeout = 3, maxThreads = 50, onMessage, onError, onComplete) => {
  const portsStr = Array.isArray(ports) ? ports.join(',') : ports
  const url = `/api/network/port-scan-stream?host=${encodeURIComponent(host)}&ports=${encodeURIComponent(portsStr)}&timeout=${timeout}&maxThreads=${maxThreads}`
  const eventSource = new EventSource(url)
  let sessionId = null

  eventSource.onmessage = function(event) {
    try {
      const data = JSON.parse(event.data)
      if (data.type === 'session') {
        sessionId = data.session_id
        eventSource.sessionId = sessionId // 将session_id附加到eventSource对象
      } else if (data.type === 'start') {
        onMessage && onMessage(data)
      } else if (data.type === 'port') {
        onMessage && onMessage(data)
      } else if (data.type === 'stopped') {
        onError && onError(data.message)
        eventSource.close()
      } else if (data.type === 'complete') {
        onComplete && onComplete(data)
        eventSource.close()
      } else if (data.type === 'error') {
        onError && onError(data.message)
        eventSource.close()
      }
    } catch (e) {
      onError && onError('解析响应数据失败')
      eventSource.close()
    }
  }

  eventSource.onerror = function(event) {
    onError && onError('连接失败')
    eventSource.close()
  }

  return eventSource
}

// 停止端口扫描
export const stopPortScan = (sessionId) => {
  return request({
    url: '/network/stop-port-scan',
    method: 'post',
    data: { session_id: sessionId }
  })
}

// 流式路由追踪
export const tracerouteStream = (host, maxHops = 30, timeout = 5, onMessage, onError, onComplete) => {
  const url = `/api/network/traceroute-stream?host=${encodeURIComponent(host)}&maxHops=${maxHops}&timeout=${timeout}`
  const eventSource = new EventSource(url)

  eventSource.onmessage = function(event) {
    try {
      const data = JSON.parse(event.data)
      if (data.type === 'start') {
        onMessage && onMessage(data)
      } else if (data.type === 'hop') {
        onMessage && onMessage(data)
      } else if (data.type === 'complete') {
        onComplete && onComplete(data)
        eventSource.close()
      } else if (data.type === 'error') {
        onError && onError(data.message)
        eventSource.close()
      }
    } catch (e) {
      onError && onError('解析响应数据失败')
      eventSource.close()
    }
  }

  eventSource.onerror = function(event) {
    onError && onError('连接失败')
    eventSource.close()
  }

  return eventSource
}

// 流式TCPing测试
export const tcpingStream = (host, port, count = 4, timeout = 3, onMessage, onError, onComplete) => {
  const url = `/api/network/tcping-stream?host=${encodeURIComponent(host)}&port=${port}&count=${count}&timeout=${timeout}`
  const eventSource = new EventSource(url)

  eventSource.onmessage = function(event) {
    try {
      const data = JSON.parse(event.data)
      if (data.type === 'start') {
        onMessage && onMessage(data)
      } else if (data.type === 'tcping') {
        onMessage && onMessage(data)
      } else if (data.type === 'complete') {
        onComplete && onComplete(data)
        eventSource.close()
      } else if (data.type === 'error') {
        onError && onError(data.message)
        eventSource.close()
      }
    } catch (e) {
      onError && onError('解析响应数据失败')
      eventSource.close()
    }
  }

  eventSource.onerror = function(event) {
    onError && onError('连接失败')
    eventSource.close()
  }

  return eventSource
}
