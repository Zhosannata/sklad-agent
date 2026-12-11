import json
import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from agent.graph import app as agent_app
from agent.formatter import format_tool_response

app = FastAPI(title="Sklad-agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

# Глобальная переменная для хранения последнего топа (для кнопки "Сформировать заявку")
last_top_products = []

def get_period_picker_a2ui():
    return {
        "type": "a2ui_messages",
        "messages": [
            {
                "version": "v0.9",
                "createSurface": {
                    "surfaceId": "period-picker",
                    "catalogId": "https://a2ui.org/specification/v0_9/catalogs/basic/catalog.json"
                }
            },
            {
                "version": "v0.9",
                "updateComponents": {
                    "surfaceId": "period-picker",
                    "components": [
                        {"id": "root", "component": "Column", "children": ["start-date", "end-date"]},
                        {
                            "id": "start-date",
                            "component": "DateTimeInput",
                            "value": {"path": "/filter/start"},
                            "enableDate": True,
                            "enableTime": False,
                            "label": "Дата начала"
                        },
                        {
                            "id": "end-date",
                            "component": "DateTimeInput",
                            "value": {"path": "/filter/end"},
                            "enableDate": True,
                            "enableTime": False,
                            "label": "Дата конца"
                        }
                    ]
                }
            }
        ]
    }

@app.post("/api/chat")
async def chat(request: ChatRequest):
    global last_top_products
    user_message = request.message
    lower_msg = user_message.lower()

    if "период" in lower_msg and not re.search(r'\d{4}-\d{2}-\d{2}', user_message):
        return get_period_picker_a2ui()

    # Логика для кнопки "Да" (формирование заявки)
    if "сформируй заявку" in lower_msg or "сформировать заявку" in lower_msg:
        if not last_top_products:
            return {"type": "markdown", "content": "Я не знаю, на какие товары создавать заявку. Сначала запросите топ товаров."}
        
        product_names = [item['product'] for item in last_top_products if 'product' in item]
        names_str = ", ".join(product_names)
        user_message = f"Сформируй заявки на закупку (по 100 шт.) для следующих товаров: {names_str}"

    try:
        result = agent_app.invoke({"messages": [HumanMessage(content=user_message)]})
        
        final_response = {
            "type": "markdown",
            "content": "Не удалось сформировать ответ."
        }
        
        for message in result["messages"]:
            if message.type == "tool":
                try:
                    tool_data = json.loads(message.content)
                except:
                    tool_data = message.content
                
                # Запоминаем топ товаров
                if message.name == "get_top_products" and isinstance(tool_data, list):
                    last_top_products = tool_data
                
                # ИСПРАВЛЕНИЕ ДЛЯ ГРАФИКА: Переводим формат прогноза в {date, value}
                if message.name == "forecast_sales" and isinstance(tool_data, list):
                    tool_data = [
                        {"date": item.get("month"), "value": item.get("forecasted_quantity")}
                        for item in tool_data if "month" in item
                    ]
                    
                formatted = format_tool_response(message.name, tool_data)
                
                if formatted["response_type"] == "a2ui":
                    if message.name == "forecast_sales":
                        final_response = {
                            "type": "a2ui_forecast_with_buttons",
                            "data": formatted["data"]
                        }
                    else:
                        final_response = {
                            "type": "a2ui",
                            "tool_name": message.name,
                            "data": formatted["data"]
                        }
                    
            elif message.type == "ai" and message.content and not message.tool_calls:
                if final_response["type"] not in ["a2ui", "a2ui_forecast_with_buttons"]:
                    final_response = {
                        "type": "markdown",
                        "content": message.content
                    }
                    
        return final_response

    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "type": "markdown",
            "content": f"Ошибка на сервере: {str(e)}"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)