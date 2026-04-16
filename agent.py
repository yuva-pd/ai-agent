# import requests
# import json
# from datetime import datetime

# # 🛠️ Tools
# def get_time():
#     return datetime.now().strftime("%H:%M:%S")

# def add_numbers(a, b):
#     return a + b


# # 🤖 Agent Loop
# def run_agent(user_input):

#     messages = [
#         {"role": "system", "content": """
# You are Nova, an AI agent.

# You can use tools:
# 1. get_time()
# 2. add_numbers(a, b)

# When needed, respond ONLY in JSON like:
# {
#   "action": "tool_name",
#   "args": { ... }
# }

# If no tool needed:
# {
#   "action": "final",
#   "answer": "your answer"
# }
# """},
#         {"role": "user", "content": user_input}
#     ]

#     while True:

#         prompt = "\n".join([m["content"] for m in messages])

#         response = requests.post(
#             "http://localhost:11434/api/generate",
#             json={
#                 "model": "llama3",
#                 "prompt": prompt,
#                 "stream": False
#             }
#         )

#         reply = response.json()["response"]

#         try:
#             data = json.loads(reply)
#         except:
#             return reply  # fallback if not JSON

#         # ✅ Final Answer
#         if data["action"] == "final":
#             return data["answer"]

#         # 🛠️ Tool Execution
#         elif data["action"] == "get_time":
#             result = get_time()

#         elif data["action"] == "add_numbers":
#             result = add_numbers(**data["args"])

#         else:
#             return "Unknown action"

#         # 🔁 Add result back to conversation
#         messages.append({
#             "role": "assistant",
#             "content": reply
#         })

#         messages.append({
#             "role": "system",
#             "content": f"Tool result: {result}"
#         })


# # ▶️ Run
# while True:
#     user = input("You: ")
#     if user.lower() == "exit":
#         break

#     print("AI:", run_agent(user))
import requests


def run_agent(user_input):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": user_input,
            "stream": False
        },
        timeout=60
    )
    response.raise_for_status()

    return response.json().get("response", "").strip()


while True:
    user = input("You: ")
    if user == "exit":
        break

    print("AI:", run_agent(user))