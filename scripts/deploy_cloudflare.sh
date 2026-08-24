#!/bin/bash
# SecGPT-Lite Cloudflare Tunnel 部署脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 配置
TUNNEL_NAME="secgpt-lite"
WEB_PORT=7860
API_PORT=8000
DOMAIN="${1:-secgpt.yourdomain.com}"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  SecGPT-Lite Cloudflare Tunnel 部署${NC}"
echo -e "${GREEN}========================================${NC}"

# 检查 cloudflared
if ! command -v cloudflared &> /dev/null; then
    echo -e "${YELLOW}安装 cloudflared...${NC}"
    curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o /tmp/cloudflared
    chmod +x /tmp/cloudflared
    sudo mv /tmp/cloudflared /usr/local/bin/
    echo -e "${GREEN}✓ cloudflared 安装完成${NC}"
fi

# 登录检查
if [ ! -f ~/.cloudflared/cert.pem ]; then
    echo -e "${YELLOW}请登录 Cloudflare...${NC}"
    cloudflared tunnel login
fi

# 创建隧道
if ! cloudflared tunnel list | grep -q "$TUNNEL_NAME"; then
    echo -e "${YELLOW}创建隧道 $TUNNEL_NAME...${NC}"
    cloudflared tunnel create "$TUNNEL_NAME"
fi

# 获取隧道 ID
TUNNEL_ID=$(cloudflared tunnel list | grep "$TUNNEL_NAME" | awk '{print $1}')
echo -e "${GREEN}✓ 隧道 ID: $TUNNEL_ID${NC}"

# 创建配置目录
mkdir -p ~/.cloudflared

# 生成配置文件
cat > ~/.cloudflared/config.yml << EOF
tunnel: ${TUNNEL_ID}
credentials-file: /root/.cloudflared/${TUNNEL_ID}.json

ingress:
  # Web UI (Gradio)
  - hostname: ${DOMAIN}
    service: http://localhost:${WEB_PORT}
  # API 服务
  - hostname: api.${DOMAIN}
    service: http://localhost:${API_PORT}
  # 默认
  - service: http_status:404
EOF

echo -e "${GREEN}✓ 配置文件已生成${NC}"

# 配置 DNS
echo -e "${YELLOW}配置 DNS 记录...${NC}"
cloudflared tunnel route dns "$TUNNEL_NAME" "$DOMAIN" 2>/dev/null || true
cloudflared tunnel route dns "$TUNNEL_NAME" "api.$DOMAIN" 2>/dev/null || true

# 创建启动脚本
cat > /mnt/d/AI_models/secgptlite-github/scripts/start_services.sh << 'EOF'
#!/bin/bash
# 启动 SecGPT-Lite 服务

echo "启动 Web UI..."
cd /mnt/d/AI_models/secgptlite-github
python3 webui.py &
WEB_PID=$!

echo "启动 API 服务..."
python3 api.py &
API_PID=$!

echo "启动 Cloudflare Tunnel..."
cloudflared tunnel run secgpt-lite &
TUNNEL_PID=$!

# 等待信号
trap "kill $WEB_PID $API_PID $TUNNEL_PID 2>/dev/null; exit" SIGINT SIGTERM

echo "========================================"
echo "  SecGPT-Lite 已启动!"
echo "  Web UI: https://$DOMAIN"
echo "  API: https://api.$DOMAIN"
echo "========================================"

wait
EOF

chmod +x /mnt/d/AI_models/secgptlite-github/scripts/start_services.sh

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  部署完成!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "访问地址:"
echo -e "  Web UI: ${GREEN}https://${DOMAIN}${NC}"
echo -e "  API:    ${GREEN}https://api.${DOMAIN}${NC}"
echo ""
echo -e "启动命令:"
echo -e "  ${YELLOW}./scripts/start_services.sh${NC}"
echo ""
echo -e "或手动启动:"
echo -e "  ${YELLOW}cloudflared tunnel run ${TUNNEL_NAME}${NC}"
