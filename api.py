import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from agent.graph import app as agent_app
from agent.formatter import format_tool_response

# Инициализация FastAPI
app = FastAPI(title="Sklad-agent API")

# Настройка CORS (чтобы React с другого порта мог делать запросы)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Для разработки разрешаем всё
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

@app.post("/api/chat")
async def chat(request: ChatRequest):
    # Отправляем запрос в LangGraph
    result = agent_app.invoke({"messages": [HumanMessage(content=request.message)]})
    
    final_response = {
        "type": "markdown",
        "content": "Не удалось сформировать ответ."
    }
    
    # Проходимся по истории сообщений
    for message in result["messages"]:
        if message.type == "tool":
            try:
                tool_data = json.loads(message.content)
            except:
                tool_data = message.content
                
            formatted = format_tool_response(message.name, tool_data)
            
            # Если формат A2UI, возвращаем данные для графика/карточки
            if formatted["response_type"] == "a2ui":
                final_response = {
                    "type": "a2ui",
                    "tool_name": message.name,
                    "data": formatted["data"]
                }
                
        elif message.type == "ai" and message.content and not message.tool_calls:
            # Если это финальный текстовый ответ от LLM (Markdown)
            if final_response["type"] != "a2ui":
                final_response = {
                    "type": "markdown",
                    "content": message.content
                }
                
    return final_response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)