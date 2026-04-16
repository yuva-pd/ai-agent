from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# 🏠 UI
@app.route("/")
def home():
    return """
    <html>
    <head>
        <title>Madhapur AI</title>
        <style>
            body {
                font-family: Arial;
                background: #f5f5f5;
                display: flex;
                justify-content: center;
            }
            #chat {
                width: 400px;
                height: 500px;
                background: white;
                border-radius: 10px;
                padding: 10px;
                overflow-y: auto;
                box-shadow: 0 0 10px rgba(0,0,0,0.1);
            }
            .msg {
                margin: 10px;
                padding: 10px;
                border-radius: 10px;
                max-width: 70%;
            }
            .user {
                background: #007bff;
                color: white;
                margin-left: auto;
            }
            .ai {
                background: #eaeaea;
                margin-right: auto;
            }
            .loader {
                background: #eaeaea;
                margin-right: auto;
                font-style: italic;
                opacity: 0.8;
            }
            #inputBox {
                display: flex;
                margin-top: 10px;
            }
            input {
                flex: 1;
                padding: 10px;
            }
            button {
                padding: 10px;
                margin-left: 5px;
                background: #007bff;
                color: white;
                border: none;
                cursor: pointer;
            }
            button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
            }
        </style>
    </head>

    <body>
        <div>
            <h2>Madhapur AI Agent 🤖</h2>

            <div id="chat"></div>

            <div id="inputBox">
                <input id="msg" placeholder="Type a message..." />
                <button onclick="send()">Send</button>
            </div>
        </div>

        <script>
            let conversationHistory = [];

            async function send() {
                let input = document.getElementById("msg");
                let chat = document.getElementById("chat");
                let button = document.querySelector("#inputBox button");

                let userMsg = input.value;
                if (!userMsg) return;

                chat.innerHTML += `<div class='msg user'>${userMsg}</div>`;
                input.value = "";
                input.disabled = true;
                button.disabled = true;

                const loaderId = "loader-" + Date.now();
                chat.innerHTML += `<div id='${loaderId}' class='msg loader'>Madhapur AI is typing...</div>`;
                chat.scrollTop = chat.scrollHeight;

                try {
                    conversationHistory.push({ role: "user", content: userMsg });

                    let res = await fetch('/chat', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({ history: conversationHistory })
                    });

                    let data = await res.json();

                    const loader = document.getElementById(loaderId);
                    if (loader) {
                        loader.remove();
                    }

                    conversationHistory.push({ role: "assistant", content: data.reply });
                    chat.innerHTML += `<div class='msg ai'>${data.reply}</div>`;
                } catch (error) {
                    const loader = document.getElementById(loaderId);
                    if (loader) {
                        loader.remove();
                    }
                    chat.innerHTML += `<div class='msg ai'>Request failed. Please try again.</div>`;
                } finally {
                    input.disabled = false;
                    button.disabled = false;
                    input.focus();
                    chat.scrollTop = chat.scrollHeight;
                }
            }
        </script>
    </body>
    </html>
    """

# 🤖 Chat API
@app.route("/chat", methods=["POST"])
def chat():
    history = request.json.get("history", [])
    if not history:
        return jsonify({"reply": "No message provided."}), 400

    # Build context from conversation history
    context_lines = []
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "user":
            context_lines.append(f"User: {content}")
        else:
            context_lines.append(f"Assistant: {content}")

    conversation_context = "\n".join(context_lines)

    prompt = f"""You are Madhapur AI, a helpful assistant.

IMPORTANT: Understand context and relate user messages to their previous requests.
- If they mention a pincode after asking about restaurants, it's their location
- Connect dots between messages and understand implicit meaning
- Remember what the user asked for and apply new information to that context

Conversation history:
{conversation_context}

Now respond to the user's latest message. Understand the context and relate it to what they previously asked for."""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )
        response.raise_for_status()
        reply = response.json().get("response", "").strip()
        return jsonify({"reply": reply})
    except requests.RequestException:
        return jsonify({"reply": "Ollama is not reachable. Please run: ollama run llama3"}), 500

# 🚀 Start server
app.run(host="0.0.0.0", port=5000)