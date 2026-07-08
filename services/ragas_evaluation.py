import os
from typing import Any

from dotenv import load_dotenv
from openai import AsyncOpenAI

from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness

from models.evaluation_result import EvaluationResult

load_dotenv()

async def evaluate_ragas_metrics(
    user_prompt: str,
    agent_response: str,
    retrieve_context: Any
):
    if not retrieve_context:
        return EvaluationResult(
            score=0.0,
            reason="No retrieved context was available for evaluation."
        )

    client = AsyncOpenAI(
        api_key=os.environ.get("OPENAI_KEY"),
    )

    llm = llm_factory(
        model="gpt-4.1",
        client=client,
    )

    faithfulness_scorer = Faithfulness(llm=llm)

    trimmed_response = agent_response[:1500]
    trimmed_contexts = []

    for context in retrieve_context[:3]:
        if isinstance(context, dict):
            context_text = context.get("context", str(context))
        else:
            context_text = str(context)
        trimmed_contexts.append(context_text[:1000])

    faithfulness_score = await faithfulness_scorer.ascore(
        user_input=user_prompt,
        response=trimmed_response,
        retrieved_contexts=trimmed_contexts,
    )

    reason_text = getattr(faithfulness_score, "reason", None)
    if reason_text is None:
        reason_text = "No rationale returned by RAGAS."

    return EvaluationResult(
        score=float(faithfulness_score.value),
        reason=str(reason_text)
    )