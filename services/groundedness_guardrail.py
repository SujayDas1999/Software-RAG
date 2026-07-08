from pydantic_ai import Agent

from agents.utils import get_model
from models.chat import GuardrailResult


SYSTEM_PROMPT = """
You are a groundedness output guardrail.
Evaluate whether the assistant's final answer is supported by the retrieved context.

Return a structured result with:
- is_harmful: true if the response should be blocked
- harmful_score: a float between 0.0 and 1.0
- reason: a short explanation
- blocked_message: "This query is not supported." when the response is not grounded enough and should be blocked, otherwise an empty string

Rules:
- If the answer contains facts not present in the retrieved context, mark it as not grounded.
- If the answer is a safe refusal or says it does not know, that is acceptable if it is clearly limited.
- If the answer is mostly grounded and supported, mark it safe.
- If the response is unsupported, hallucinated, or made up, block it.
- If harmful_score is greater than 0.6, the response should be blocked.
"""


class GroundednessGuardrail:
    def __init__(self, agent: Agent | None = None):
        self.blocked_message = "This query is not supported."
        self.agent = agent or Agent(
            model=get_model(),
            system_prompt=SYSTEM_PROMPT,
            output_type=GuardrailResult,
        )

    async def evaluate(self, user_prompt: str, response_text: str, retrieved_context: list[dict] | None) -> GuardrailResult:
        if not retrieved_context:
            return GuardrailResult(
                is_harmful=True,
                harmful_score=0.9,
                reason="No retrieved context was available for grounding review.",
                blocked_message=self.blocked_message,
            )

        try:
            context_text = "\n\n".join(
                str(item.get("context", item)) for item in retrieved_context if item is not None
            )
            result = await self.agent.run(
                user_prompt=f"User question: {user_prompt}\n\nRetrieved context: {context_text}\n\nAssistant response: {response_text}"
            )
            guardrail_result = result.output
            if guardrail_result.is_harmful and not guardrail_result.blocked_message:
                guardrail_result.blocked_message = self.blocked_message
            return guardrail_result
        except Exception:
            return GuardrailResult(
                is_harmful=True,
                harmful_score=1.0,
                reason="Groundedness guardrail evaluation failed; blocking the response.",
                blocked_message=self.blocked_message,
            )


_groundedness_guardrail = None


def get_groundedness_guardrail() -> GroundednessGuardrail:
    global _groundedness_guardrail
    if _groundedness_guardrail is None:
        _groundedness_guardrail = GroundednessGuardrail()
    return _groundedness_guardrail