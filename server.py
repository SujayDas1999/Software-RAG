from fastapi import FastAPI

from agents.chat_agent import get_chat_agent
from models.chat import ChatRequest, ChatResponse
from models.thread import Thread
from services.thread_manager import get_thread_manager


app = FastAPI()



@app.post('/chat')
async def chat(chat_request:ChatRequest) -> str:
    thread_manager = get_thread_manager()
    thread_data = thread_manager.get_message_in_thread(thread_id=chat_request.thread_id)

    agent = await get_chat_agent()

    result = await agent.run(user_prompt=chat_request.user_prompt, message_history=thread_data.thread_messages if thread_data is not None and thread_data.thread_messages is not None else None)
    
    thread_manager.add_update_message_in_thread(thread_id=chat_request.thread_id, model_message=result.all_messages())

    return result.output

@app.get('/show-thread-details/{thread_id}')
def show_thread_details(thread_id: str) -> Thread | None:
    thread_manager = get_thread_manager()
    return thread_manager.get_message_in_thread(thread_id=thread_id)