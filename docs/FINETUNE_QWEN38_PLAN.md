# Qwen3.8-27B 微调计划(SecGPT-Lite v2.5)

> 制定日期:2026-08-20 | 免费额度到期:2026-09-19(硬期限)
> 硬件:国家超算互联网 华中一区【A区】 异构加速卡BW(海光 DCU,64GB,DTK 26.04),最多 2 卡,共 100 免费卡时
> 上一轮教训(v1.5 实验):63K 浅层数据 + cutoff 256 + 5 题评测 → 微调前后 32/35 持平。本轮所有设计都针对这三个错误。

---

## 0. 总原则(先立规矩)

1. **评测先行**:没有 100 题评测集的基线分数,任何训练都不开始。
2. **数据质量 > 数据数量**:3~5K 精选样本,不要 63K 浅层问答。
3. **平台上只留小文件**:LoRA adapter(几百 MB)和评测结果,大模型权重用完即删。
4. **每一步都验证扣的是免费额度**(费用页"使用数量"应上涨),作业结束立即关机。
5. DTK 环境限制(贯穿全程):**不能用 bitsandbytes/QLoRA、默认关闭 flash-attention、PyTorch 是 2.9.0 dtk 定制版不能随意升级**。

## 1. 阶段划分与卡时预算

| 阶段 | 在哪 | 预计耗时 | 卡时消耗 | 截止建议 |
|------|------|---------|---------|---------|
| P0 数据与评测集准备 | 本地电脑(0 卡时) | 2~3 天 | 0 | 8/24 |
| P1 环境 + 冒烟 + 基线推理 | 超算 1 卡 | 1~2 天 | 6~10 | 8/27 |
| P2 正式微调 Qwen3.8-27B | 超算 2 卡 | 1 天 | 6~10 | 8/31 |
| P3 评测 + 导出 + 部署验证 | 超算 1 卡 + 本地 | 1 天 | 4~6 | 9/03 |
| P4 迭代 + GLM-4.7-Flash 对比(可选) | 超算 | 视情况 | 20~30 | 9/15 |

必做部分(P0~P3)合计约 **16~26 卡时**,全做约 36~56 卡时,100 卡时留有余量应对返工。

---

## 2. P0:本地准备(不花卡时,决定成败)

### 2.1 修推理代码(0.5 天)

`run.py` 的生成部分改用 chat template,这是上轮"微调无效"观感的放大器:

```python
# 旧:inputs = self.tokenizer(prompt, return_tensors="pt")...
# 新:
messages = [{"role": "user", "content": f"参考资料:\n{context}\n\n问题:{question}"}]
text = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = self.tokenizer(text, return_tensors="pt", return_attention_mask=True).to(self.model.device)
```

### 2.2 建评测集(1 天,最重要的投入)

- 规模:**100 题**,三类各占三分之一:
  - A 类"基础模型就会的"(如 nmap 命令)——用来确认不退步;
  - B 类"基础模型答不好、但知识库里有依据的"(PeiQi 漏洞库细节、OWASP 具体条目)——微调+RAG 应提分的主战场;
  - C 类"CTF 解题链"(给题目描述,要完整思路+payload)——最难,区分模型档次。
- 格式:JSON(`question / category / reference_answer / scoring_points`),评分点 3~5 条/题。
- 自动评分脚本:同一解码参数(temperature=0.3, top_p=0.8, max_new_tokens=1024)、固定 seed,按"评分点命中数"打分,输出分类小分。
- **A/B/C 分类是为了让提升可测量**——上轮 5 题全是 A 类,天花板效应测不出差异。

### 2.3 数据精选(1 天)

- 从 63K 里筛,入选标准:output 含完整可运行代码、或含分步推理过程、答案长度 > 400 字符;
- 去重(问题文本相似度)、去掉与评测集 B/C 类重叠的样本(防泄漏);
- 目标 **3~5K 条**,按 Qwen 对话格式组织成 LLaMA-Factory 的 sharegpt/alpaca 格式;
- `cutoff_len=1024`(上轮 256 截断了一半内容);
- 切分:train / val = 95% / 5%。

### 2.4 准备训练配置(0.5 天)

写两份 LLaMA-Factory yaml(见附录 A:8B 冒烟版、27B 正式版)+ `dataset_info.json`。全部文件打包,准备上传平台。

---

## 3. P1:平台环境 + 冒烟 + 基线(1 卡,6~10 卡时)

### 3.1 开实例与验证计费

1. 创建实例:**1 卡、华中一区、BW、镜像 PyTorch 2.9.0 (dtk26.04)**;
2. 首次验证:`python -c "import torch; print(torch.cuda.is_available())"` → 应为 True;
3. 跑 10 分钟小任务后查费用页"使用数量"是否上涨,确认扣免费额度。

### 3.2 装环境(预计踩坑区)

```bash
pip install llamafactory -i https://pypi.tuna.tsinghua.edu.cn/simple
# 或源码安装;禁止 pip install -U torch(会破坏 DTK 定制版)
```

### 3.3 冒烟测试(分两步,先后顺序重要)

- **第一步用 Qwen3-8B**(生态成熟):ModelScope 下载 → LoRA 跑 50 步 → 记录吞吐(tokens/s),用外推法估算 27B 训练时长;
- **第二步试载 Qwen3.8-27B**:只加载 + 推理 10 条。**这是全计划最大风险点**(模型发布仅一周,可能需要更新的 transformers,而 DTK 的 torch 版本可能装不上)。

### 3.4 风险决策树(Qwen3.8 在 DTK 上跑不起来时)

1. 优先尝试:LLaMA-Factory 指定新版 transformers 是否兼容当前 dtk torch;
2. 退一级:换 Qwen3.5/3.6 系列中间尺寸(上 ModelScope 确认可用型号);
3. 再退一级:换 GLM-4.7-Flash(2026-01 发布,生态相对成熟,MoE 训练配置另调);
4. 都不行:开平台工单问 DCU 支持计划,同时用 Qwen3-8B 完成本轮全流程(保底有结果)。

### 3.5 基线推理(必须做,约 2~4 卡时)

用 **Qwen3.8-27B 原版(未微调)** 在 100 题评测集上跑一遍,存下基线分数。没有这个数字,后面一切"提升"都无从谈起。

---

## 4. P2:正式微调(2 卡,6~10 卡时)

### 4.1 实例与并行策略(按风险递增排列)

- 首选:**2 卡 + DeepSpeed ZeRO-3**(权重分片每卡 ~27GB,最宽裕);
- 若 DeepSpeed 在 DTK 上不可用:退回 `device_map="auto"` 模型并行(层切分到两卡);
- 最差情况:单卡硬跑(54GB 权重 + batch=1 + 梯度检查点 + cutoff 降到 768,极限操作)。

### 4.2 关键超参(与上轮的差异标注)

| 参数 | 值 | 上轮 | 说明 |
|------|-----|------|------|
| quantization_bit | **不设置** | 4 | DTK 无 bitsandbytes,bf16 LoRA |
| lora_rank / alpha | 32 / 64 | 16 / 32 | 容量加大 |
| lora_target | all-linear | (未知) | 全线性层 |
| cutoff_len | **1024** | 256 | 不再截断 |
| learning_rate | 1e-4, cosine | 2e-4 | 样本少了,步子放缓 |
| per_device_batch × accum | 1 × 16 | 1 × 8 | 等效 batch 32(2 卡) |
| epochs | 3 | 2 | 3~5K 数据,过拟合风险低 |
| flash_attn | **关闭** | - | DTK 兼容优先 |
| save strategy | 只存 adapter,保留 best + last | - | 磁盘只有 50GB |

### 4.3 训练中盯三样

1. loss 是否稳定下降(前 100 步不降 → 停,查数据格式);
2. val loss 在第 2~3 epoch 是否回升(过拟合信号 → 用 best checkpoint);
3. 显存余量(<10% → 降 batch 或 cutoff)。

---

## 5. P3:评测与导出(4~6 卡时)

1. 合并 adapter(平台上做,内存够)→ 用与基线**完全相同**的解码参数跑 100 题;
2. 对比报告:总体分 + A/B/C 分类分,微调版 vs 基线版,**B 类应显著提升,C 类看运气,A 类不能退步**;
3. 导出两样东西回本地:① LoRA adapter + 训练配置(几百 MB);② 评测报告 JSON;
4. 磁盘清理:删掉平台上 54GB 的合并权重,只留 adapter;
5. 部署验证:adapter 下回本地后,可在 AutoDL 4090(¥2/时)按需开机,用 vLLM/Ollama 起 OpenAI 兼容接口,接现有的 `openai_server.py` 链路。

### 成功标准(事先定死,防止自欺)

- B 类提升 ≥ 15%;A 类退步 ≤ 5%;总体分提升 ≥ 10% → 判定"微调有效",进入 P4;
- 未达标 → 问题在数据,不在模型,回 P0 改数据,不烧卡调参。

---

## 6. P4:迭代与 GLM 对比(可选,20~30 卡时)

1. 数据迭代(优先级从高到低):加 CTF writeup 推理链数据 → 提高 B 类占比 → 调 epochs;
2. GLM-4.7-Flash 对比:**同一份数据、同一份评测集**跑一轮(注意 MoE 配置差异、total/active 参数),分数说话;
3. 若 GLM 胜出且想长期用:其激活 3B 的推理成本优势明显;
4. 9/15 前收尾,预留几天额度应急。

---

## 附录 A:训练配置模板(27B 正式版)

```yaml
### qwen38_27b_lora.yaml
model_name_or_path: /mnt/.../Qwen3.8-27B   # 平台文件存储路径
stage: sft
do_train: true
finetuning_type: lora
lora_rank: 32
lora_alpha: 64
lora_target: all
template: qwen3.8        # 以 LLaMA-Factory 实际支持的模板名为准
dataset: sec_filtered    # dataset_info.json 中注册
cutoff_len: 1024
learning_rate: 1.0e-4
lr_scheduler_type: cosine
warmup_ratio: 0.03
num_train_epochs: 3.0
per_device_train_batch_size: 1
gradient_accumulation_steps: 16
gradient_checkpointing: true
bf16: true
flash_attn: ""           # 关闭
deepspeed: examples/deepspeed/ds_z3_config.json  # DTK 不可用时删除此行并改 device_map
output_dir: /mnt/.../output/qwen38_sec
save_strategy: "no"      # 手动存 best/last,防磁盘爆
val_size: 0.05
per_device_eval_batch_size: 1
eval_strategy: steps
eval_steps: 100
logging_steps: 10
report_to: none
```

## 附录 B:卡时账本(随用随记)

| 日期 | 任务 | 卡数 | 时长 | 卡时 | 余额 |
|------|------|------|------|------|------|
| | | | | | 100 |
