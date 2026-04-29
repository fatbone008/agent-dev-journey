from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("MOONSHOT_API_KEY") or os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("请在 .env 中设置 MOONSHOT_API_KEY（或 OPENAI_API_KEY）")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.moonshot.ai/v1"
)

response = client.chat.completions.create(
    model="moonshot-v1-8k",
    messages=[
        {"role": "system", "content": "你是一个Python变成助手，请回答简洁专业。"},
        {"role": "user", "content": "用一句话解释什么是AI AGENT"}
    ],
    max_tokens=200
)

print(response.choices[0].message.content)
print(f"\n------- token 使用 ------")
print(f"输入：{response.usage.prompt_tokens} tokens")
print(f"输出：{response.usage.completion_tokens} tokens")
print(f"总计：{response.usage.total_tokens} tokens")


# let's reuse the Conversation class implemented on last exercise.
from pydantic import Field, BaseModel, field_validator
from typing import Optional, List, Any
from datetime import datetime


class Message(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)

    @field_validator('role')
    @classmethod
    def role_must_be_valid(cls, v: str) -> str:
        if v not in ['user', 'assistant', 'system']:
            raise ValueError(f"role must be one of 'user', 'assistant', 'system', you got {v}")
        return v


class Conversation(BaseModel):
    id: str
    messages: List[Message] = []
    model: str = "moonshot-v1-8k"
    max_tokens: int = Field(default=1000, ge=1, le=8096)

    def add_message(self, role: str, content: str) -> None:
        self.messages.append(Message(role=role, content=content))
    
    def last_message(self) -> Message:
        return self.messages[-1] if self.messages else None

    def to_api_format(self) -> list[dict]:
        # EXACTLY SEND TO AI MESSAGE FORMAT
        return [{'role': i.role, 'content': i.content} for i in self.messages]

    def chat(self, userInput: str) -> str:
        self.add_message('user', userInput)

        response = client.chat.completions.create(
            model=self.model,
            messages=self.to_api_format(),
            max_tokens=500
        )

        reply = response.choices[0].message.content
        self.add_message('assistant', reply)
        return reply

conv = Conversation(id="test_001")
conv.add_message("system", "你是一个 Python 编程老师，用简洁的中文回答。")

print('=== 多轮对话测试 ===')
print('什么是列表推导式？')
repey1 = conv.chat('什么是列表推导式？')
print(f"Assistant： {repey1}\n")

print('给我一个例子：')
reply2 = conv.chat('给我一个例子，计算前10个整数的平方')
print(f"Assistant： {reply2}\n")

print(f'总共{len(conv.messages)}条消息在对话中。')

# 流式输出
import sys

def stream_chat(prompt: str) -> str:
    print(f"Assistant： ", end="", flush=True)

    stream = client.chat.completions.create(
        model="moonshot-v1-8k",
        messages=[
            {"role": 'system', "content": "你是一个python编程小助手"},
            {"role": 'user', "content": prompt}
        ],
        max_tokens=500,
        stream=True
    )

    full_content = ""
    for chunk in stream:
        if chunk.choices[0].delta.content:
            text = chunk.choices[0].delta.content
            print(text, end="", flush=True)
            full_content += text
    print()
    return full_content

print("流式输出测试：")
stream_chat("用3步解释RAG是什么。")

