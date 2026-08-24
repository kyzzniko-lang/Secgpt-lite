"""
SecGPT-Lite 启动脚本
BM25 检索 + QLoRA 微调模型
"""
import os
import re
import json
import torch
import jieba
from pathlib import Path
from rank_bm25 import BM25Okapi
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

# ============== 配置 ==============
BASE_MODEL = "/root/cybersecurity-finetune/models/Qwen2.5-3B-Instruct"
ADAPTER = "/root/cybersecurity-finetune/output/checkpoint-4600"
DATASET = "/root/cybersecurity-finetune/data/cybersecurity_dataset.json"


class SecGPTLite:
    def __init__(self):
        self.data = []
        self.bm25 = None
        self.model = None
        self.tokenizer = None

    def load_knowledge(self):
        """加载知识库"""
        print("📚 加载知识库...")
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
                        clean = re.sub(r'```[\s\S]*?```', '', out)
                        clean = re.sub(r'^#{1,6}\s+', '', clean, flags=re.MULTILINE)
                        self.data.append({
                            'q': inst,
                            'a': out[:2000],
                            'text': inst + ' ' + clean[:500]
                        })
                except:
                    continue

        tokens = [list(jieba.cut(d['text'])) for d in self.data]
        self.bm25 = BM25Okapi(tokens)
        print(f"   已索引 {len(self.data)} 条知识\n")

    def load_model(self):
        """加载模型"""
        print("🤖 加载 SecGPT-Lite 模型...")
        self.tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL, torch_dtype=torch.float16, device_map="auto", trust_remote_code=True
        )
        self.model = PeftModel.from_pretrained(self.model, ADAPTER)
        self.model.eval()
        print("   模型就绪\n")

    def ask(self, question, k=3):
        """提问"""
        # 检索
        tokens = list(jieba.cut(question))
        scores = self.bm25.get_scores(tokens)
        top = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]

        context = ""
        sources = []
        for i, idx in enumerate(top, 1):
            d = self.data[idx]
            context += f"参考{i}: {d['q']}\n{d['a'][:400]}\n\n"
            sources.append(d['q'])

        # 生成
        prompt = f"基于以下参考资料回答问题。\n\n参考资料：\n{context}\n问题：{question}\n回答："
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        with torch.no_grad():
            out = self.model.generate(
                **inputs, max_new_tokens=512,
                temperature=0.7, top_p=0.9, do_sample=True, repetition_penalty=1.1
            )
        answer = self.tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        return answer.strip(), sources


def main():
    print("=" * 50)
    print("  SecGPT-Lite 网络安全 AI 助手")
    print("=" * 50)

    ai = SecGPTLite()
    ai.load_knowledge()
    ai.load_model()

    print("✅ 系统就绪！输入问题开始对话，输入 quit 退出\n")

    while True:
        try:
            q = input("👤 你: ").strip()
            if q.lower() in ['quit', 'exit', 'q']:
                print("👋 再见！")
                break
            if not q:
                continue

            answer, sources = ai.ask(q)
            print(f"\n🤖 SecGPT: {answer}")
            print(f"\n📎 参考: {sources[0][:60]}...")
            print()

        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


if __name__ == "__main__":
    main()
