# Secgpt-lite_v1.0.0网络安全ai模型初始项目(后面版本会有进阶微教和部署rag版本)
## 作者:kyzz(福建农林大学网络-工程专业项目)
基于Qwen 2.5的本地化、容器化调教后的AI安全分析师，可用于局域网使用。
# SecGPT-Lite: 基于 Qwen2.5 的局域网网络安全 AI 辅助系统
### ⚠️ 项目状态：早期开发阶段 (Early Alpha)
>
> **本项目目前处于 v1.0.0 初始基线版本，架构已搭建完成，但部分功能模块尚在填充中。**
>
> -  **极简核心**：目前仅包含最核心的 Docker 部署框架与基础 Prompt 模板，代码结构清晰，适合二次开发。
> - 📂 **预留接口**：部分目录（如 `scripts/`, `configs/` 中的高级配置）目前为空或仅含示例，旨在为 v2.0 (RAG知识库)、v3.0 (多模态) 预留扩展空间。
> - 🛠️ **适合人群**：适合希望从零构建私有化安全 AI 的开发者、需要快速搭建基线环境的研究人员。
> - 🚧 **持续更新**：我们正在快速迭代中，欢迎 Star 关注后续的功能填充与完善！


[![Docker](https://img.shields.io/badge/Docker-Deploy-0db7ed?logo=docker)](https://www.docker.com/)<br><br>
[![Qwen2.5](https://img.shields.io/badge/Model-Qwen2.5-blue?logo=alibaba)](https://qwenlm.github.io/)<br><br>
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)<br><br>




> **SecGPT-Lite** 是一个专注于网络安全领域的轻量级 AI 模型解决方案。本项目基于 **Qwen2.5** 大模型进行网络安全 Prompt 调优，通过 **Ollama** 在本地运行，并利用 **Docker** 将服务映射至局域网。局域网内的任何用户无需安装复杂环境，即可直接访问并利用该模型进行网络安全学习、代码审计辅助及威胁情报分析。

---

### 🚀 核心特性

- **🧠 专业模型**：基于 **Qwen2.5** 强大的推理能力，针对网络安全场景（如漏洞分析、日志解读、脚本编写）进行了深度 Prompt 调优。<br><br>
- **🏠 本地部署**：所有数据处理均在本地进行，确保网络安全学习数据的隐私与安全，无需联网调用第三方 API。<br><br>
- **🌐 局域网共享**：通过 Docker 容器化技术，将模型服务暴露在局域网端口，团队成员或学员在内网即可共享使用，降低使用门槛。<br><br>
- **⚡ 开箱即用**：仅需一条命令即可完成环境配置与服务启动，无需繁琐的 Python 环境依赖配置。<br><br>

---

## ollama启动示例演示
<br><br>
![ollama启动示例演示](assets/screenshots/Snipaste_2026-03-01_00-21-46.png)
<br><br>
<br><br>
##  局域网webui访问界面演示
<br><br>
![局域网访问界面演示](assets/screenshots/Snipaste_2026-03-01_00-27-37.png)
<br><br>
<br><br>
## Docker启动演示
<br><br>
![Docker启动演示](assets/screenshots/Snipaste_2026-03-01_00-28-31.png)
<br><br>
<br><br>
## 联网搜索能力演示
<br><br>
![联网搜索能力演示](assets/screenshots/Snipaste_2026-03-01_00-44-59.png)
<br><br>
<br><br>
### 🛠️ 技术栈
- **Model**：[Qwen2.5](https://qwenlm.github.io/) (经过网络安全 Prompt 调优)<br><br>
- **Runtime**：[Ollama](https://ollama.com/) (用于本地加载和运行 GGUF 格式模型)<br><br>
- **Deployment**：[Docker](https://www.docker.com/) & Docker Compose (容器化封装)<br><br>
- **Framework**：Flask (轻量级 Web API 接口)<br><br>

---

### 🚀 快速开始
## 1. 环境准备
<br><br>
确保你的服务器或本地机器已安装：
- [Docker](https://docs.docker.com/engine/install/)<br><br>
- [Docker Compose](https://docs.docker.com/compose/install/)<br><br>
<br><br>
## 2. 克隆项目

```bash
git clone https://github.com/.../secgpt-lite.git
cd secgpt-lite

注意：首次运行会自动从 Ollama 拉取 Qwen2.5 模型，可能需要较长时间，请保持网络畅通。
因为模型文件太大不能放 GitHub，你可以在 Release 描述里加一行：
📥 模型下载：点击下载 qwen2.5-security.gguf → 放入 models/ 目录后启动
```
<br><br>
## 3. 启动服务
后台启动 Docker 容器<br><br>
docker-compose up -d
<br><br>
<br><br>


## 4. 访问服务

服务启动后，局域网内的用户可以通过以下方式访问：
API 接口：http://<你的服务器IP>:5000/api/predict<br><br>
Web 控制台：http://<你的服务器IP>:3000 (如果有 WebUI)<br><br>
### 📸 运行效果示例
模型加载状态
启动后，Docker 日志中应显示 Ollama 成功加载 Qwen2.5 模型：<br><br>
```bash
ollama_1   | 2026-xx-xx ... loading model: qwen2.5:latest
```



<br><br>



## 🛡️ 安全与隐私
数据不出网：所有模型推理过程均在局域网内部服务器完成，敏感学习数据不会上传至公网。
权限控制：建议在生产环境中配合 Nginx 或防火墙配置访问白名单，仅允许特定 IP 段访问。
<br><br>

## 📝 模型调优说明
本项目对 Qwen2.5 进行了针对性的 Prompt Engineering（提示词工程）优化，使其在以下网络安全子领域表现更佳：
恶意代码静态分析
网络协议报文解读
渗透测试思路辅助
安全报告撰写

<br><br>
## 🛠️ 常见问题
### 问：启动时提示端口被占用怎么办？
答：请检查 docker-compose.yml 文件中的端口映射，或者停止占用 3000/5000 端口的其他服务。
### 问：模型加载速度很慢？
答：首次加载需要从远程仓库下载模型文件，请确保服务器网络通畅，或者尝试在国内镜像源加速。

<br><br>
## 📝 License
本项目采用 apache 2.0 License 开源

<br><br>
## 🤝 贡献
欢迎提交 Issue 或 Pull Request 来帮助完善 SecGPT-Lite！
