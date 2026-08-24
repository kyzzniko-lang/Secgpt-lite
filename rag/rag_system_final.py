"""
SecGPT-Lite RAG 系统 - 最终版
使用 BM25 关键词检索 + 微调模型生成
"""
import os
import re
import json
import torch
import jieba
from rank_bm25 import BM25Okapi
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel


class SecGPTRAG:
    """SecGPT-Lite RAG 系统"""

    def __init__(self,
                 base_model_path="/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct",
                 adapter_path="/root/cybersecurity-finetune/output/checkpoint-4600",
                 dataset_path="/root/cybersecurity-finetune/data/cybersecurity_dataset.json"):

        self.base_model_path = base_model_path
        self.adapter_path = adapter_path
        self.dataset_path = dataset_path

        self.model = None
        self.tokenizer = None
        self.bm25 = None
        self.data = []

    def load_data(self):
        """加载并索引数据"""
        print("加载网络安全数据集...")
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                    inst = item.get('instruction', '').strip()
                    out = item.get('output', '').strip()
                    if inst and out:
                        # 清理 markdown
                        clean_out = re.sub(r'```[\s\S]*?```', '', out)
                        clean_out = re.sub(r'^#{1,6}\s+', '', clean_out, flags=re.MULTILINE)
                        clean_out = re.sub(r'\*{1,3}([^\*]+)\*{1,3}', r'\1', clean_out)
                        self.data.append({
                            'instruction': inst,
                            'output': out[:2000],
                            'clean_text': inst + ' ' + clean_out[:500]
                        })
                except:
                    continue

        print(f"加载了 {len(self.data)} 条数据")

        # 构建 BM25 索引
        print("构建 BM25 索引...")
        corpus_tokens = [list(jieba.cut(d['clean_text'])) for d in self.data]
        self.bm25 = BM25Okapi(corpus_tokens)
        print("BM25 索引构建完成！")

    def load_model(self):
        """加载微调模型"""
        print("加载基础模型...")
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.base_model_path, trust_remote_code=True
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            self.base_model_path,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True
        )

        print("加载 LoRA 适配器...")
        self.model = PeftModel.from_pretrained(self.model, self.adapter_path)
        self.model.eval()
        print("模型加载完成！")

    def retrieve(self, query, k=3):
        """BM25 检索"""
        query_tokens = list(jieba.cut(query))
        scores = self.bm25.get_scores(query_tokens)
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]

        results = []
        for idx in top_indices:
            results.append({
                'instruction': self.data[idx]['instruction'],
                'output': self.data[idx]['output'],
                'score': float(scores[idx])
            })
        return results

    def generate(self, query, context, max_new_tokens=512):
        """生成回答"""
        prompt = f"""基于以下参考资料回答问题。如果资料中没有相关信息，请根据你的知识回答。

参考资料：
{context}

问题：{query}

回答："""

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
                repetition_penalty=1.1
            )
        response = self.tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        return response.strip()

    def query(self, question, k=3):
        """完整 RAG 查询"""
        # 检索
        docs = self.retrieve(question, k=k)

        # 构建上下文
        context = "\n\n".join([
            f"【参考{i+1}】{d['instruction']}\n{d['output'][:500]}"
            for i, d in enumerate(docs)
        ])

        # 生成
        answer = self.generate(question, context)

        return {
            'question': question,
            'answer': answer,
            'sources': docs
        }

    def chat(self):
        """交互式对话"""
        print("\n" + "=" * 60)
        print("SecGPT-Lite RAG 系统 (BM25 + QLoRA)")
        print("输入问题进行查询，输入 'quit' 退出")
        print("=" * 60)

        while True:
            query = input("\n请输入问题: ").strip()
            if query.lower() in ['quit', 'exit', 'q']:
                print("再见！")
                break
            if not query:
                continue

            try:
                result = self.query(query)
                print("\n" + "=" * 60)
                print("回答:")
                print(result['answer'])
                print("\n" + "-" * 60)
                print("参考来源:")
                for i, src in enumerate(result['sources'], 1):
                    print(f"  [{i}] (相关度: {src['score']:.2f}) {src['instruction'][:80]}")
            except Exception as e:
                print(f"查询出错: {e}")


def main():
    rag = SecGPTRAG()
    rag.load_data()
    rag.load_model()

    # 测试
    test_queries = [
        "什么是SQL注入攻击？如何防御？",
        "Redis未授权访问漏洞如何利用？",
        "Nmap扫描工具有哪些主要功能？",
    ]

    print("\n" + "=" * 60)
    print("测试 RAG 查询")
    print("=" * 60)

    for q in test_queries:
        result = rag.query(q)
        print(f"\n问题: {q}")
        print("-" * 60)
        print(f"回答: {result['answer'][:300]}...")
        print(f"参考: {result['sources'][0]['instruction'][:80]}")

    # 交互式对话
    rag.chat()


if __name__ == "__main__":
    main()
