from typing import Any

from pydantic import BaseModel, Field

from models.evaluation_result import EvaluationResult

class ChatRequest(BaseModel):
    thread_id: str = Field(..., description="thread_id of a user conversation")
    user_prompt: str = Field(..., description="user prompt for the agent to answer")

class ChatResponse(BaseModel):
    thread_id: str = Field(..., description="thread_id of a user conversation")
    output: str = Field(..., description="agent response output")
    suggest_prompt: list[str] | None = Field(
    default=None,
    description="suggested prompt for an agent output"
)
    retrieve_context: Any | None = Field(
        default=None,
        description="context retrieved from faiss database"
    )


class FinalChatResponse(ChatResponse):
    evaluation_result: EvaluationResult