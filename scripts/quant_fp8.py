# -*- coding: utf-8 -*-
"""FP8 W8A8-dynamic 量化(llm-compressor SimpleQuantizer,免校准数据)
52GB bf16 → ~27GB fp8,解码显存读取减半 → 速度约 2x;精度损失 <1%
用法: python quant_fp8.py <in_dir> <out_dir>
"""
import sys
import torch
from transformers import AutoConfig, AutoTokenizer
import transformers
from llmcompressor.entrypoints import oneshot
from llmcompressor.modifiers.quantization import QuantizationModifier

src, dst = sys.argv[1], sys.argv[2]

cfg = AutoConfig.from_pretrained(src, trust_remote_code=True)
cls = getattr(transformers, cfg.architectures[0])  # Qwen3_5ForConditionalGeneration
print("quantizing:", cls.__name__, flush=True)

model = cls.from_pretrained(
    src, torch_dtype=torch.bfloat16, device_map={"": 0}, trust_remote_code=True)
tok = AutoTokenizer.from_pretrained(src, trust_remote_code=True)

recipe = QuantizationModifier(
    targets="Linear", scheme="FP8_DYNAMIC", ignore=["lm_head"])

oneshot(model=model, tokenizer=tok, recipe=recipe)
model.save_pretrained(dst, save_compressed=True, save_original_format=False,
                      max_shard_size="4GB")
tok.save_pretrained(dst)
print("QUANT_DONE", flush=True)
