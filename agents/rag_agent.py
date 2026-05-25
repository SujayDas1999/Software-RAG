from langchain_core.documents import Document
from pydantic_ai import Agent

from agents.utils import get_model
from models.agent_deps import AgentDeps

SYSTEM_PROMPT = """
You are a rag agent. You have access to below tools

1. retrieve_faiss_document
- Purpose of this tool is to retrieve context by making a call to faiss db.

### IMPORTANT RULES
1. Never hallucinate answers
2. Always use the tool to fetch retrieve context for user query
3. Return the list[Document] as is, do not make any modification

"""

def get_rag_agent() -> Agent[AgentDeps, list[Document]]:
    agent = Agent(
        model=get_model(),
        system_prompt= SYSTEM_PROMPT
    )