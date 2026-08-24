# -*- coding: utf-8 -*-
"""经 vLLM OpenAI API 跑 83 题评测
用法: python eval_vllm.py <model_name> <out.json> [base_url]
与原 run_eval.py 同参数:thinking off, t=0.3, 1024 tokens;答案全文保存供盲审
"""
import json, re, sys, time, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
MODEL = sys.argv[1] if len(sys.argv) > 1 else "qwen3.8-27b-sec"
OUT = BASE / (sys.argv[2] if len(sys.argv) > 2 else "results_vllm.json")
URL = (sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:8000") + "/v1/chat/completions"


def norm(s):
    return re.sub(r"\s+", "", s.lower())


def ask(q):
    body = {"model": MODEL,
            "messages": [{"role": "user", "content": q}],
            "max_tokens": 1024, "temperature": 0.3, "top_p": 0.8,
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"]


def main():
    evals = []
    for f in (sys.argv[4:] or ["eval_a_class.json", "eval_bc_class.json"]):
        evals.extend(json.loads((BASE / f).read_text(encoding="utf-8")))
    results = []
    t0 = time.time()
    for i, ev in enumerate(evals, 1):
        for attempt in range(3):
            try:
                ans = ask(ev["question"])
                break
            except Exception as e:
                print(f"q{i} attempt{attempt} err {str(e)[:60]}", flush=True)
                time.sleep(10)
        else:
            ans = ""
        ans_n = norm(ans)
        hits = [sum(norm(k) in ans_n for k in p["keywords"]) / len(p["keywords"])
                if p["keywords"] else 0.0
                for p in ev.get("scoring_points", [])]
        score = sum(hits) / len(hits) if hits else 0.0
        results.append({"id": ev.get("id"), "category": ev["category"],
                        "question": ev["question"],
                        "reference": ev.get("reference", ""),
                        "score": score,
                        "answer": ans, "answer_len": len(ans)})
        if i % 10 == 0:
            m = sum(r["score"] for r in results) / len(results)
            print(f"[{i}/{len(evals)}] kw_mean={m:.3f} "
                  f"elapsed={time.time()-t0:.0f}s", flush=True)
        OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    summary = {"model": MODEL, "total": len(results),
               "kw_mean": sum(r["score"] for r in results) / len(results)}
    for cat in sorted(set(r["category"] for r in results)):
        sub = [r for r in results if r["category"] == cat]
        summary[f"cat_{cat}"] = {"n": len(sub),
                                 "kw_mean": sum(r["score"] for r in sub) / len(sub)}
    (BASE / (OUT.stem + "_summary.json")).write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
