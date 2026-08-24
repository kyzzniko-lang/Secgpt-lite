#!/bin/bash
# vLLM FP8 服务启动器(含思考分离+工具解析;僵尸显存清理)
pkill -9 -f 'vllm serve' 2>/dev/null
pkill -9 -f 'VLLM::' 2>/dev/null
pkill -9 -f 'EngineCore' 2>/dev/null
for i in $(seq 1 12); do
  V=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
  [ "$V" -lt 1000 ] && break
  sleep 5
done
export VLLM_USE_FLASHINFER_SAMPLER=0
cd /root/autodl-tmp
setsid nohup /root/miniconda3/bin/vllm serve /root/autodl-tmp/sec_fp8 \
  --served-model-name qwen3.8-27b-sec \
  --port 8801 \
  --max-model-len 262144 \
  --gpu-memory-utilization 0.92 \
  --enable-auto-tool-choice \
  --tool-call-parser qwen3_xml \
  --reasoning-parser qwen3 \
  > /root/autodl-tmp/vllm.log 2>&1 < /dev/null &
echo "LAUNCHED pid=$!"
