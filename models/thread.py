from pydantic import BaseModel, Field
from pydantic_ai import ModelMessage


class Thread(BaseModel):
    thread_id: str = Field(..., description="thread_id of a conversation")
    user_id: str | None = Field(description="user_id of a conversation", default="90df2a5c-9158-459b-93a8-60ef0ddcaeca")
    thread_messages: list[ModelMessage]