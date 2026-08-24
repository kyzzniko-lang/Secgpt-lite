"""
SecGPT-Lite Web UI - Live 版本
连接真实 API，紫白色调，中英文切换
"""
import gradio as gr
import requests
import json
import time

# API 配置
API_BASE = "http://localhost:8000"

# ============== 国际化 ==============
LANG = {
    "zh": {
        "title": "SecGPT-Lite",
        "subtitle": "网络安全智能分析平台",
        "tabs": ["智能问答", "代码审计", "威胁情报", "关于系统"],
        "qa_title": "安全问题咨询",
        "qa_placeholder": "输入您的网络安全问题...",
        "code_title": "代码安全审计",
        "code_desc": "粘贴代码，系统将自动分析潜在的安全漏洞",
        "code_btn": "开始审计",
        "threat_title": "威胁情报查询",
        "threat_placeholder": "输入漏洞名称、CVE编号或攻击类型...",
        "threat_btn": "查询",
        "about_content": """
### 系统架构

| 组件 | 技术方案 |
|------|----------|
| 基础模型 | Qwen2.5-3B-Instruct |
| 微调方法 | QLoRA (4-bit 量化) |
| 知识库 | 63,520 条网络安全知识 |
| 检索方式 | BM25 关键词检索 |
| API 服务 | OpenAI 兼容接口 |

### 核心能力

- **智能问答** - 基于专业知识库的精准回答
- **代码审计** - 自动识别代码安全漏洞
- **威胁情报** - 实时查询安全威胁信息

### 开发信息

- 作者：应昊泽
- 单位：福建农林大学 网络工程专业
- 版本：v2.5 Professional
        """,
        "switch_lang": "EN",
        "examples": [
            "什么是SQL注入攻击？如何防御？",
            "Nmap扫描工具有哪些主要功能？",
            "XSS跨站脚本攻击的原理是什么？",
            "如何配置iptables防火墙？",
            "Redis未授权访问漏洞如何利用？",
        ],
        "code_examples": [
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
        "threat_examples": ["Log4j 漏洞", "永恒之蓝", "Struts2", "Redis 未授权", "Heartbleed"],
        "analyzing": "正在分析...",
        "response_time": "响应时间",
    },
    "en": {
        "title": "SecGPT-Lite",
        "subtitle": "Cybersecurity Intelligence Platform",
        "tabs": ["Q&A", "Code Audit", "Threat Intel", "About"],
        "qa_title": "Security Consultation",
        "qa_placeholder": "Enter your cybersecurity question...",
        "code_title": "Code Security Audit",
        "code_desc": "Paste code to automatically analyze potential security vulnerabilities",
        "code_btn": "Start Audit",
        "threat_title": "Threat Intelligence",
        "threat_placeholder": "Enter vulnerability name, CVE ID or attack type...",
        "threat_btn": "Search",
        "about_content": """
### Architecture

| Component | Technology |
|-----------|------------|
| Base Model | Qwen2.5-3B-Instruct |
| Fine-tuning | QLoRA (4-bit Quantization) |
| Knowledge Base | 63,520 Cybersecurity Entries |
| Retrieval | BM25 Keyword Search |
| API Service | OpenAI Compatible |

### Core Capabilities

- **Intelligent Q&A** - Precise answers from professional knowledge base
- **Code Audit** - Automatic security vulnerability detection
- **Threat Intelligence** - Real-time threat information query

### Development Info

- Author: Ying Haoze
- Institution: Fujian Agriculture and Forestry University
- Version: v2.5 Professional
        """,
        "switch_lang": "中",
        "examples": [
            "What is SQL injection and how to prevent it?",
            "What are the main features of Nmap?",
            "How does XSS cross-site scripting work?",
            "How to configure iptables firewall?",
            "How to exploit Redis unauthorized access?",
        ],
        "code_examples": [
            ['''# SQL Injection Example
def get_user(username):
    query = f"SELECT * FROM users WHERE name = '{username}'"
    cursor.execute(query)
    return cursor.fetchone()''', "Python"],
            ['''// XSS Example
app.get('/search', (req, res) => {
    const query = req.query.q;
    res.send(`<h1>Search Results: ${query}</h1>`);
});''', "JavaScript"],
        ],
        "threat_examples": ["Log4j", "EternalBlue", "Struts2", "Redis Unauthorized", "Heartbleed"],
        "analyzing": "Analyzing...",
        "response_time": "Response Time",
    }
}

current_lang = "zh"

def t(key):
    return LANG[current_lang].get(key, key)

# ============== API 调用 ==============
def chat_api(message, history):
    """调用 OpenAI API 进行对话"""
    try:
        start_time = time.time()

        # 构建消息
        messages = []
        for h in history:
            messages.append({"role": h["role"], "content": h["content"]})
        messages.append({"role": "user", "content": message})

        # 调用 API
        response = requests.post(
            f"{API_BASE}/v1/chat/completions",
            json={
                "model": "secgpt-lite",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1024
            },
            timeout=120
        )

        if response.status_code == 200:
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            elapsed = time.time() - start_time
            answer += f"\n\n---\n*{t('response_time')}: {elapsed:.2f}s*"
            return answer
        else:
            return f"API 错误: {response.status_code}"

    except requests.exceptions.Timeout:
        return "请求超时，请稍后重试"
    except Exception as e:
        return f"错误: {str(e)}"

def code_audit(code, language):
    """代码审计"""
    try:
        start_time = time.time()

        if current_lang == "zh":
            prompt = f"请分析以下{language}代码中的安全漏洞，列出漏洞类型、风险等级和修复建议：\n\n```{language}\n{code}\n```"
        else:
            prompt = f"Analyze the security vulnerabilities in the following {language} code. List vulnerability type, risk level, and fix recommendations:\n\n```{language}\n{code}\n```"

        response = requests.post(
            f"{API_BASE}/v1/chat/completions",
            json={
                "model": "secgpt-lite",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 1024
            },
            timeout=120
        )

        if response.status_code == 200:
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            elapsed = time.time() - start_time
            answer += f"\n\n---\n*{t('response_time')}: {elapsed:.2f}s*"
            return answer
        else:
            return f"API 错误: {response.status_code}"

    except Exception as e:
        return f"错误: {str(e)}"

def threat_query(keyword):
    """威胁情报查询"""
    try:
        start_time = time.time()

        if current_lang == "zh":
            prompt = f"请详细介绍 {keyword} 漏洞的信息，包括：CVE编号、危害等级、影响范围、漏洞原理、利用方式、防御措施"
        else:
            prompt = f"Provide detailed information about {keyword} vulnerability, including: CVE ID, severity, affected systems, vulnerability principle, exploitation method, and mitigation measures"

        response = requests.post(
            f"{API_BASE}/v1/chat/completions",
            json={
                "model": "secgpt-lite",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 1024
            },
            timeout=120
        )

        if response.status_code == 200:
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            elapsed = time.time() - start_time
            answer += f"\n\n---\n*{t('response_time')}: {elapsed:.2f}s*"
            return answer
        else:
            return f"API 错误: {response.status_code}"

    except Exception as e:
        return f"错误: {str(e)}"

# ============== CSS ==============
CSS = """
:root {
    --primary: #7C3AED;
    --primary-light: #A78BFA;
    --primary-dark: #5B21B6;
    --bg: #FAFAFA;
    --card: #FFFFFF;
    --text: #1F2937;
    --text-secondary: #6B7280;
    --border: #E5E7EB;
}

.gradio-container {
    max-width: 1100px !important;
    margin: 0 auto !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}

.header {
    background: linear-gradient(135deg, #7C3AED 0%, #A78BFA 100%);
    padding: 2.5rem 2rem;
    border-radius: 1rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 10px 30px rgba(124,58,237,0.2);
    position: relative;
}

.header h1 {
    color: white !important;
    font-size: 2.2rem !important;
    font-weight: 700 !important;
    margin: 0 !important;
}

.header p {
    color: rgba(255,255,255,0.9) !important;
    margin: 0.3rem 0 0 0 !important;
}

.lang-switch {
    position: absolute;
    top: 1rem;
    right: 1rem;
    background: rgba(255,255,255,0.2) !important;
    color: white !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    border-radius: 0.5rem !important;
    padding: 0.4rem 0.8rem !important;
    min-width: 40px !important;
}

.lang-switch:hover {
    background: rgba(255,255,255,0.3) !important;
}

.tab-nav button {
    font-weight: 500 !important;
    padding: 0.8rem 1.2rem !important;
}

.tab-nav button.selected {
    color: var(--primary) !important;
    border-bottom-color: var(--primary) !important;
}

.primary-btn {
    background: linear-gradient(135deg, #7C3AED, #A78BFA) !important;
    color: white !important;
    border: none !important;
    border-radius: 0.6rem !important;
    padding: 0.6rem 1.5rem !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 12px rgba(124,58,237,0.3) !important;
}

.primary-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(124,58,237,0.4) !important;
}

footer {
    text-align: center;
    padding: 1rem;
    color: var(--text-secondary);
    font-size: 0.85rem;
}

footer a {
    color: var(--primary);
    text-decoration: none;
}
"""

# ============== 界面 ==============
with gr.Blocks(title="SecGPT-Lite", css=CSS) as demo:

    lang_state = gr.State("zh")

    # 头部
    gr.Markdown(f"""
    <div class="header">
        <h1>SecGPT-Lite</h1>
        <p>{t('subtitle')}</p>
    </div>
    """)

    # 语言切换
    lang_btn = gr.Button(t("switch_lang"), elem_classes=["lang-switch"], size="sm")

    # 标签页
    with gr.Tabs() as tabs:
        # 智能问答
        with gr.Tab(t("tabs")[0]):
            gr.Markdown(f"### {t('qa_title')}")
            gr.ChatInterface(
                fn=chat_api,
                examples=t("examples"),
                cache_examples=False,
            )

        # 代码审计
        with gr.Tab(t("tabs")[1]):
            gr.Markdown(f"### {t('code_title')}")
            gr.Markdown(f"*{t('code_desc')}*")

            with gr.Row():
                with gr.Column():
                    code_input = gr.Code(label="Code", language="python", lines=12)
                    lang_input = gr.Dropdown(
                        choices=["Python", "JavaScript", "PHP", "Java", "C/C++", "SQL", "Shell"],
                        value="Python",
                        label="Language"
                    )
                    audit_btn = gr.Button(t("code_btn"), variant="primary", elem_classes=["primary-btn"])

                with gr.Column():
                    audit_output = gr.Markdown(label="Result")

            audit_btn.click(fn=code_audit, inputs=[code_input, lang_input], outputs=audit_output)

            gr.Examples(examples=t("code_examples"), inputs=[code_input, lang_input])

        # 威胁情报
        with gr.Tab(t("tabs")[2]):
            gr.Markdown(f"### {t('threat_title')}")

            with gr.Row():
                with gr.Column(scale=3):
                    threat_input = gr.Textbox(label="Keyword", placeholder=t("threat_placeholder"))
                with gr.Column(scale=1):
                    threat_btn = gr.Button(t("threat_btn"), variant="primary", elem_classes=["primary-btn"])

            threat_output = gr.Markdown(label="Result")
            threat_btn.click(fn=threat_query, inputs=threat_input, outputs=threat_output)

            gr.Examples(examples=t("threat_examples"), inputs=threat_input)

        # 关于
        with gr.Tab(t("tabs")[3]):
            gr.Markdown(t("about_content"))

    # 语言切换逻辑
    def switch_lang(state):
        global current_lang
        current_lang = "en" if state == "zh" else "zh"
        new_state = current_lang
        return (
            new_state,
            gr.update(label=LANG[current_lang]["tabs"][0]),
            gr.update(label=LANG[current_lang]["tabs"][1]),
            gr.update(label=LANG[current_lang]["tabs"][2]),
            gr.update(label=LANG[current_lang]["tabs"][3]),
            gr.update(value=LANG[current_lang]["switch_lang"]),
        )

    lang_btn.click(
        fn=switch_lang,
        inputs=[lang_state],
        outputs=[lang_state, tabs, tabs, tabs, tabs, lang_btn],
    )

    # 页脚
    gr.Markdown("""
    ---
    <footer>
        SecGPT-Lite v2.5 | Qwen2.5-3B + QLoRA + RAG |
        <a href="https://github.com/kyzzniko-lang/Secgpt-lite">GitHub</a>
    </footer>
    """)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
