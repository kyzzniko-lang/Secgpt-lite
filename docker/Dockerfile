# 使用官方 PyTorch 基础镜像，支持 GPU
FROM pytorch/pytorch:2.3.0-cuda12.4-cudnn8-runtime

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY . .

# 安装 Python 依赖（依照 requirements.txt）
# RUN pip install -r requirements.txt

# 暴露服务端口（如你用 Flask/FastAPI）
EXPOSE 8080

# 启动命令（根据启动脚本调整）
CMD ["python", "app.py"]
