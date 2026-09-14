from dataclasses import field
from typing import Any

from pydantic import BaseModel, Field
from pydantic_ai import ModelMessage


class AgentDeps(BaseModel):
    prompt: str
    message_history: list[ModelMessage] = Field(default_factory=list)
    retrieved_context: list[Any] = Field(default_factory=list)


class TextToSqlAgentDeps(BaseModel):
    prompt: str
    message_history: list = field(default_factory=list)
    tables: list[str] = field(default_factory=list)
    sample_table_rows: list[dict] = field(default_factory=list)
