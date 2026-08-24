# -*- coding: utf-8 -*-
"""合并 LoRA adapter 到基座 v2
修复:必须用 config.architectures 声明的原始类(完整 VL 架构)加载,
与 LLaMA-Factory 训练时的模块路径完全一致;AutoModelForCausalLM 会映射到
纯文本类导致 adapter 权重静默不载入(lora_B 全零,合并=加零)。

防呆(坑8):检查 lora_B 权重非零——模块存在不等于权重载入。
用法: python merge_lora2.py <base_dir> <adapter_dir> <out_dir>
"""
import sys
import torch
import transformers
from transformers import AutoConfig, AutoTokenizer
from peft import PeftModel

base_dir, adapter_dir, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]

cfg = AutoConfig.from_pretrained(base_dir, trust_remote_code=True)
arch = cfg.architectures[0]
cls = getattr(transformers, arch)
print("loading base with class:", arch, flush=True)
model = cls.from_pretrained(
    base_dir, torch_dtype=torch.bfloat16, device_map="auto",
    trust_remote_code=True)

print("applying adapter:", adapter_dir, flush=True)
model = PeftModel.from_pretrained(model, adapter_dir)

nb = nz = 0
for name, p in model.named_parameters():
    if "lora_B" in name:
        nb += 1
        if p.abs().max().item() > 0:
            nz += 1
print(f"lora_B nonzero: {nz}/{nb}", flush=True)
if nz == 0:
    raise SystemExit("FATAL: adapter 权重未载入(lora_B 全零),禁止合并空壳!")
if nz < nb * 0.9:
    raise SystemExit(f"FATAL: 仅 {nz}/{nb} 个 lora_B 非零,大部分权重未载入!")

model = model.merge_and_unload()
print("merged, saving ->", out_dir, flush=True)
model.save_pretrained(out_dir, safe_serialization=True, max_shard_size="5GB")

tok = AutoTokenizer.from_pretrained(base_dir, trust_remote_code=True)
tok.save_pretrained(out_dir)
print("DONE", flush=True)
