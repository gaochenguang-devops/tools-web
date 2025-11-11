# 管理后台访问指南

## 📊 管理后台功能

管理后台用于查看系统使用统计和数据分析。

---

## 🔐 访问方式

### 访问地址
```
http://localhost:5173/admin-stats-dashboard
```

或生产环境：
```
https://your-domain.com/admin-stats-dashboard
```

### 默认密码
```
admin123
```

⚠️ **安全提示**: 
- 此路由不在导航菜单中显示
- 首次访问需要输入密码
- 密码保存在浏览器Session中
- 建议在生产环境修改默认密码

---

## 📈 功能说明

### 1. 概况统计卡片
- 总查询次数
- 今日查询数
- 独立用户数
- 成功率统计

### 2. 查询历史
- 查看所有API调用记录
- 按查询类型过滤
- 分页浏览
- 显示执行时间、IP地址等详细信息

### 3. 统计数据
- 最近7/30/90天的统计
- 总请求数、成功数、失败数
- 成功率分析

### 4. 热门查询
- 查看最常查询的目标
- 按查询次数排序
- 显示最后查询时间

---

## 🔧 修改密码

编辑文件: `frontend/src/views/AdminStats.vue`

找到这一行：
```javascript
const ADMIN_PASSWORD = 'admin123'
```

修改为你的密码：
```javascript
const ADMIN_PASSWORD = 'your-secure-password'
```

---

## 🛡️ 安全建议

### 生产环境配置

1. **修改默认密码**
   - 使用强密码（至少12位，包含大小写字母、数字、特号）
   - 定期更换密码

2. **使用环境变量**
   ```javascript
   const ADMIN_PASSWORD = import.meta.env.VITE_ADMIN_PASSWORD || 'admin123'
   ```

3. **添加IP白名单**
   ```javascript
   // 在后端添加IP限制
   const ALLOWED_IPS = ['192.168.1.100', '10.0.0.1']
   ```

4. **启用HTTPS**
   - 确保使用HTTPS访问管理后台
   - 防止密码在传输中被截获

5. **添加访问日志**
   - 记录所有管理后台访问
   - 定期检查异常访问

---

## 📝 URL混淆

如果想使用更难猜测的URL，可以修改路由：

编辑文件: `frontend/src/router/index.js`

```javascript
// 示例：使用随机字符串或特殊标识
{ path: '/x9k2p4m8n7', name: 'AdminStats', component: AdminStats }
// 或
{ path: '/debug-panel-2025', name: 'AdminStats', component: AdminStats }
// 或
{ path: '/system-monitor-v2', name: 'AdminStats', component: AdminStats }
```

---

## 🎯 快速访问

### 开发环境
```
http://localhost:5173/admin-stats-dashboard
```

### 生产环境（示例）
```
https://tools.example.com/admin-stats-dashboard
```

---

## ⚠️ 注意事项

1. **不要分享密码**: 管理密码应该保密
2. **定期检查**: 定期查看统计数据，了解系统使用情况
3. **及时退出**: 使用完毕后点击"退出"按钮
4. **清除Session**: 关闭浏览器后Session会自动清除
5. **备份数据**: 定期备份数据库文件

---

## 📊 数据库位置

SQLite数据库文件位置：
```
backend/nettools.db
```

备份命令：
```bash
cp backend/nettools.db backend/nettools_backup_$(date +%Y%m%d).db
```

---

## 🔄 清理旧数据

在管理后台中，可以通过API清理旧数据：

```bash
curl -X POST http://localhost:5000/api/stats/clean \
  -H "Content-Type: application/json" \
  -d '{"days": 30}'
```

这会删除30天前的历史记录。

---

## 📞 技术支持

如有问题，请联系系统管理员。

---

创建日期: 2025-11-11  
版本: v1.0.0
