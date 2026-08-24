"""
SecGPT-Lite Web UI
使用 Gradio 构建的 Web 界面
"""
import gradio as gr
import time
from rag.rag_system_final import SecGPTRAG

# 初始化 RAG 系统
print("正在加载 SecGPT-Lite...")
rag = SecGPTRAG()
rag.load_data()
rag.load_model()
print("✓ SecGPT-Lite 加载完成")

def chat(message, history):
    """聊天函数"""
    try:
        # 记录开始时间
        start_time = time.time()

        # RAG 查询
        result = rag.query(message)

        # 计算响应时间
        response_time = time.time() - start_time

        # 格式化回答
        answer = result['answer']

        # 添加参考来源
        sources = result['sources']
        if sources:
            answer += "\n\n---\n📚 **参考来源:**\n"
            for i, src in enumerate(sources[:3], 1):
                score = src['score']
                instruction = src['instruction'][:60]
                answer += f"\n{i}. ({score:.1f}分) {instruction}..."

        # 添加响应时间
        answer += f"\n\n⏱️ 响应时间: {response_time:.2f}秒"

        return answer

    except Exception as e:
        return f"❌ 错误: {str(e)}"

def analyze_code(code, language):
    """代码安全分析"""
    try:
        prompt = f"""请分析以下{language}代码中的安全漏洞：

```{language}
{code}
```

请指出：
1. 存在的安全漏洞
2. 漏洞风险等级
3. 修复建议"""

        result = rag.query(prompt)
        return result['answer']

    except Exception as e:
        return f"❌ 分析错误: {str(e)}"

def get_threat_info(keyword):
    """获取威胁情报"""
    try:
        prompt = f"请介绍 {keyword} 漏洞的详细信息，包括：危害、影响范围、利用方式、防御方法"
        result = rag.query(prompt)
        return result['answer']

    except Exception as e:
        return f"❌ 查询错误: {str(e)}"

# 创建 Gradio 界面
with gr.Blocks(
    title="SecGPT-Lite 网络安全 AI 助手",
    theme=gr.themes.Soft(),
    css="""
    .container { max-width: 900px; margin: auto; }
    .header { text-align: center; margin-bottom: 2em; }
    .footer { text-align: center; margin-top: 2em; color: #666; }
    """
) as demo:

    # 标题
    gr.Markdown("""
    # 🛡️ SecGPT-Lite 网络安全 AI 助手

    **基于 Qwen2.5-3B + QLoRA 微调 + RAG 知识库**

    专注于网络安全领域的智能问答系统
    """)

    # 主选项卡
    with gr.Tabs():

        # Tab 1: 智能问答
        with gr.Tab("💬 智能问答"):
            gr.Markdown("### 网络安全问题咨询")
            gr.ChatInterface(
                fn=chat,
                examples=[
                    "什么是SQL注入攻击？如何防御？",
                    "Redis未授权访问漏洞如何利用？",
                    "Nmap扫描工具有哪些主要功能？",
                    "如何配置iptables防火墙？",
                    "XSS跨站脚本攻击的原理是什么？",
                ],
                cache_examples=False,
            )

        # Tab 2: 代码分析
        with gr.Tab("🔍 代码分析"):
            gr.Markdown("### 代码安全漏洞分析")
            gr.Markdown("粘贴代码，AI 将自动分析潜在的安全漏洞")

            with gr.Row():
                with gr.Column():
                    code_input = gr.Code(
                        label="代码",
                        language="python",
                        lines=15,
                        placeholder="粘贴你的代码..."
                    )
                    lang_input = gr.Dropdown(
                        choices=["Python", "JavaScript", "PHP", "Java", "C/C++", "SQL", "Shell"],
                        value="Python",
                        label="编程语言"
                    )
                    analyze_btn = gr.Button("🔍 分析漏洞", variant="primary")

                with gr.Column():
                    code_output = gr.Markdown(label="分析结果")

            analyze_btn.click(
                fn=analyze_code,
                inputs=[code_input, lang_input],
                outputs=code_output
            )

            # 示例代码
            gr.Examples(
                examples=[
                    ['''# SQL 注入示例
def get_user(username):
    query = f"SELECT * FROM users WHERE name = '{username}'"
    cursor.execute(query)
    return cursor.fetchone()''', "Python"],
                    ['''// XSS 示例
app.get('/search', (req, res) => {
    const query = req.query.q;
    res.send(`<h1>搜索结果: ${query}</h1>`);
});''', "JavaScript"],
                ],
                inputs=[code_input, lang_input],
            )

        # Tab 3: 威胁情报
        with gr.Tab("📊 威胁情报"):
            gr.Markdown("### 安全威胁信息查询")

            with gr.Row():
                with gr.Column():
                    keyword_input = gr.Textbox(
                        label="关键词",
                        placeholder="输入漏洞名称、CVE编号或攻击类型...",
                        lines=1
                    )
                    search_btn = gr.Button("🔍 查询", variant="primary")

                with gr.Column():
                    threat_output = gr.Markdown(label="威胁信息")

            search_btn.click(
                fn=get_threat_info,
                inputs=keyword_input,
                outputs=threat_output
            )

            # 快捷查询
            gr.Examples(
                examples=[
                    "Log4j 漏洞",
                    "永恒之蓝 (EternalBlue)",
                    "Struts2 远程代码执行",
                    "Redis 未授权访问",
                    "Heartbleed 心脏出血",
                ],
                inputs=keyword_input,
            )

        # Tab 4: 关于
        with gr.Tab("ℹ️ 关于"):
            gr.Markdown("""
            ## 🛡️ SecGPT-Lite

            ### 项目简介
            SecGPT-Lite 是一个专注于网络安全领域的轻量级 AI 模型解决方案。

            ### 技术架构
            - **基础模型**: Qwen2.5-3B-Instruct
            - **微调方法**: QLoRA (4-bit 量化)
            - **知识库**: 63,520 条网络安全知识
            - **检索方式**: BM25 关键词检索
            - **运行时**: Ollama / Transformers

            ### 主要功能
            1. 💬 智能问答 - 回答网络安全相关问题
            2. 🔍 代码分析 - 分析代码中的安全漏洞
            3. 📊 威胁情报 - 查询安全威胁信息

            ### 开发者
            - 作者: 应昊泽
            - 学校: 福建农林大学 网络工程专业

            ### GitHub
            [SecGPT-Lite](https://github.com/kyzzniko-lang/Secgpt-lite)
            """)

    # 页脚
    gr.Markdown("""
    ---
    <center>
    <small>
    SecGPT-Lite v2.0 | 基于 Qwen2.5-3B + QLoRA + RAG |
    <a href="https://github.com/kyzzniko-lang/Secgpt-lite">GitHub</a>
    </small>
    </center>
    """)

# 启动
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,  # 不使用 Gradio 共享链接
        show_error=True,
    )
