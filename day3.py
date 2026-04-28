from pydantic import Field, BaseModel, field_validator
from typing import Optional, List, Any
from datetime import datetime

print('---------------Exercise 1-----------------')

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

# test it 
m = Message(role='user', content='Hello!')
print(m)
print(m.model_dump())
print(m.model_dump_json())

try:
    m = Message(role='invalid', content='what!')
except ValueError as e:
    print(f"Caught error: {e}")

print('---------------Exercise 2-----------------')

class Conversation(BaseModel):
    id: str
    messages: List[Message] = []
    model: str = "claude-sonnet-4-5"
    max_tokens: int = Field(default=1000, ge=1, le=8096)

    def add_message(self, role: str, content: str) -> None:
        self.messages.append(Message(role=role, content=content))
    
    def last_message(self) -> Message:
        return self.messages[-1] if self.messages else None

    def to_api_format(self) -> list[dict]:
        # EXACTLY SEND TO AI MESSAGE FORMAT
        return [{'role': i.role, 'content': i.content} for i in self.messages]

conversation = Conversation(id='No1')
conversation.add_message('user', 'Hello!')
conversation.add_message('assistant', 'Hello! How can I help you today?')
print(conversation.to_api_format())
print(conversation.model_dump_json(indent=2))

print('---------------Exercise 3-----------------')
import json

# Stimulate a json return from model api
raw_json = '''
{
    "id": "conv_002",
    "messages": [
        {"role": "user", "content": "Hello", "timestamp": "2026-04-21T10:00:00"},
        {"role": "assistant", "content": "Hi there!", "timestamp": "2026-04-21T10:00:01"}
    ],
    "model": "claude-sonnet-4-5",
    "max_tokens": 2000
}
'''

# Parse and Validate the raw json, if it's fitted into Conversation model, return the Conversation object
conv = Conversation.model_validate(json.loads(raw_json))
print(conv.id)
print(conv.last_message().content)
print(len(conv.messages), "messages loaded")

print('---------------Exercise 4-----------------')

class ToolParameter(BaseModel):
    type: str
    description: str

class Tool(BaseModel):
    name: str
    description: str
    parameters: dict[str, ToolParameter]

    def to_api_format(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    k: {"type": v.type, "description": v.description} for k, v in self.parameters.items()
                }
            }
        }

# Define a real tool
search_tool = Tool(
    name="web_search",
    description="Search the web for information",
    parameters={
        "query": ToolParameter(type="string", description="The query to search for"),
        "max_results": ToolParameter(type="integer", description="The maximum number of results to return")
    }
)

print(search_tool.to_api_format())


