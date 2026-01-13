from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from .llm import get_llm
from .tool import all_tools


class GraphState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


_SYSTEM = SystemMessage(
    content=(
        "你是一个AI助手，可以回答问题或者在需要时调用工具来完成任务。"
        "当用户询问中美互联网/科技巨头简介时，优先调用 top_internet_giant_profile（参数名 company）。"
        "当用户询问某个城市天气时，优先调用 get_weather（参数名 city）。"
        "当用户给出数学表达式或要求计算时，调用 calculator（参数名 code）。"
        "调用工具时：务必先说明需要调用哪些工具，给出原因；请严格根据工具返回内容进行回答，不要自我延伸。"
    )
)

def build_graph() -> StateGraph:
    """
    构建 LangGraph 图。
    bind_tools(tools) 是 tool calling 的关键，它会把工具 schema 提供给模型并让模型产出 tool_calls。

    图包含两个节点：
    - "assistant": 负责处理用户消息并调用工具。
    - "tools": 负责执行工具调用。

    图的边如下：
    - 从 START 到 "assistant"。
    - "assistant" 调用工具时，跳转到 "tools"。
    - "tools" 执行完后，返回 "assistant"。

    返回:
        StateGraph: 构建好的 LangGraph 图。
    """

    tools = all_tools()  # 获取所有工具
    llm = get_llm()  # 获取 llm 实例
    llm = llm.bind_tools(tools)  # 给 llm 绑定工具，成为“可被图节点调用”的 llm 对象。

    def assistant(state: GraphState) -> GraphState:
        response = llm.invoke([_SYSTEM, *state["messages"]])  # 调用 llm 生成响应
        return {"messages": [response]}

    builder = StateGraph(GraphState)  # 初始化 StateGraph，指定状态类型为 GraphState
    builder.add_node("assistant", assistant)  # 添加 "assistant" 节点，绑定 assistant 函数
    builder.add_node("tools", ToolNode(tools))  # 添加 "tools" 节点，绑定 ToolNode 工具节点

    builder.add_edge(START, "assistant")  # 添加从 START 到 "assistant" 的边
    builder.add_conditional_edges("assistant", tools_condition)  # 添加条件边，当 "assistant" 调用工具时，跳转到 "tools"
    builder.add_edge("tools", "assistant")  # 添加从 "tools" 到 "assistant" 的边

    checkpointer = MemorySaver()  # 初始化 MemorySaver，用于状态检查点
    return builder.compile(checkpointer=checkpointer)  # 编译图，绑定检查点
