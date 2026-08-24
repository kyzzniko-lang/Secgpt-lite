# SecGPT-Lite Docker 镜像
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建模型目录
RUN mkdir -p /root/cybersecurity-finetune/models \
    /root/cybersecurity-finetune/output \
    /root/cybersecurity-finetune/data

# 暴露端口
# 7860: Gradio Web UI
# 8000: FastAPI API
EXPOSE 7860 8000

# 启动脚本
COPY scripts/start.sh /start.sh
RUN chmod +x /start.sh

CMD ["/start.sh"]
