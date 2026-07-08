# from pydantic_ai import Agent

# from agents.utils import get_model
# from models.todo import Todo

# SYSTEM_PROMPT = """
# You are a helpful agent whose task it to retrieve an enduser todo.

# LIST OF TOOLS
# 1. get_todos_async - returns a list of todos for a given user

# IMPORTANT RULE
# 1. Always use the set of tool provided to give answer
# 2. Never hallucinate answers, if you dont know something say you dont know.
# """


# def get_todo_agent():
#     agent = Agent(
#         model=get_model(),
#         system_prompt=SYSTEM_PROMPT
#         output_type=Todo
#     )