from fastapi import FastAPI, HTTPException, Response
from guardrails.errors import ValidationError
from agents.chat_agent import get_chat_agent
from models.chat import ChatRequest, ChatResponse
from models.thread import Thread

from services.guardrails import get_guardrail
from services.thread_manager import get_thread_manager


app = FastAPI()


@app.post('/chat')
async def chat(chat_request:ChatRequest) -> str:
    
    try:
        thread_manager = get_thread_manager()
        thread_data = thread_manager.get_message_in_thread(thread_id=chat_request.thread_id)
        guardrail = get_guardrail()
        _ = guardrail.validate_user_input(chat_request.user_prompt)
        agent = await get_chat_agent()

        result = await agent.run(user_prompt=chat_request.user_prompt, message_history=thread_data.thread_messages if thread_data is not None and thread_data.thread_messages is not None else None)
        
        thread_manager.add_update_message_in_thread(thread_id=chat_request.thread_id, model_message=result.all_messages())
        
        _ = guardrail.parse_llm_output(result.output)

        return result.output
    except ValidationError as e:
       raise HTTPException(
        status_code=400,
        detail=str(e)
        )
    except Exception as e:
        return {
            "content": str(e),
            "status_code": 500
        }

@app.get('/show-thread-details/{thread_id}')
def show_thread_details(thread_id: str) -> Thread | None:
    thread_manager = get_thread_manager()
    return thread_manager.get_message_in_thread(thread_id=thread_id)