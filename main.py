import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
import json

# Загружаем переменные окружения
load_dotenv()

from agent.graph import app
from agent.formatter import format_tool_response

def main():
    print("=== Агент планирования закупок Sklad-agent ===")
    print("Введите 'выход' или 'exit' для завершения работы.\n")
    
    while True:
        try:
            user_input = input("Вы: ")
            if user_input.lower() in ["выход", "exit", "quit"]:
                break
                
            if not user_input.strip():
                continue

            # Отправляем запрос агенту
            result = app.invoke({"messages": [HumanMessage(content=user_input)]})
            
            print("\n--- Процесс ---")
            for message in result["messages"]:
                if message.type == "human":
                    continue
                elif message.type == "ai":
                    if message.tool_calls:
                        calls = ", ".join(f"{call['name']}({call['args']})" for call in message.tool_calls)
                        print(f"[AI] просит вызвать: {calls}")
                    elif message.content:
                        print(f"[AI] {message.content}")
                elif message.type == "tool":
                    # Вот тут мы применяем нашу логику выбора формата!
                    tool_name = message.name
                    
                    # Пытаемся распарсить JSON из ответа инструмента
                    try:
                        tool_data = json.loads(message.content)
                    except:
                        tool_data = message.content
                        
                    formatted = format_tool_response(tool_name, tool_data)
                    
                    if formatted["response_type"] == "a2ui":
                        print(f"[Tool] (A2UI) Получен массив данных для визуализации ({len(formatted['data'])} элементов)")
                    else:
                        print(f"[Tool] (Markdown) {formatted.get('content', formatted)}")
                        
            print("-" * 15 + "\n")
            
        except KeyboardInterrupt:
            print("\nЗавершение работы...")
            break
        except Exception as e:
            print(f"\nПроизошла ошибка: {e}\n")

if __name__ == "__main__":
    main()