#!/bin/bash
# SecGPT-Lite OpenAI 兼容 API 服务器启动脚本

set -e

# 颜色
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}"
echo "========================================="
echo "  SecGPT-Lite OpenAI API 服务器"
echo "========================================="
echo -e "${NC}"

# 检查模型文件
echo -e "${YELLOW}检查模型文件...${NC}"

if [ ! -d "/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct" ]; then
    echo "错误: 未找到基础模型"
    exit 1
fi

if [ ! -d "/root/cybersecurity-finetune/output/checkpoint-4600" ]; then
    echo "错误: 未找到 LoRA 适配器"
    exit 1
fi

echo -e "${GREEN}✓ 模型文件检查通过${NC}"

# 激活虚拟环境
source /root/cybersecurity-finetune/venv/bin/activate

# 启动服务器
echo ""
echo -e "${YELLOW}启动 OpenAI 兼容 API 服务器...${NC}"
echo ""
echo "API 端点:"
echo "  - Chat Completions: http://localhost:8000/v1/chat/completions"
echo "  - Models List: http://localhost:8000/v1/models"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

python3 openai_server.py
