from pydantic import BaseModel
from pydantic_ai import ModelMessage


class AgentDeps(BaseModel):
    prompt: str
    message_history: list[ModelMessage]