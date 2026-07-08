from typing import Any

from pydantic import BaseModel, Field

from models.evaluation_result import EvaluationResult


class GuardrailResult(BaseModel):
    is_harmful: bool = Field(default=False, description="whether the input should be blocked")
    harmful_score: float = Field(default=0.0, description="score indicating risk level")
    reason: str = Field(default="", description="explanation for the guardrail decision")
    blocked_message: str = Field(default="", description="message returned when the request is blocked")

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
    evaluation_result: EvaluationResult | None = Field(default=None, description="evaluation result for the agent response")
    guardrail_result: GuardrailResult | None = Field(default=None, description="guardrail evaluation for the request")