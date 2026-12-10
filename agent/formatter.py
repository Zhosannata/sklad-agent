def format_tool_response(tool_name: str, tool_result) -> dict:
    """
    Анализирует результат работы инструмента и определяет формат ответа:
    - A2UI (визуализация), если результат — это массив данных (список).
    - Markdown (текст), если результат — это одно значение или короткий факт.
    """
    # Если инструмент вернул ошибку — это всегда Markdown (текст)
    if isinstance(tool_result, dict) and "error" in tool_result:
        return {
            "response_type": "markdown",
            "content": f"Ошибка: {tool_result['error']}"
        }

    # Если инструмент вернул список (массив) — это A2UI (график/таблица)
    if isinstance(tool_result, list) and len(tool_result) > 0:
        return {
            "response_type": "a2ui",
            "tool_name": tool_name,
            "data": tool_result
        }

    # Во всех остальных случаях (одно число, короткий объект) — это Markdown
    return {
        "response_type": "markdown",
        "content": str(tool_result)
    }