# SecGPT-Lite v2 微调全记录(含踩坑实录)

> 时间:2026-08-20 19:40 ~ 08-22(约 40 小时,横跨三个通宵)
> 平台:国家超算互联网 华中一区【A区】免费试用(100 卡时,异构加速卡 BW / 海光 DCU,2×64GB)
> 成果:Qwen3.8-27B 微调版(专家评审 8.08/10,基线 6.61)、8B 对照组、OpenAI 兼容中转站、完整可复现流程
> 配套文档:[FINAL_EVAL_REPORT.md](FINAL_EVAL_REPORT.md)(评审报告)、[SCNET_ENV_REBUILD.md](SCNET_ENV_REBUILD.md)(重建手册)

---

## 一、目标与背景

上一轮实验(v1.5,RTX 4060 本机)的教训:63K 浅层问答数据 + cutoff 256 + 5 题人工评测 → 微调前后 32/35 持平。本轮针对性重新设计:

1. **数据**:PeiQi 漏洞库(686 篇,通用模型未见的中文漏洞细节)API 合成 + 38.6 万条大池精选;
2. **评测**:83 题三分类(A 基础 30 / B 漏洞细节 36 / C CTF 思路 17),B 类出自**未参与训练的 holdout 文档**(防泄漏);
3. **模型**:Qwen3.8-27B(2026-08-14 发布,与 Qwen3.5/3.6 同构,`model_type: qwen3_5`)。

## 二、资源与环境

| 组件 | 详情 |
|------|------|
| 算力 | 2× BW(海光 DCU,64GB HBM,DTK 26.04),免费 100 卡时,实例 72h 生命周期 |
| 软件 | PyTorch 2.9.0+das.opt1.dtk2604(DTK 定制版)、transformers 5.6.0、LLaMA-Factory |
| 限制 | **实例完全断网**(所有依赖离线传)、无 CUDA(bitsandbytes/flash-attn/vLLM 不可用) |
| 持久存储 | `/public/home/ackubswoti`(登录节点与实例共享,9.2PB 文件系统,实例销毁不丢) |
| 登录节点 | `ssh -p 65032 ackubswoti@zzeshell.scnet.cn`(免密) |

**离线安装三原则**(详见重建手册):wheel 离线包 `--no-deps` 安装;绝不在线动 torch;DTK 环境每会话 `source /opt/dtk-26.04/env.sh`。

## 三、数据工程

### 3.1 合成流水线(PeiQi → 667 条)
- 原料:`PeiQi0/PeiQi-WIKI-Book`(官方仓库已迁移,原地址 404);
- 226 篇有效文档(>1.5KB),每 20 篇留 1 篇做 holdout(12 篇,只出评测题不进训练);
- 4 篇打包一次调用(免费 API 限速 ~4-5 次/分钟,打包把调用量砍到 1/4);
- 数据格式:alpaca(instruction/input/output),**注意 input 字段必须显式存在(可为空串)**。

### 3.2 大池筛选(38.6 万 → 2000 条)
- 标准:output > 400 字符、含代码块或分步结构、instruction 归一化去重、随机采样定容。

### 3.3 二次清洗(训练首启失败后)
- **剔除 58 条含 `<video>`/`<image>` 字面标签**的样本——多模态模板的消息校验会直接报错;
- **剔除 942 条 instruction > 3000 字符**的论文全文(56 万 token 的垃圾,cutoff 1024 下本来就是死数据);
- 最终 2667 条;泄漏检查(训练题 vs 评测题归一化包含匹配)**0 命中**。

## 四、训练

| 项 | 8B(对照组) | 27B(主力) |
|----|------------|-----------|
| 配置 | LoRA r=32/α=64,cutoff 1024,lr 1e-4,3 epochs,bf16,sdpa(math 后端) | 同左 |
| 并行 | 2 卡 DDP(torchrun 自动) | 同左 |
| 耗时 | **33 分钟**(309 步,2.5 样本/秒) | **4h12m**(309 步,0.32 样本/秒) |
| loss | 0.50 → 0.20 | 0.50 → 0.4216 |
| 产物 | adapter 349MB | adapter 934MB + **export 合并完整模型 52GB** |

## 五、评测三轮修正史(本项目的"度量陷阱"教科书)

| 轮次 | 结果 | 发现的问题 |
|------|------|-----------|
| v1 | 27B 微调 = 基线(**83 题答案逐字相同**) | PEFT 加载 adapter 时 VL 架构模块名不匹配,`strict=False` **静默跳过全部权重**,992 个零初始化空壳("loaded"≠"生效") |
| v2 | 关键词全中制:基线 B 类 0.063,人人近零 | **评分过严**——答出细节也得 0 分;且长答案天然占优 |
| v3 | 部分得分制:微调总分反降(0.485 vs 0.573) | **长度偏置**——微调学会"400 字精炼"风格(答案均长 443 vs 基线 1933 字),关键词覆盖吃亏 |
| 最终 | **专家逐题盲审**(B 类 36 题全量) | 微调 **7.7 vs 基线 4.2**;总分 **8.08 vs 6.61**;定性证据:微调能答出 do_action、unlockString、itbox_pi/run.php 等真实细节,基线大量虚构代码/否认漏洞存在 |

**核心教训:测不出 ≠ 没效果。三次"反转"全栽在度量上,不在训练上。**

## 六、中转站(OpenAI 兼容服务)演进

纯手写 FastAPI + transformers,最终具备:Bearer 鉴权、流式 SSE、思考模式(reasoning_content 分离)、**双格式工具调用解析**(Qwen3 JSON 格式 + Qwen3.5/3.8 XML 格式)、长提示防护、取消中止。连接方式:`http://127.0.0.1:8801/v1`(SSH 隧道)。

---

## 七、踩坑大全(按类别,共 28 坑)

### A. DTK/国产卡环境(7 坑)
1. **`libgalaxyhip.so.5` 找不到**:非交互 SSH 不加载 DTK 环境 → 每条命令 `source /opt/dtk-26.04/env.sh`;
2. **numpy 2.x 与 DTK torch 不兼容**(按 numpy1.x 编译):bundle 装完必须强制降回 1.26.4;
3. **PyPI 版 torch 会覆盖 DTK 定制版**:离线包必须剔除 torch 全家桶后 `--no-deps` 安装;
4. **torchaudio/torchvision 硬依赖**:用桩模块绕过 pip 解析,但**桩会被真调用**——最终把 pil_to_tensor/resize/normalize 写成基于 numpy/PIL/torch 的真实现,还要导出 InterpolationMode 枚举、处理 4D 张量广播;
5. **SDPA 的 flash/mem-efficient 后端损坏**(`flash_attn_2_cuda*.so` 报错):用 `sitecustomize.py` 全局强制 math 后端;
6. **LLaMA-Factory 禁止 torch2.9+Conv3D**(VL 模型视觉塔误伤纯文本训练):源码第 202 行 raise 改 logger.warning;
7. **flash_attn 参数不接受空串**:用 `flash_attn: sdpa` 显式指定。

### B. PEFT/模型(2 坑)
8. **adapter 静默失效**(最大暗坑):PeftModel 加载 VL 架构时名字对不上,strict=False 跳过全部权重,行为与基线完全一致——**判别法:两模型答案逐字相同 = 权重没生效**;正解:用 `llamafactory-cli export` 官方路径合并;
9. **Qwen3.5/3.6/3.8 同构但叫法混乱**:三者 `model_type` 均为 qwen3_5,transformers 5.6.0 直接支持,无需升级。

### C. 数据(3 坑)
10. **`<video>` 字面标签触发多模态校验崩溃**(见 3.3);
11. **alpaca 数据必须带 input 字段**(空串也行),llamafactory 转换器无条件访问;
12. **演示数据集(alpaca_zh_demo)需联网下载**,断网环境必须自备数据。

### D. 运维/Shell(6 坑)
13. **`pkill -f` 自杀**(连踩 4 次):匹配串出现在自己 bash 的命令行里就杀自己——解法:方括号技巧 `[s]erver_openai`、按 PID 杀、或干脆用健康检查代替进程匹配;
14. **`cd X && A & B &` 中 B 不继承 cd**:B 在原目录找文件失败——远程启动一律绝对路径;
15. **僵尸显存**:崩溃进程的显存不即时回收,后续 OOM——重启前确认 rocm-smi 归零;
16. **实例断网**:一切依赖本地下载再 scp;模型传输用 tar over SSH 管道(~6MB/s,52GB 约 2.5h);
17. **SSH 隧道会悄悄断**:加 ServerAliveInterval,配合服务端看门狗自愈;
18. **聊天窗口粘贴私钥必损坏**(base64 丢字符)——凭证只走文件。

### E. 中转站/Agent 协议(4 坑)
19. **网关拦原始中文字节**(第三方 API):JSON 序列化 `ensure_ascii=True` 全转义即通;顺带:默认 Python UA 被风控 → 加浏览器 UA;
20. **工具调用格式代差**:Qwen3 用 JSON、Qwen3.5/3.8 用 XML(`<function=X><parameter=y>`),解析器要双格式兼容;
21. **opencode 回传消息崩模板**:assistant 带 tool_calls 时 content=null、arguments 是 JSON 字符串,而 Qwen3.5 模板要求字符串内容和字典参数——进模板前统一清洗;**"chat template not applicable" 型报错要先怀疑消息结构**;
22. **长上下文三连**:①math 注意力 O(seq²) 显存,1 万 token 提示直接 OOM → 必须截断;②截断不能砍工具定义(模型会陷入"想用工具不会用"的死循环)→ **按消息丢老轮次,system+tools 永不截**;③客户端取消后生成线程攥锁不放(最长 30 分钟)→ StoppingCriteria + 断开事件,取消即中止。

---

## 八、资产清单(全部在持久存储 `/public/home/ackubswoti/secgpt/`)

- `models/Qwen3.8-27B-sec`:微调合并完整模型 51GB(含 Ollama Modelfile)
- `models/Qwen3.8-27B`、`models/Qwen3-8B`:基座
- `adapter_27b_backup`、`adapter_8b_backup`:LoRA adapter
- 数据全套:train_clean.json(1725/2667 两版)、评测 83 题、dataset_info
- 脚本全套:server_openai.py(中转站)、run_eval.py、合成/筛选/检查流水线、watchdog
- 本地备份:`D:\AI_models\downloads\synth\`(全部同名文件)

## 九、一句话总结

40 小时里用一台免费国产卡断网机器,完成了数据合成、双模型微调、三轮度量修正、专家评审和一个能扛住真实 agent 折腾的推理服务——**22 个坑全部有解且已记录在案,这套流程现在是可复现的**。

---

## 十、CUDA 迁移实录(08-22 下午,RTX PRO 6000 96GB 租用机)

40 小时 DCU 篇章闭幕后数小时内的续篇:基座从 ModelScope 拉取 + adapter 934MB 上传 → 合并 → FP8 量化(52GB→28GB)→ vLLM 服务(256K 上下文、~48 tok/s、工具调用+思考分离)。合并产物经张量级对比验证与原 llamafactory export 数值一致;三种推理栈关键词分对照(SCNET-HF 0.485 / CUDA-bf16 0.496 / CUDA-FP8 0.475)证明迁移与量化无损。同日扩充 46 题评测集(B2 加深/D 外部零泄漏/R 鲁棒性)。

### F. CUDA/vLLM 迁移(6 坑)
23. **`AutoModelForCausalLM` 对 `qwen3_5` VL 架构映射纯文本类** → adapter 权重静默不载入(peft 注入 233M 模块但 lora_B 全零,合并=加零)。正解:用 `config.architectures[0]` 反射原始类加载;**防呆必须查 lora_B 权重非零,数参数个数没用**(坑 8 的镜像版,同一陷阱两次入门);
24. **vLLM 0.27 工具解析器改名**:合法名是 `qwen3_xml` 不是 `qwen3`;且必须同时开 `--enable-auto-tool-choice` 否则 opencode 的 `tool_choice:"auto"` 直接 400;
25. **FlashInfer 在 sm_120 检测失败**("requires sm75 or higher"误报)→ `VLLM_USE_FLASHINFER_SAMPLER=0` 绕过;
26. **僵尸显存 CUDA 版**:崩溃的 EngineCore 子进程会改进程名,`pkill -f 'vllm serve'` 杀不干净,必须连 `VLLM::`/`EngineCore` 模式一起杀并等显存归零再启动;
27. **混合注意力架构限制**:强制开前缀缓存会引擎崩溃(v0.27 不支持);bf16 权重下 Mamba 状态缓存块不足会限制 `max_num_seqs`(需显式调低);
28. **vLLM 无默认重复惩罚**:思考模式内一旦循环可空转满 32000 max_tokens(表现为"卡住不输出"但 GPU 满转)→ 模型目录放 `generation_config.json` 注入 `repetition_penalty: 1.05`。

### 第四次度量陷阱(当日)
FP8 首跑 83 题 B 类 0.237→0.042"崩塌",一度怀疑量化损毁——实际是评测脚本抄了旧版**全中制**评分公式(SCNET 正式评测用**部分得分制**)。离线重算后 FP8 B 类 0.233,与 SCNET 仅差 0.4%。**教训加码:迁移评测工具时,评分公式要和历史逐行比对;答案全文落盘让"离线重算"成为可能——这本身就是留档的价值。**
