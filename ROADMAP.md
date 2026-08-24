# SecGPT-Lite 发展路线图

## 版本规划

### v1.0 - 基础版本 ✅
- [x] 基于 Qwen2.5 的 Prompt Engineering
- [x] Docker 容器化部署
- [x] Ollama 本地运行
- [x] Flask API 接口
- [x] 局域网 WebUI 访问

### v1.5 - 微调版本 ✅
- [x] QLoRA 微调训练
- [x] 63K 网络安全数据集
- [x] 微调前后对比实验
- [x] 技术水准评估

### v2.0 - RAG 增强版本 ✅
- [x] BM25 关键词检索 (jieba 分词)
- [x] 知识库构建 (63,520 条网络安全数据)
- [x] 检索增强生成 (RAG)
- [x] 本地运行脚本 (run.py)

### v3.0 - 多模态版本 🔜
- [ ] 代码分析能力
- [ ] 流量可视化
- [ ] 恶意样本检测
- [ ] 安全报告自动生成

---

## 技术演进

```
v1.0 (Prompt Engineering)
    ↓
v1.5 (QLoRA 微调)
    ↓
v2.0 (RAG 知识库)
    ↓
v3.0 (多模态)
```

---

## 数据集演进

| 版本 | 数据规模 | 数据来源 |
|------|---------|---------|
| v1.0 | Prompt 模板 | 手工编写 |
| v1.5 | 63,527 条 | HuggingFace 开源数据集 |
| v2.0 | 63,520 条 | HuggingFace + OWASP + PeiQi Wiki |
| v3.0 | 200K+ 条 | 多模态数据 |

---

## 硬件需求

| 版本 | 最低配置 | 推荐配置 |
|------|---------|---------|
| v1.0 | 4GB RAM | 8GB RAM |
| v1.5 | 8GB VRAM | 16GB VRAM |
| v2.0 | 8GB RAM | 8GB VRAM (GPU 加速) |
| v3.0 | 24GB VRAM | 48GB VRAM |

---

## 贡献指南

欢迎贡献代码、数据或文档！请参考：
- [贡献指南](CONTRIBUTING.md)
- [代码规范](CODE_OF_CONDUCT.md)
