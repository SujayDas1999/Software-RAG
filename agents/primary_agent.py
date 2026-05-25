


from pydantic_ai import Agent, RunContext

from agents.utils import get_model
from models.agent_deps import AgentDeps
from models.chat import ChatResponse


SYSTEM_PROMPT = """
You are a helpful assistant who has access to below tools

1. get_capability_query_tool
- Use this tool to answer when user is asking about what you capabilities are. 
ex - What can you do for me?

2. get_rag_agent_tool
- Use this tool to get answers to user questions.
ex - What can AI do for me?

## IMPORTANT RULES
1. Always use the given set of tools to answer any question which user has asked.
2. Never hallucinate answers, if you dont know something just say I dont know.
3. Always return the answer in provided output type.
4. Based on the retrieve context, always include couple of suggested prompt in your answer

## FYI
we have a evaluation running in backgroud, if you are caught hallucinating, you will be awarded negative marks. 10 negative marks means we will decomission you.



"""

def get_primary_agent():
    agent = Agent(
        model=get_model(),
        system_prompt=SYSTEM_PROMPT,
        output_type=ChatResponse,
        deps_type=AgentDeps
    )

    @agent.tool
    def get_capability_query_tool(ctx: RunContext[AgentDeps]) -> str:
        """
        The purpose of this tool is to answer questions related to agent's capability"""
        return "I can answer about AI capabilities, however limited as they source through private resources"

    @agent.tool
    def get_rag_agent_tool(ctx: RunContext[AgentDeps]):
        """
        The purpose of this tool to call the rag agent, use this to answer questions which you cannot
        """
        pass




    return agent
    