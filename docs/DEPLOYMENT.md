# SecGPT-Lite 部署指南

## 部署方式

### 方式一：本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动 Web UI
python webui.py

# 3. 启动 API 服务
python api.py
```

访问地址：
- Web UI: http://localhost:7860
- API: http://localhost:8000

### 方式二：Docker 部署

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

### 方式三：Cloudflare Tunnel (公网访问)

#### 1. 安装 cloudflared

```bash
# Linux
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o cloudflared
chmod +x cloudflared
sudo mv cloudflared /usr/local/bin/

# macOS
brew install cloudflared
```

#### 2. 登录 Cloudflare

```bash
cloudflared tunnel login
```

#### 3. 创建隧道

```bash
# 创建隧道
cloudflared tunnel create secgpt-lite

# 查看隧道 ID
cloudflared tunnel list
```

#### 4. 配置隧道

创建 `~/.cloudflared/config.yml`：

```yaml
tunnel: <隧道ID>
credentials-file: /root/.cloudflared/<隧道ID>.json

ingress:
  - hostname: secgpt.yourdomain.com
    service: http://localhost:7860
  - hostname: api.secgpt.yourdomain.com
    service: http://localhost:8000
  - service: http_status:404
```

#### 5. 配置 DNS

```bash
cloudflared tunnel route dns secgpt-lite secgpt.yourdomain.com
```

#### 6. 启动隧道

```bash
# 前台运行
cloudflared tunnel run secgpt-lite

# 或作为服务运行
sudo cloudflared service install
sudo systemctl start cloudflared
```

访问地址：
- Web UI: https://secgpt.yourdomain.com
- API: https://api.secgpt.yourdomain.com

---

## API 文档

### 查询接口

```bash
POST /api/query
Content-Type: application/json

{
  "question": "什么是SQL注入攻击？",
  "top_k": 3
}
```

### 代码分析接口

```bash
POST /api/analyze-code
Content-Type: application/json

{
  "code": "def get_user(name): ...",
  "language": "python"
}
```

### 批量查询接口

```bash
POST /api/batch
Content-Type: application/json

{
  "questions": ["问题1", "问题2"],
  "top_k": 3
}
```

### 健康检查

```bash
GET /
```

---

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `MODEL_PATH` | 基础模型路径 | `/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct` |
| `ADAPTER_PATH` | LoRA 适配器路径 | `/root/cybersecurity-finetune/output/checkpoint-4600` |
| `DATA_PATH` | 数据集路径 | `/root/cybersecurity-finetune/data/cybersecurity_dataset.json` |
| `WEB_PORT` | Web UI 端口 | `7860` |
| `API_PORT` | API 端口 | `8000` |

---

## 常见问题

### Q: 模型加载很慢？

A: 首次加载需要读取模型文件，请确保磁盘空间充足。

### Q: 内存不足？

A: 模型需要约 8GB 内存，建议使用 GPU 加速。

### Q: 如何更新模型？

A: 替换 `ADAPTER_PATH` 目录下的文件，重启服务即可。

### Q: Cloudflare Tunnel 断开？

A: 检查网络连接，或重启 tunnel 服务：
```bash
sudo systemctl restart cloudflared
```
