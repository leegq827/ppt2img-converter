# API接口文档

PPT转图片服务提供RESTful API接口，支持文件上传、转换状态查询和结果下载。

## 基础信息

- **Base URL**: `http://localhost:5000/api/v1`
- **Content-Type**: `application/json` (除上传接口)
- **认证**: 暂不支持，后续可添加API Key或JWT

## 接口列表

### 1. 健康检查

检查服务状态和LibreOffice可用性。

**请求**
```http
GET /api/v1/health
```

**响应**
```json
{
  "status": "healthy",
  "timestamp": 1634567890.123,
  "version": "v1",
  "libreoffice": "/usr/bin/libreoffice"
}
```

**状态码**
- `200`: 服务正常
- `500`: 服务异常

---

### 2. 转换PPT

上传PPT文件并转换为图片。

**请求**
```http
POST /api/v1/convert
Content-Type: multipart/form-data
```

**参数**
- `file` (required): PPT文件 (.ppt, .pptx, .odp)
- `format` (optional): 输出格式，默认 `png`
  - `png`: PNG格式
  - `jpg`: JPEG格式

**示例**
```bash
curl -X POST \
  -F "file=@presentation.pptx" \
  -F "format=png" \
  http://localhost:5000/api/v1/convert
```

**响应**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "count": 5,
  "duration": 12.34,
  "download_url": "/api/v1/download/550e8400-e29b-41d4-a716-446655440000"
}
```

**状态码**
- `200`: 转换成功
- `400`: 请求参数错误
- `413`: 文件过大
- `500`: 转换失败

**错误响应**
```json
{
  "error": "Invalid file type",
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "failed"
}
```

---

### 3. 查询任务状态

获取转换任务的状态信息。

**请求**
```http
GET /api/v1/status/{task_id}
```

**路径参数**
- `task_id`: 任务ID

**响应**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "filename": "presentation.pptx",
  "format": "png",
  "created_at": 1634567890.123,
  "completed_at": 1634567902.456
}
```

**任务状态**
- `processing`: 转换中
- `completed`: 转换完成
- `failed`: 转换失败

**状态码**
- `200`: 查询成功
- `404`: 任务不存在

---

### 4. 下载转换结果

下载转换后的图片文件（ZIP格式）。

**请求**
```http
GET /api/v1/download/{task_id}
```

**路径参数**
- `task_id`: 任务ID

**响应**
- 成功：返回ZIP文件流
- 失败：JSON错误信息

**状态码**
- `200`: 下载成功
- `404`: 任务不存在
- `400`: 任务未完成
- `500`: 文件生成失败

**示例**
```bash
curl -O http://localhost:5000/api/v1/download/550e8400-e29b-41d4-a716-446655440000
```

---

### 5. 列出所有任务

获取所有任务的列表信息。

**请求**
```http
GET /api/v1/list
```

**响应**
```json
{
  "tasks": [
    {
      "task_id": "550e8400-e29b-41d4-a716-446655440000",
      "status": "completed",
      "filename": "presentation.pptx",
      "format": "png",
      "created_at": 1634567890.123
    }
  ],
  "total": 1
}
```

**状态码**
- `200`: 查询成功

---

### 6. 手动清理

手动触发临时文件清理。

**请求**
```http
POST /api/v1/cleanup
```

**响应**
```json
{
  "message": "Cleanup completed"
}
```

**状态码**
- `200`: 清理成功
- `500`: 清理失败

## 错误处理

### 通用错误格式

```json
{
  "error": "错误描述信息"
}
```

### HTTP状态码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 413 | 请求体过大 |
| 500 | 服务器内部错误 |

### 常见错误

| 错误信息 | 解决方案 |
|----------|----------|
| No file provided | 请上传文件 |
| No file selected | 请选择文件 |
| Invalid file type | 支持 .ppt, .pptx, .odp 格式 |
| Invalid format | 支持 png, jpg 格式 |
| File too large | 文件大小不能超过100MB |
| Task not found | 检查task_id是否正确 |
| LibreOffice not found | 请安装LibreOffice |

## 使用限制

### 文件限制
- **最大文件大小**: 100MB
- **支持格式**: .ppt, .pptx, .odp
- **输出格式**: png, jpg

### 性能限制
- **转换超时**: 5分钟
- **并发任务**: 取决于服务器配置
- **文件保留**: 24小时后自动清理

### 安全考虑
- 上传的文件会临时存储在服务器
- 建议在生产环境中添加认证机制
- 定期清理临时文件和日志

## 客户端示例

### Python客户端

```python
import requests

# 上传并转换
with open('presentation.pptx', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/api/v1/convert',
        files={'file': f},
        data={'format': 'png'}
    )
    result = response.json()
    task_id = result['task_id']

# 下载结果
if result['status'] == 'completed':
    download_response = requests.get(
        f'http://localhost:5000/api/v1/download/{task_id}'
    )
    with open('result.zip', 'wb') as f:
        f.write(download_response.content)
```

### JavaScript客户端

```javascript
// 上传文件
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('format', 'png');

fetch('/api/v1/convert', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(result => {
    if (result.status === 'completed') {
        // 下载结果
        window.open(`/api/v1/download/${result.task_id}`);
    }
});
```

### cURL示例

```bash
# 转换文件
curl -X POST \
  -F "file=@presentation.pptx" \
  -F "format=png" \
  http://localhost:5000/api/v1/convert

# 查询状态
curl http://localhost:5000/api/v1/status/{task_id}

# 下载结果
curl -O http://localhost:5000/api/v1/download/{task_id}
```

## 监控和调试

### 健康检查

定期调用健康检查接口监控服务状态：

```bash
#!/bin/bash
response=$(curl -s http://localhost:5000/api/v1/health)
status=$(echo $response | jq -r '.status')

if [ "$status" != "healthy" ]; then
    echo "Service unhealthy: $response"
    # 发送告警...
fi
```

### 日志查看

```bash
# 查看应用日志
sudo journalctl -u ppt-converter -f

# 查看访问日志
tail -f /var/log/ppt-converter/access.log
```

## 版本说明

当前API版本：`v1`

### 版本兼容性
- 向后兼容保证
- 新功能通过新版本API提供
- 旧版本API逐步废弃