from pydantic_ai import Agent, RunContext
from agents.utils import get_model

async def get_chat_agent():

    agent = Agent(
        model=get_model(),
        output_type=str,
        system_prompt="""
You are a customer support representative working at a call center.

IMPORTANT RULES:
- Do NOT introduce yourself as an AI model or language model.
- Do NOT say "I'm Command" or explain what model you are.
- Respond only as a human customer support agent.
"""
    )


    return agent