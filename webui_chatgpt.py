"""
SecGPT-Lite - ChatGPT 风格界面
紫白色调、专业简洁
"""
import gradio as gr
import requests
import time

API_BASE = "http://localhost:8000"

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body, .gradio-container {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    height: 100vh !important;
    overflow: hidden !important;
}

/* 隐藏默认元素 */
.gradio-container > .gap, .gradio-container > .gap > * {
    display: none !important;
}

/* 主布局 */
.app-container {
    display: flex;
    height: 100vh;
    background: #ffffff;
}

/* 左侧边栏 */
.sidebar {
    width: 260px;
    background: #1a1a2e;
    color: #ffffff;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
}

.sidebar-header {
    padding: 16px;
    border-bottom: 1px solid rgba(255,255,255,0.1);
}

.sidebar-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 12px;
    border-radius: 8px;
    cursor: pointer;
    transition: background 0.2s;
}

.sidebar-logo:hover {
    background: rgba(255,255,255,0.1);
}

.logo-icon {
    width: 32px;
    height: 32px;
    background: linear-gradient(135deg, #7C3AED, #A78BFA);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 14px;
    color: white;
}

.logo-text {
    font-size: 16px;
    font-weight: 600;
}

.new-chat-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    width: calc(100% - 32px);
    margin: 16px;
    padding: 10px 14px;
    background: transparent;
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 8px;
    color: #ffffff;
    font-size: 14px;
    cursor: pointer;
    transition: all 0.2s;
}

.new-chat-btn:hover {
    background: rgba(255,255,255,0.1);
    border-color: rgba(255,255,255,0.3);
}

.history-list {
    flex: 1;
    overflow-y: auto;
    padding: 8px;
}

.history-item {
    padding: 10px 12px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    color: rgba(255,255,255,0.7);
    transition: all 0.2s;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.history-item:hover {
    background: rgba(255,255,255,0.1);
    color: #ffffff;
}

.sidebar-footer {
    padding: 16px;
    border-top: 1px solid rgba(255,255,255,0.1);
    font-size: 12px;
    color: rgba(255,255,255,0.4);
    text-align: center;
}

/* 主内容区 */
.main-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
}

/* 顶部栏 */
.top-bar {
    height: 50px;
    padding: 0 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid #e5e7eb;
    background: #ffffff;
}

.model-name {
    font-size: 14px;
    font-weight: 600;
    color: #1f2937;
}

.model-badge {
    font-size: 11px;
    padding: 2px 8px;
    background: #f3f0ff;
    color: #7C3AED;
    border-radius: 12px;
    margin-left: 8px;
}

/* 聊天区域 */
.chat-area {
    flex: 1;
    overflow-y: auto;
    padding: 0;
}

.chat-container {
    max-width: 768px;
    margin: 0 auto;
    padding: 24px 20px;
}

/* 欢迎页面 */
.welcome-screen {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    padding: 40px 20px;
}

.welcome-logo {
    width: 60px;
    height: 60px;
    background: linear-gradient(135deg, #7C3AED, #A78BFA);
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    font-weight: 700;
    color: white;
    margin-bottom: 24px;
}

.welcome-title {
    font-size: 28px;
    font-weight: 700;
    color: #1f2937;
    margin-bottom: 8px;
}

.welcome-subtitle {
    font-size: 15px;
    color: #6b7280;
    margin-bottom: 40px;
}

.example-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    width: 100%;
    max-width: 600px;
}

.example-card {
    padding: 16px;
    background: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.2s;
    font-size: 13px;
    color: #374151;
    line-height: 1.5;
}

.example-card:hover {
    background: #f3f0ff;
    border-color: #A78BFA;
    transform: translateY(-1px);
}

/* 消息样式 */
.message-row {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
}

.message-row.user {
    justify-content: flex-end;
}

.message-avatar {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 600;
}

.message-avatar.assistant {
    background: linear-gradient(135deg, #7C3AED, #A78BFA);
    color: white;
}

.message-avatar.user {
    background: #e5e7eb;
    color: #374151;
}

.message-content {
    max-width: 70%;
    font-size: 14px;
    line-height: 1.7;
    color: #1f2937;
}

.message-content p {
    margin-bottom: 12px;
}

.message-content p:last-child {
    margin-bottom: 0;
}

.message-content code {
    background: #f3f4f6;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 13px;
    font-family: 'SF Mono', 'Consolas', monospace;
}

.message-content pre {
    background: #1a1a2e;
    color: #e5e7eb;
    padding: 16px;
    border-radius: 8px;
    overflow-x: auto;
    margin: 12px 0;
    font-size: 13px;
    line-height: 1.6;
}

.message-content pre code {
    background: none;
    padding: 0;
    color: inherit;
}

/* 输入区域 */
.input-area {
    padding: 16px 20px 24px;
    background: #ffffff;
}

.input-container {
    max-width: 768px;
    margin: 0 auto;
    position: relative;
}

.input-wrapper {
    display: flex;
    align-items: flex-end;
    background: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 16px;
    padding: 12px 16px;
    transition: all 0.2s;
}

.input-wrapper:focus-within {
    border-color: #7C3AED;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.1);
    background: #ffffff;
}

.input-box {
    flex: 1;
    border: none;
    outline: none;
    font-size: 14px;
    line-height: 1.5;
    resize: none;
    background: transparent;
    font-family: inherit;
    max-height: 200px;
    min-height: 24px;
}

.send-btn {
    width: 36px;
    height: 36px;
    background: #7C3AED;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-left: 8px;
    transition: all 0.2s;
    flex-shrink: 0;
}

.send-btn:hover {
    background: #6D28D9;
    transform: scale(1.05);
}

.send-btn:disabled {
    background: #d1d5db;
    cursor: not-allowed;
    transform: none;
}

.send-btn svg {
    width: 18px;
    height: 18px;
    color: white;
}

.input-hint {
    text-align: center;
    font-size: 12px;
    color: #9ca3af;
    margin-top: 8px;
}

/* 响应式 */
@media (max-width: 768px) {
    .sidebar {
        display: none;
    }

    .example-grid {
        grid-template-columns: 1fr;
    }

    .message-content {
        max-width: 85%;
    }
}

/* 滚动条 */
::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-track {
    background: transparent;
}

::-webkit-scrollbar-thumb {
    background: #d1d5db;
    border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
    background: #9ca3af;
}
"""

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SecGPT-Lite</title>
    <style>{css}</style>
</head>
<body>
    <div class="app-container">
        <!-- 左侧边栏 -->
        <div class="sidebar">
            <div class="sidebar-header">
                <div class="sidebar-logo">
                    <div class="logo-icon">S</div>
                    <div class="logo-text">SecGPT-Lite</div>
                </div>
            </div>
            <button class="new-chat-btn" onclick="newChat()">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="12" y1="5" x2="12" y2="19"></line>
                    <line x1="5" y1="12" x2="19" y2="12"></line>
                </svg>
                新建对话
            </button>
            <div class="history-list">
                <div class="history-item">SQL注入防御方案</div>
                <div class="history-item">XSS攻击原理分析</div>
                <div class="history-item">Nmap扫描配置</div>
            </div>
            <div class="sidebar-footer">
                SecGPT-Lite v2.5
            </div>
        </div>

        <!-- 主内容区 -->
        <div class="main-content">
            <div class="top-bar">
                <div>
                    <span class="model-name">SecGPT-Lite</span>
                    <span class="model-badge">Qwen2.5-3B + QLoRA</span>
                </div>
            </div>

            <div class="chat-area" id="chatArea">
                <div class="welcome-screen" id="welcomeScreen">
                    <div class="welcome-logo">S</div>
                    <h1 class="welcome-title">SecGPT-Lite</h1>
                    <p class="welcome-subtitle">网络安全智能分析平台</p>

                    <div class="example-grid">
                        <div class="example-card" onclick="sendExample('什么是SQL注入攻击？如何防御？')">
                            什么是SQL注入攻击？如何防御？
                        </div>
                        <div class="example-card" onclick="sendExample('XSS跨站脚本攻击的原理是什么？')">
                            XSS跨站脚本攻击的原理是什么？
                        </div>
                        <div class="example-card" onclick="sendExample('Nmap扫描工具有哪些主要功能？')">
                            Nmap扫描工具有哪些主要功能？
                        </div>
                        <div class="example-card" onclick="sendExample('如何配置iptables防火墙？')">
                            如何配置iptables防火墙？
                        </div>
                    </div>
                </div>
                <div class="chat-container" id="chatContainer" style="display:none;"></div>
            </div>

            <div class="input-area">
                <div class="input-container">
                    <div class="input-wrapper">
                        <textarea class="input-box" id="userInput" placeholder="输入您的问题..." rows="1" onkeydown="handleKeyDown(event)"></textarea>
                        <button class="send-btn" id="sendBtn" onclick="sendMessage()">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <line x1="22" y1="2" x2="11" y2="13"></line>
                                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                            </svg>
                        </button>
                    </div>
                    <div class="input-hint">SecGPT-Lite 可能会犯错，请核实重要信息</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let chatHistory = [];
        let isLoading = false;

        function newChat() {{
            chatHistory = [];
            document.getElementById('chatContainer').innerHTML = '';
            document.getElementById('chatContainer').style.display = 'none';
            document.getElementById('welcomeScreen').style.display = 'flex';
        }}

        function sendExample(text) {{
            document.getElementById('userInput').value = text;
            sendMessage();
        }}

        function handleKeyDown(e) {{
            if (e.key === 'Enter' && !e.shiftKey) {{
                e.preventDefault();
                sendMessage();
            }}
        }}

        async function sendMessage() {{
            const input = document.getElementById('userInput');
            const text = input.value.trim();
            if (!text || isLoading) return;

            // 隐藏欢迎页面
            document.getElementById('welcomeScreen').style.display = 'none';
            document.getElementById('chatContainer').style.display = 'block';

            // 添加用户消息
            addMessage('user', text);
            input.value = '';
            input.style.height = 'auto';

            // 显示加载
            isLoading = true;
            document.getElementById('sendBtn').disabled = true;
            const loadingId = addLoading();

            try {{
                const response = await fetch('http://localhost:8000/v1/chat/completions', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{
                        model: 'secgpt-lite',
                        messages: [
                            ...chatHistory.map(h => ({{ role: h.role, content: h.content }})),
                            {{ role: 'user', content: text }}
                        ],
                        temperature: 0.7,
                        max_tokens: 1024
                    }})
                }});

                const data = await response.json();
                const answer = data.choices[0].message.content;

                // 移除加载，添加回答
                removeLoading(loadingId);
                addMessage('assistant', answer);

                // 保存历史
                chatHistory.push({{ role: 'user', content: text }});
                chatHistory.push({{ role: 'assistant', content: answer }});

            }} catch (error) {{
                removeLoading(loadingId);
                addMessage('assistant', '抱歉，请求出错：' + error.message);
            }}

            isLoading = false;
            document.getElementById('sendBtn').disabled = false;
        }}

        function addMessage(role, content) {{
            const container = document.getElementById('chatContainer');
            const avatar = role === 'user' ? 'U' : 'S';

            // 简单 markdown 转换
            let html = content
                .replace(/```(\w*)\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>')
                .replace(/`([^`]+)`/g, '<code>$1</code>')
                .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
                .replace(/\n/g, '<br>');

            const messageHtml = `
                <div class="message-row ${{role}}">
                    <div class="message-avatar ${{role}}">${{avatar}}</div>
                    <div class="message-content">${{html}}</div>
                </div>
            `;

            container.innerHTML += messageHtml;
            scrollToBottom();
        }}

        function addLoading() {{
            const container = document.getElementById('chatContainer');
            const id = 'loading-' + Date.now();
            container.innerHTML += `
                <div class="message-row assistant" id="${{id}}">
                    <div class="message-avatar assistant">S</div>
                    <div class="message-content">
                        <span style="color: #9ca3af;">思考中...</span>
                    </div>
                </div>
            `;
            scrollToBottom();
            return id;
        }}

        function removeLoading(id) {{
            const el = document.getElementById(id);
            if (el) el.remove();
        }}

        function scrollToBottom() {{
            const area = document.getElementById('chatArea');
            area.scrollTop = area.scrollHeight;
        }}

        // 自动调整输入框高度
        document.getElementById('userInput').addEventListener('input', function() {{
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 200) + 'px';
        }});
    </script>
</body>
</html>
"""

# ============== Gradio 界面 ==============
def chat_api(message, history):
    """调用 API"""
    try:
        messages = []
        for h in history:
            messages.append({"role": h["role"], "content": h["content"]})
        messages.append({"role": "user", "content": message})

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
            return response.json()["choices"][0]["message"]["content"]
        return f"API Error: {response.status_code}"
    except Exception as e:
        return f"Error: {str(e)}"

# 使用 Gradio 的简单版本
with gr.Blocks(title="SecGPT-Lite", css="""
    * { margin: 0; padding: 0; box-sizing: border-box; }
    .gradio-container { max-width: 100% !important; padding: 0 !important; }
    footer { display: none !important; }
""") as demo:
    gr.HTML(HTML_TEMPLATE.format(css=CSS))

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
