import asyncio

from fastapi import FastAPI, HTTPException, Response
from langchain_community.vectorstores import FAISS
from agents import text_to_sql_agent
from agents.chat_agent import get_chat_agent
from agents.embedding.embedding import get_embedding_model
from agents.primary_agent import get_primary_agent
from models.agent_deps import AgentDeps, TextToSqlAgentDeps
from models.chat import ChatRequest, ChatResponse, FinalChatResponse
from models.faiss_search import FaissSearchRequest
from models.thread import Thread
from services.guardrails import get_guardrail
from services.groundedness_guardrail import get_groundedness_guardrail
from services.ragas_evaluation import evaluate_ragas_metrics
from services.thread_manager import get_thread_manager
from agents.text_to_sql_agent import get_text_to_sql_agent


app = FastAPI()


@app.post('/chat')
async def chat(chat_request:ChatRequest):
    
    try:
        guardrail = get_guardrail()
        guardrail_result = await guardrail.evaluate(chat_request.user_prompt)

        if guardrail_result.is_harmful:
            return FinalChatResponse(
                thread_id=chat_request.thread_id,
                output=guardrail_result.blocked_message,
                suggest_prompt=None,
                retrieve_context=None,
                evaluation_result=None,
                guardrail_result=guardrail_result,
            )

        thread_manager = get_thread_manager()
        thread_data = thread_manager.get_message_in_thread(thread_id=chat_request.thread_id)
        agent = await get_primary_agent()
        deps = AgentDeps(
            prompt=chat_request.user_prompt,
            message_history=thread_data.thread_messages if thread_data is not None and thread_data.thread_messages is not None else [],
        )

        result = await agent.run(
            user_prompt=chat_request.user_prompt,
            deps=deps,
            message_history=deps.message_history,
        )

        thread_manager.add_update_message_in_thread(thread_id=chat_request.thread_id, model_message=result.all_messages())

        # _ = guardrail.parse_llm_output(result.output)

        retrieved_context = deps.retrieved_context or getattr(result.output, "retrieve_context", None)

        groundedness_guardrail = get_groundedness_guardrail()
        groundedness_result = await groundedness_guardrail.evaluate(
            user_prompt=chat_request.user_prompt,
            response_text=result.output.output,
            retrieved_context=retrieved_context,
        )

        evaluation_result = await evaluate_ragas_metrics(
            user_prompt=chat_request.user_prompt,
            agent_response=result.output.output,
            retrieve_context=retrieved_context,
        )

        output_text = result.output.output
        if groundedness_result.is_harmful:
            output_text = groundedness_result.blocked_message

        return FinalChatResponse(
            thread_id=chat_request.thread_id,
            output=output_text,
            suggest_prompt=result.output.suggest_prompt,
            retrieve_context=retrieved_context,
            evaluation_result=evaluation_result,
            guardrail_result=groundedness_result,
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

@app.post('/faiss-search')
def search_faiss_db(request: FaissSearchRequest):
    embeddings = get_embedding_model()
    db = FAISS.load_local(
        folder_path='faiss',
        embeddings=embeddings,
        allow_dangerous_deserialization=True,
        index_name='knowledge_docs'
    )

    data = db.similarity_search(
        query=request.prompt,
    )

    return data

@app.post('/text-sql')
async def text_to_sql(search: str):
    agent = await get_text_to_sql_agent()
    deps = TextToSqlAgentDeps(
        prompt=search
    )
    response = await agent.run(user_prompt=search, deps=deps)
    result = response.output
    

    return {"result":result}
