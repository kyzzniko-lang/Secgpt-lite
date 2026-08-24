"""
SecGPT-Lite API 服务
使用 FastAPI 构建的 RESTful API
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import time
import uvicorn
from rag.rag_system_final import SecGPTRAG

# 初始化 FastAPI
app = FastAPI(
    title="SecGPT-Lite API",
    description="网络安全 AI 助手 API",
    version="2.0.0",
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化 RAG 系统
print("正在加载 SecGPT-Lite...")
rag = SecGPTRAG()
rag.load_data()
rag.load_model()
print("✓ SecGPT-Lite 加载完成")

# 请求模型
class QueryRequest(BaseModel):
    question: str
    top_k: int = 3

class CodeAnalysisRequest(BaseModel):
    code: str
    language: str = "python"

class BatchQueryRequest(BaseModel):
    questions: List[str]
    top_k: int = 3

# 响应模型
class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[dict]
    response_time: float

class HealthResponse(BaseModel):
    status: str
    model: str
    version: str

# API 路由
@app.get("/", response_model=HealthResponse)
async def root():
    """健康检查"""
    return {
        "status": "healthy",
        "model": "SecGPT-Lite v2.0",
        "version": "2.0.0",
    }

@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """单个问题查询"""
    try:
        start_time = time.time()
        result = rag.query(request.question, k=request.top_k)
        response_time = time.time() - start_time

        return {
            "question": request.question,
            "answer": result['answer'],
            "sources": result['sources'],
            "response_time": round(response_time, 3),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/batch")
async def batch_query(request: BatchQueryRequest):
    """批量问题查询"""
    try:
        results = []
        for question in request.questions:
            start_time = time.time()
            result = rag.query(question, k=request.top_k)
            response_time = time.time() - start_time

            results.append({
                "question": question,
                "answer": result['answer'],
                "sources": result['sources'],
                "response_time": round(response_time, 3),
            })

        return {"results": results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze-code")
async def analyze_code(request: CodeAnalysisRequest):
    """代码安全分析"""
    try:
        prompt = f"""请分析以下{request.language}代码中的安全漏洞：

```{request.language}
{request.code}
```

请指出：
1. 存在的安全漏洞
2. 漏洞风险等级（高/中/低）
3. 修复建议"""

        start_time = time.time()
        result = rag.query(prompt)
        response_time = time.time() - start_time

        return {
            "code": request.code,
            "language": request.language,
            "analysis": result['answer'],
            "response_time": round(response_time, 3),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
async def get_stats():
    """获取系统统计信息"""
    return {
        "knowledge_base_size": len(rag.data),
        "model": "Qwen2.5-3B-Instruct + QLoRA",
        "retrieval_method": "BM25",
        "features": [
            "智能问答",
            "代码分析",
            "威胁情报",
        ],
    }

# 启动
if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        workers=1,
    )
