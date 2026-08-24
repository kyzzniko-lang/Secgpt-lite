# SecGPT-Lite — 面向中文漏洞知识增强的领域大模型微调与评测

## 作者:kyzz(福建农林大学 网络工程专业)

[![Model](https://img.shields.io/badge/模型-Qwen3.8--27B-blue)](https://modelscope.cn/models/Qwen/Qwen3.8-27B)
[![Adapter](https://img.shields.io/badge/LoRA适配器-ModelScope%20下载-9c27b0)](https://modelscope.cn/models/kyzz666/SecGPT-Lite-v2.5-LoRA)
[![Method](https://img.shields.io/badge/方法-LoRA%20r%3D32-green)]()
[![Eval](https://img.shields.io/badge/专家盲审-8.08%2F10%20(%2B22%25)-orange)](docs/FINAL_EVAL_REPORT.md)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![Release](https://img.shields.io/badge/Release-v2.5-blue)](https://github.com/kyzzniko-lang/Secgpt-lite/releases/tag/v2.5)

> **一句话**:在**免费国产算力**(超算互联网 2×海光 DCU,断网环境)上,40 小时完成数据合成 → 27B LoRA 微调 → 防泄漏评测 → Agent 级推理服务,让模型掌握通用预训练语料中**不存在的**中文漏洞库知识(B 类得分 4.2 → 7.7,+83%)。

> 🖥️ **在线 Demo**(129 题离线 Arena + 数据看板 + v1→v2.5 演进):https://116.62.222.192/showcase/projects/secgpt/

## 🧭 版本导航

| 版本 | 内容 | 状态 |
|------|------|------|
| v1.0 | Ollama + Docker 局域网基线(见下方「v1 基线」章节) | 历史,代码保留 |
| v1.5 | QLoRA + BM25 RAG 首次微调(失败但有价值) | 历史 |
| v2.0 | Qwen3.8-27B LoRA 领域微调(本项目主体) | 完成 |
| **v2.5** | **vLLM + FP8 生产化,即 [Release v2.5](https://github.com/kyzzniko-lang/Secgpt-lite/releases/tag/v2.5)** | **当前版本** |

---

## 📊 核心结果(v2 微调,83 题专家逐题盲审)

| 评测类别 | 题数 | 基线 | 微调版 | 结论 |
|---------|------|------|--------|------|
| A 基础知识 | 30 | 8.6 | 8.3 | 持平,无退步 |
| **B 漏洞细节(holdout)** | **36** | **4.2** | **7.7** | **+83%,核心收益** |
| C CTF 思路 | 17 | 8.2 | 8.5 | 略优 |
| **总分(专家逐题盲审)** | **83** | **6.61** | **8.08** | **+22%** |

> B 类全部出自**未参与训练的 holdout 文档**,训练/评测数据泄漏检查 0 命中。完整评审:[FINAL_EVAL_REPORT.md](docs/FINAL_EVAL_REPORT.md)

### 一图看懂差距:基线在"编",微调在"答"

| 题目 | 基线(4.2 分档) | 微调(7.7 分档) |
|------|----------------|----------------|
| FLIR-AX8 命令执行 | **否认漏洞存在**:"该漏洞不存在于公开数据库" | 答出 `action=export` + `command` 参数组合与权限前提 |
| Kyan 命令执行 | **虚构示例代码**,标注"伪代码" | 真实路径 `/itbox_pi/run.php`、`shell_exec`、登录绕过链 |
| unlockString 解密 | 猜测性描述 | 完整复述 `substr` 取尾 4 位 + md5 截断公式 |
| 银达汇智上传 | **安全拒答** | `uploadImg.action` 完整参数与路径穿越文件名 |

**在安全实战中,编造的通用答案比承认不知道更有害——这是本项目的出发点。**

---

## 🏗️ 技术架构

```
┌──────────────────────────────────────────────────────────────┐
│                     SecGPT-Lite v2.5 流水线                     │
├──────────────────────────────────────────────────────────────┤
│ 数据     PeiQi 漏洞库 686 篇 → API 合成 667 条(12 篇 holdout)  │
│          + 38.6 万条大池 → 精选 2000 → 二次清洗 → 2667 条      │
│ 训练     Qwen3.8-27B,LoRA r=32/α=64,3 epochs,cutoff 1024     │
│          2×海光 DCU 64GB,DDP,309 步 / 4h12m,loss 0.50→0.42   │
│ 评测     83 题三分类,B 类出自 holdout;四轮度量修正后定稿       │
│          专家逐题盲审 10 分制;自动评分与专家分分歧有归因分析    │
│ 服务     v2.0 手写 OpenAI 兼容中转站:流式 SSE / 思考模式分离  │
│          / 双格式工具调用(Qwen3 JSON + Qwen3.5/3.8 XML)       │
│          v2.5 vLLM + FP8 量化:52GB→28GB,~48 tok/s,256K 上下文 │
└──────────────────────────────────────────────────────────────┘
```

### 为什么这个项目值得看

1. **防泄漏的评测设计**:B 类题目出自未参与训练的 holdout 文档——测的是"学会知识"而不是"背过题目";
2. **评测方法论的深度**:四轮度量修正(静默失效 → 评分过严 → 长度偏置 → 公式回退),每轮都有根因分析与修复([踩坑实录](docs/FINETUNE_JOURNEY.md) 第五节、第十章);
3. **真实工程约束下的完成度**:断网国产卡环境(22 坑)+ CUDA 生产化迁移(6 坑),**28 个工程坑全部有解且记录在案**,全流程可复现([踩坑实录](docs/FINETUNE_JOURNEY.md)、[环境重建手册](docs/SCNET_ENV_REBUILD.md));
4. **Agent 级服务可用性**:推理服务扛得住 opencode 等 coding agent 的真实折腾(工具调用、长上下文、取消中止);
5. **完整的版本演进**:从 v1 的 Docker 局域网原型到 v2.5 生产化,每一步的架构与教训都在仓库里。

---

## 🚀 快速开始

### 模型下载(v2 产物)

| 文件 | 说明 |
|------|------|
| LoRA adapter(934MB) | **[ModelScope 在线下载](https://modelscope.cn/models/kyzz666/SecGPT-Lite-v2.5-LoRA)**,含 README/合并脚本/防呆校验;基座 `Qwen/Qwen3.8-27B` |
| 合并脚本 | `merge_lora.py`(含 adapter 静默失效防呆校验) |

### 复现训练 v2.0(LLaMA-Factory)

```bash
# 数据: data/train_clean.json (2667 条) + data/dataset_info.json
llamafactory-cli train qwen38_27b_lora.yaml   # 配置见 configs/
```

### 部署服务(OpenAI 兼容)

```bash
# v2.0 原生中转站(transformers 直推)
python server_openai.py --model <merged_model_path> --model_id qwen3.8-27b-sec --port 8801
# 端点: /v1/chat/completions(支持 stream / tools / enable_thinking)

# v2.5 生产化(vLLM + FP8,~48 tok/s,工具调用/思考分离)
bash scripts/start_vllm.sh   # FP8 量化见 scripts/quant_fp8.py
```

---

## 🔬 评测方法论(四轮度量修正)

> 下表的"轮次"是**评分方法的迭代编号**,与项目版本号(v1.x/v2.x)无关。

| 轮次 | 结果 | 根因 | 修复 |
|------|------|------|------|
| 第 1 轮 自动评分 | 微调 = 基线(逐字相同) | PEFT 加载 VL 架构时模块名不匹配,`strict=False` 静默跳过全部权重 | 改用官方 export 路径合并;**判别法:两模型答案逐字相同 = 权重没生效** |
| 第 2 轮 关键词全中制 | 双方近零 | 评分过严,答出细节也得 0 分 | 放弃 |
| 第 3 轮 部分得分制 | 微调反降(0.485 vs 0.573) | 长度偏置:奖励 2000 字泛答案,惩罚 400 字精准答案 | 放弃自动分,**改专家逐题盲审** |
| 第 4 轮(v2.5 迁移期) 公式回退 | FP8 首跑 B 类 0.237 → 0.042"崩塌" | 评测脚本抄了旧版全中制公式 | **离线重算**恢复 0.233(与 SCNET 仅差 0.4%);答案全文落盘使重算成为可能 |
| 最终 | **8.08 vs 6.61** | — | 以"该具体漏洞的事实是否正确"为唯一标准 |

**核心教训:测不出 ≠ 没效果。四次反转全栽在度量上,不在训练上。** 自动评分与专家分的分歧归因详见评审报告第五节。

---

## 📁 项目结构

```
├── data/                  # 训练数据、83 题评测集、dataset_info
├── configs/               # 训练 yaml(8B 对照组 / 27B 主力)
├── docs/
│   ├── FINAL_EVAL_REPORT.md    # 专家评审报告(逐题 36 题评分表)
│   ├── FINETUNE_JOURNEY.md     # 40 小时全记录 + 28 坑踩坑实录
│   ├── SCNET_ENV_REBUILD.md    # 国产卡断网环境重建手册
│   └── technical_report.md     # 技术报告
├── server_openai.py       # OpenAI 兼容中转站(流式/思考/工具调用)
├── run_eval.py            # 评测脚本
├── merge_lora.py          # adapter 合并(带防呆校验)
├── docker/ & docker-compose.yml   # v1 遗留:Ollama + WebUI 容器编排
└── rag/                   # v1.5 遗留:BM25 知识库(63,520 条)
```

---

## 🏠 v1 基线:局域网安全 AI(Ollama + Docker,历史保留)

> **2026-03 的起点**:基于 Qwen2.5 的 Prompt 工程,通过 Ollama 本地加载 GGUF、Docker Compose 映射到局域网——团队成员零依赖即可使用。它的实验结论("纯提示工程无法注入领域知识")直接催生了 v2 的微调路线。代码完整保留在本仓库。

**技术栈**:Qwen2.5 + [Ollama](https://ollama.com/)(GGUF 运行时)+ Docker Compose + Flask API + Open WebUI

**快速启动**:

```bash
docker compose up -d
# Web 控制台: http://<你的IP>:3000 · API: http://<你的IP>:5000/api/predict
# GGUF 模型文件(qwen2.5-security.gguf)见 v1 Release: secgptlite_v1
```

| Ollama 启动 | 局域网 WebUI |
|:---:|:---:|
| ![ollama 启动](assets/screenshots/Snipaste_2026-03-01_00-21-46.png) | ![局域网 WebUI](assets/screenshots/Snipaste_2026-03-01_00-27-37.png) |

| Docker 启动 | 联网搜索 |
|:---:|:---:|
| ![Docker 启动](assets/screenshots/Snipaste_2026-03-01_00-28-31.png) | ![联网搜索](assets/screenshots/Snipaste_2026-03-01_00-44-59.png) |

**核心特性**:数据不出网(全本地推理,敏感内容不上传)、局域网共享、一条命令启动;Prompt 调优覆盖恶意代码静态分析、协议报文解读、渗透测试思路辅助、安全报告撰写四个子场景。

---

## 🗺️ 项目演进

- **v1.0**(2026-03):Prompt Engineering + Ollama/Docker 局域网原型(见上方 v1 基线)
- **v1.5**(2026-06):Qwen2.5-3B + QLoRA + BM25 RAG(本地 RTX 4060,14 小时)——结论:浅层数据 + 短 cutoff 微调无效(32/35 持平),这段"失败"直接定义了 v2 的设计
- **v2.0**(2026-08):Qwen3.8-27B + 深度数据工程 + 防泄漏评测——B 类 +83%
- **v2.5**(2026-08,**当前版本,即 [Release v2.5](https://github.com/kyzzniko-lang/Secgpt-lite/releases/tag/v2.5)**):CUDA 生产化迁移——vLLM + FP8 量化(52GB→28GB,速度 +60%,256K 上下文)、张量级合并校验 + 三引擎对照评测(±2% 无损)、+46 题评测扩充、静态演示站上线、LoRA adapter 发布 ModelScope
- **v3.0**(规划):RAG vs 微调对比实验、多评审人一致性(κ)、AWQ/GPTQ 量化对比、强模型横向对比

---

## 🛡️ 数据与合规

- 训练知识源:[PeiQi-WIKI-Book](https://github.com/PeiQi-WIKI-Book)(公开中文漏洞文库),合成数据仅用于安全研究与防御目的;
- holdout 设计与归一化包含匹配泄漏检查(0 命中);
- 微调版在安全场景的四种基线失败模式(虚构代码/否认漏洞/过度拒答/泛化拖延)见评审报告第四节。

---

## 🙏 致谢

- [Qwen](https://qwenlm.github.io/) - 基座模型
- [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) - 微调框架
- [PeiQi-WIKI-Book](https://github.com/PeiQi-WIKI-Book) - 中文漏洞知识库
- 国家超算互联网 - 免费算力支持
- 福建农林大学网络工程专业

## 📄 License

[Apache 2.0](LICENSE)
