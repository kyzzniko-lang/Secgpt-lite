#!/bin/bash
# SecGPT v2 demo 一键部署(在服务器上 sudo 运行)
set -e
sudo -v || exit 1

# 1. 备份并部署 demo 目录
mkdir -p /var/www/showcase/projects/secgpt
cp /var/www/showcase/projects/secgpt/index.html /var/www/showcase/projects/secgpt/index.html.bak 2>/dev/null || true
cp ~/secgpt_deploy/index.html ~/secgpt_deploy/demo_data.js /var/www/showcase/projects/secgpt/

# 2. 激活首页"在线 Demo"占位链接(留备份)
cp /var/www/showcase/index.html /var/www/showcase/index.html.bak-secgptv2
sed -i 's|<a href="/secgpt/" style="color:#a59c92">在线 Demo <span class="badge soon">soon</span></a>|<a href="projects/secgpt/" style="color:#2dd4a7">在线 Demo v2</a>|' /var/www/showcase/index.html

# 3. 属主与权限(静态资源只读)
chown -R www-data:www-data /var/www/showcase/projects/secgpt
chmod 755 /var/www/showcase/projects/secgpt
chmod 644 /var/www/showcase/projects/secgpt/*

echo "== 完成,自检 =="
ls -la /var/www/showcase/projects/secgpt/
grep -c "在线 Demo v2" /var/www/showcase/index.html
curl -s -o /dev/null -w "demo页: HTTP %{http_code}\n" http://127.0.0.1/showcase/projects/secgpt/
curl -s -o /dev/null -w "数据文件: HTTP %{http_code}\n" http://127.0.0.1/showcase/projects/secgpt/demo_data.js
