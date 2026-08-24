#!/bin/bash
# SecGPT-Lite 启动脚本

echo "========================================="
echo "  SecGPT-Lite 启动中..."
echo "========================================="

# 启动 API 服务 (后台)
echo "启动 API 服务..."
python3 api.py &
API_PID=$!

# 启动 Web UI (前台)
echo "启动 Web UI..."
python3 webui.py &
WEB_PID=$!

# 等待信号
trap "kill $API_PID $WEB_PID 2>/dev/null; exit" SIGINT SIGTERM

echo "========================================="
echo "  SecGPT-Lite 已启动!"
echo "  Web UI: http://localhost:7860"
echo "  API: http://localhost:8000"
echo "========================================="

wait
