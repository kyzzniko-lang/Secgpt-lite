# SecGPT-Lite OpenAI 兼容 API

## 概述

SecGPT-Lite 提供 OpenAI 兼容的 API 接口，可以与 Open WebUI、ChatGPT-Next-Web 等标准客户端无缝集成。

## 快速开始

### 1. 启动 API 服务器

```bash
# 给脚本添加执行权限
chmod +x start_openai_server.sh

# 启动服务器
./start_openai_server.sh
```

服务器将在 `http://localhost:8000` 启动。

### 2. 测试 API

```bash
# 测试 Chat Completion
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "secgpt-lite",
    "messages": [
      {"role": "user", "content": "什么是SQL注入？"}
    ]
  }'

# 测试 Models 列表
curl http://localhost:8000/v1/models
```

---

## API 端点

### Chat Completions

**POST** `/v1/chat/completions`

请求格式（与 OpenAI 兼容）：

```json
{
  "model": "secgpt-lite",
  "messages": [
    {"role": "system", "content": "你是一个网络安全专家"},
    {"role": "user", "content": "什么是SQL注入？"}
  ],
  "temperature": 0.7,
  "top_p": 0.9,
  "max_tokens": 512
}
```

响应格式：

```json
{
  "id": "chatcmpl-1234567890",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "secgpt-lite",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "SQL注入是一种..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 50,
    "completion_tokens": 200,
    "total_tokens": 250
  }
}
```

### Models List

**GET** `/v1/models`

返回可用模型列表。

---

## 与 Open WebUI 集成

### 方式一：Docker 部署 Open WebUI

```bash
# 如果你有 Docker Desktop，可以运行：
docker run -d -p 3000:8080 \
  --add-host=host.docker.internal:host-gateway \
  -v open-webui:/app/backend/data \
  --name open-webui \
  --restart always \
  ghcr.io/open-webui/open-webui:main
```

然后在 Open WebUI 设置中配置：
- API Base URL: `http://host.docker.internal:8000/v1`
- API Key: 留空或填任意值

### 方式二：本地安装 Open WebUI

```bash
# 使用 pip 安装
pip install open-webui

# 启动
open-webui serve --port 3000
```

然后在浏览器访问 `http://localhost:3000`

---

## 与其他客户端集成

### ChatGPT-Next-Web

1. 打开 ChatGPT-Next-Web
2. 进入设置
3. 配置 API 代理：
   - 接口地址: `http://localhost:8000`
   - API Key: 留空

### LobeChat

1. 打开 LobeChat
2. 进入设置 -> 语言模型
3. 添加自定义模型：
   - API 代理: `http://localhost:8000/v1`
   - 模型: `secgpt-lite`

### 其他 OpenAI 兼容客户端

任何支持 OpenAI API 的客户端都可以使用，只需配置：
- API Base URL: `http://localhost:8000/v1`
- API Key: 留空或任意值
- Model: `secgpt-lite`

---

## 高级配置

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `BASE_MODEL` | 基础模型路径 | `/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct` |
| `ADAPTER` | LoRA 适配器路径 | `/root/cybersecurity-finetune/output/checkpoint-4600` |
| `DATASET` | 知识库路径 | `/root/cybersecurity-finetune/data/cybersecurity_dataset.json` |
| `PORT` | 服务端口 | `8000` |

### 修改配置

编辑 `openai_server.py` 文件顶部的配置：

```python
BASE_MODEL = "/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct"
ADAPTER = "/root/cybersecurity-finetune/output/checkpoint-4600"
DATASET = "/root/cybersecurity-finetune/data/cybersecurity_dataset.json"
```

---

## 性能优化

### 使用 GPU

确保安装了 CUDA 版本的 PyTorch：

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 调整参数

在 `openai_server.py` 中可以调整：

```python
# 生成参数
temperature = 0.7  # 温度，越高越随机
top_p = 0.9        # 核采样
max_tokens = 512   # 最大生成长度
repetition_penalty = 1.1  # 重复惩罚
```

---

## 故障排除

### Q: 模型加载很慢？

A: 首次加载需要读取模型文件，请确保磁盘空间充足。

### Q: 内存不足？

A: 模型需要约 8GB 内存，建议使用 GPU 加速。

### Q: 连接被拒绝？

A: 检查服务器是否启动，端口是否被占用。

### Q: 回答不准确？

A: 可以调整 temperature 参数，或检查知识库是否正确加载。

---

## 示例代码

### Python 调用

```python
import requests

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "model": "secgpt-lite",
        "messages": [
            {"role": "user", "content": "什么是XSS攻击？"}
        ]
    }
)

print(response.json()["choices"][0]["message"]["content"])
```

### JavaScript 调用

```javascript
const response = await fetch("http://localhost:8000/v1/chat/completions", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    model: "secgpt-lite",
    messages: [
      { role: "user", content: "什么是SQL注入？" }
    ]
  })
});

const data = await response.json();
console.log(data.choices[0].message.content);
```

### cURL 调用

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "secgpt-lite",
    "messages": [
      {"role": "user", "content": "如何防御XSS攻击？"}
    ]
  }'
```
