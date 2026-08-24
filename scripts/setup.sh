#!/bin/bash
# SecGPT-Lite 一键部署脚本

set -e

# 颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}"
echo "========================================="
echo "  SecGPT-Lite 一键部署"
echo "========================================="
echo -e "${NC}"

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: 未找到 Python3${NC}"
    exit 1
fi

# 检查模型文件
echo -e "${YELLOW}检查模型文件...${NC}"

MODEL_DIR="/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct"
ADAPTER_DIR="/root/cybersecurity-finetune/output/checkpoint-4600"
DATA_FILE="/root/cybersecurity-finetune/data/cybersecurity_dataset.json"

if [ ! -d "$MODEL_DIR" ]; then
    echo -e "${RED}错误: 未找到基础模型${NC}"
    echo "请确保模型文件在: $MODEL_DIR"
    exit 1
fi

if [ ! -d "$ADAPTER_DIR" ]; then
    echo -e "${RED}错误: 未找到 LoRA 适配器${NC}"
    echo "请确保适配器在: $ADAPTER_DIR"
    exit 1
fi

if [ ! -f "$DATA_FILE" ]; then
    echo -e "${RED}错误: 未找到数据集${NC}"
    echo "请确保数据集在: $DATA_FILE"
    exit 1
fi

echo -e "${GREEN}✓ 模型文件检查通过${NC}"

# 安装依赖
echo -e "${YELLOW}安装依赖...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}✓ 依赖安装完成${NC}"

# 创建启动脚本
cat > start.sh << 'EOF'
#!/bin/bash
echo "========================================="
echo "  SecGPT-Lite 启动中..."
echo "========================================="

# 启动 API 服务
echo "启动 API 服务 (端口 8000)..."
python3 api.py &
API_PID=$!

# 启动 Web UI
echo "启动 Web UI (端口 7860)..."
python3 webui.py &
WEB_PID=$!

echo "========================================="
echo "  SecGPT-Lite 已启动!"
echo "  Web UI: http://localhost:7860"
echo "  API: http://localhost:8000"
echo "========================================="
echo ""
echo "按 Ctrl+C 停止服务"

# 等待信号
trap "kill $API_PID $WEB_PID 2>/dev/null; exit" SIGINT SIGTERM

wait
EOF

chmod +x start.sh

echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}  部署完成!${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo -e "启动命令:"
echo -e "  ${YELLOW}./start.sh${NC}"
echo ""
echo -e "访问地址:"
echo -e "  Web UI: ${GREEN}http://localhost:7860${NC}"
echo -e "  API:    ${GREEN}http://localhost:8000${NC}"
echo ""
echo -e "公网部署:"
echo -e "  ${YELLOW}./scripts/deploy_cloudflare.sh${NC}"
