"""
SecGPT-Lite OpenAI 兼容 API 服务器
支持 Open WebUI 等标准 OpenAI 客户端
"""
import os
import json
import time
import torch
import uvicorn
import jieba
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from contextlib import asynccontextmanager
from rank_bm25 import BM25Okapi
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer
from peft import PeftModel
from threading import Thread

# ============== 配置 ==============
BASE_MODEL = "/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct"
ADAPTER = "/root/cybersecurity-finetune/output/checkpoint-4600"
DATASET = "/root/cybersecurity-finetune/data/cybersecurity_dataset.json"

# 全局变量
model = None
tokenizer = None
bm25 = None
knowledge_data = []

# ============== 数据模型 ==============
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str = "secgpt-lite"
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.7
    top_p: Optional[float] = 0.9
    max_tokens: Optional[int] = 512
    stream: Optional[bool] = False

class ModelInfo(BaseModel):
    id: str
    object: str = "model"
    created: int
    owned_by: str = "secgpt-lite"

# ============== 初始化函数 ==============
def load_knowledge_base():
    """加载知识库并构建 BM25 索引"""
    global bm25, knowledge_data

    print("加载知识库...")
    if not os.path.exists(DATASET):
        print(f"警告: 知识库文件不存在 {DATASET}")
        return

    with open(DATASET, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
                inst = item.get('instruction', '').strip()
                out = item.get('output', '').strip()
                if inst and out:
                    import re
                    clean = re.sub(r'```[\s\S]*?```', '', out)
                    clean = re.sub(r'^#{1,6}\s+', '', clean, flags=re.MULTILINE)
                    knowledge_data.append({
                        'q': inst,
                        'a': out[:2000],
                        'text': inst + ' ' + clean[:500]
                    })
            except:
                continue

    if knowledge_data:
        tokens = [list(jieba.cut(d['text'])) for d in knowledge_data]
        bm25 = BM25Okapi(tokens)
        print(f"已索引 {len(knowledge_data)} 条知识")
    else:
        print("警告: 知识库为空")

def load_model():
    """加载模型"""
    global model, tokenizer

    print("加载分词器...")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)

    print("加载基础模型...")
    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True
    )

    print("加载 LoRA 适配器...")
    model = PeftModel.from_pretrained(model, ADAPTER)
    model.eval()
    print("模型加载完成！")

def retrieve_context(query, k=3):
    """BM25 检索相关知识"""
    if bm25 is None or not knowledge_data:
        return ""

    tokens = list(jieba.cut(query))
    scores = bm25.get_scores(tokens)
    top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]

    context = ""
    for i, idx in enumerate(top_indices, 1):
        d = knowledge_data[idx]
        context += f"参考{i}: {d['q']}\n{d['a'][:400]}\n\n"

    return context

def generate_response(messages, temperature=0.7, top_p=0.9, max_tokens=512):
    """生成回答"""
    # 构建对话消息
    chat_messages = []

    # 系统提示
    system_content = "你是 SecGPT-Lite，一个专注于网络安全领域的 AI 助手。请简洁、准确地回答问题。"
    chat_messages.append({"role": "system", "content": system_content})

    # 添加历史消息
    for msg in messages:
        if msg.role in ["user", "assistant"]:
            chat_messages.append({"role": msg.role, "content": msg.content})

    # 使用 Qwen2.5 的对话模板
    text = tokenizer.apply_chat_template(
        chat_messages,
        tokenize=False,
        add_generation_prompt=True
    )

    # 生成
    inputs = tokenizer(text, return_tensors="pt").to(model.device)
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            do_sample=True,
            repetition_penalty=1.1,
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
        )

    # 只取新生成的 token
    new_tokens = outputs[0][inputs["input_ids"].shape[1]:]
    response = tokenizer.decode(new_tokens, skip_special_tokens=True)

    # 清理：去掉可能的后续用户/助手标记
    for stop_marker in ["\n用户:", "\nUser:", "用户:", "User:", "\nHuman:", "Human:"]:
        if stop_marker in response:
            response = response[:response.index(stop_marker)]

    return response.strip()

# ============== FastAPI 应用 ==============
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时加载
    load_knowledge_base()
    load_model()
    yield
    # 关闭时清理
    pass

app = FastAPI(
    title="SecGPT-Lite API",
    description="OpenAI 兼容的 SecGPT-Lite API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============== API 端点 ==============
@app.get("/")
async def root():
    """健康检查"""
    return {
        "status": "ok",
        "model": "SecGPT-Lite",
        "version": "1.0.0"
    }

@app.get("/v1/models")
async def list_models():
    """列出可用模型"""
    return {
        "object": "list",
        "data": [
            {
                "id": "secgpt-lite",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "secgpt-lite",
                "permission": [],
                "root": "secgpt-lite",
                "parent": None,
            }
        ]
    }

@app.post("/v1/chat/completions")
async def create_chat_completion(request: ChatCompletionRequest):
    """Chat Completion API (OpenAI 兼容)"""
    try:
        start_time = time.time()

        # 生成回答
        answer = generate_response(
            request.messages,
            temperature=request.temperature,
            top_p=request.top_p,
            max_tokens=request.max_tokens
        )

        # 计算 token 数量（估算）
        prompt_tokens = sum(len(m.content) // 2 for m in request.messages)
        completion_tokens = len(answer) // 2

        response = {
            "id": f"chatcmpl-{int(time.time())}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": answer
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            }
        }

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/v1/completions")
async def create_completion(request: dict):
    """Legacy Completions API"""
    try:
        prompt = request.get("prompt", "")
        max_tokens = request.get("max_tokens", 512)
        temperature = request.get("temperature", 0.7)

        # 构建消息格式
        messages = [ChatMessage(role="user", content=prompt)]

        answer = generate_response(messages, temperature=temperature, max_tokens=max_tokens)

        return {
            "id": f"cmpl-{int(time.time())}",
            "object": "text_completion",
            "created": int(time.time()),
            "model": request.get("model", "secgpt-lite"),
            "choices": [
                {
                    "text": answer,
                    "index": 0,
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": len(prompt) // 2,
                "completion_tokens": len(answer) // 2,
                "total_tokens": (len(prompt) + len(answer)) // 2
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============== 启动 ==============
if __name__ == "__main__":
    print("=" * 50)
    print("  SecGPT-Lite OpenAI 兼容 API 服务器")
    print("=" * 50)
    print()
    print("API 端点:")
    print("  - Chat: http://localhost:8000/v1/chat/completions")
    print("  - Models: http://localhost:8000/v1/models")
    print()

    uvicorn.run(
        "openai_server:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        workers=1,
    )
