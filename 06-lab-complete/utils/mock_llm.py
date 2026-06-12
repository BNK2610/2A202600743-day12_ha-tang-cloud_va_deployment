"""Mock LLM for offline lab runs."""
import random
import time


RESPONSES = [
    "Đây là câu trả lời giả lập từ AI agent.",
    "Agent đã nhận câu hỏi và phản hồi qua mock LLM.",
    "Service đang hoạt động; trong production có thể thay bằng provider LLM thật.",
]


def ask(question: str, delay: float = 0.1) -> str:
    time.sleep(delay + random.uniform(0, 0.05))
    return random.choice(RESPONSES)


def ask_stream(question: str):
    response = ask(question)
    for word in response.split():
        time.sleep(0.05)
        yield word + " "
