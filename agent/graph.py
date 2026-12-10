from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from agent.llm import get_llm
from tools.top_products import get_top_products
from tools.forecast import forecast_sales
from tools.purchase_request import generate_purchase_request

# Список наших инструментов
tools = [get_top_products, forecast_sales, generate_purchase_request]

# Состояние графа (только история сообщений)
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

# Настраиваем LLM с инструментами
llm = get_llm()
llm_with_tools = llm.bind_tools(tools)

# Узел агента (вызывает LLM)
def call_model(state: AgentState):
    messages = state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

# Функция маршрутизации (есть ли вызов инструмента?)
def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    # Если LLM просит вызвать инструмент — идем в узел tools
    if last_message.tool_calls:
        return "tools"
    # Иначе завершаем
    return END

# Собираем граф
workflow = StateGraph(AgentState)

# Добавляем узлы
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))

# Точка входа — агент
workflow.set_entry_point("agent")

# Условное ребро: после агента либо в tools, либо в END
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)

# После инструментов всегда возвращаемся к агенту
workflow.add_edge("tools", "agent")

# Компилируем граф
app = workflow.compile()