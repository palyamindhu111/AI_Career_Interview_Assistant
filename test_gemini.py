
from backend.chatbot import get_ai_response

question = "What is Python? Explain in simple English."

answer = get_ai_response(question)

print("AI Response:")
print(answer)
