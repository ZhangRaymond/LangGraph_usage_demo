from __future__ import annotations
import sys
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


def _colorize(text: str, ansi_code: str) -> str:
    if not sys.stdout.isatty():
        return text
    return f"\033[{ansi_code}m{text}\033[0m"


if __package__ in (None, ""):
    from pathlib import Path

    # 这个分支用于“把 main.py 当脚本直接运行”：
    # python3 src/langgraph_ark_demo/main.py
    #
    # 由于脚本运行时 __package__ 为空，无法使用相对导入（from .graph import ...），
    # 所以我们把 src/ 加入 sys.path，让绝对导入 langgraph_ark_demo.* 生效。
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from langgraph_ark_demo.graph import build_graph
else:
    # 这个分支用于“以模块方式运行”：
    # PYTHONPATH=src python3 -m langgraph_ark_demo.main
    from .graph import build_graph


def print_message(m) -> str:
    """
    把最后一条消息格式化打印，方便观察。
    分为以下几种类型的消息：
        SystemMessage：系统消息，通常用于设置 LLM 的行为指令，前置已invoke过。
        HumanMessage：用户输入的消息
        ToolMessage：工具调用返回结果的消息
        AIMessage：LLM 回复的消息

    """

    # print(f'[当前消息] {type(m).__name__} = \n{m}')
    
    # HumanMessage：用户输入的消息
    if isinstance(m, HumanMessage):
        print("(HumanMessage) [Prompt] ",_colorize(f"{m.content}", "33"))
        return
    
    # ToolMessage：工具调用返回结果的消息
    if isinstance(m, ToolMessage):
        print("(ToolMessage) Tool Return:")
        print(_colorize(str(m.content), "32"))
        return 
    
    # AIMessage：LLM 回复的消息
    if isinstance(m, AIMessage):
        print("(AIMessage) [LLM]")
        print(_colorize(m.content.strip(), "36"))  # LLM 回复
        if m.tool_calls:
            for tool_call in m.tool_calls:
                tool_name = tool_call["name"]
                args = tool_call["args"]
                print("tool_call = ", _colorize(f"{tool_name}({args})", "35"))
        print("usage_metadata = ", _colorize(f"{m.usage_metadata}", "90"))
        return
    
    # 如果是其他消息类型，直接打印内容
    if not any(isinstance(m, t) for t in (AIMessage, HumanMessage, ToolMessage)):
        print(f"(Message) [消息类型 {type(m).__name__}] {getattr(m, 'content', str(m))}")
        return


def main() -> None:

    thread_id = "demo-thread"  # 固定 thread_id，方便你在多次运行时观察 checkpoint 行为
    # thread_id:LangGraph 的“会话隔离/记忆”通过 thread_id 实现，可以理解为session_id
    #             同一thread_id下的会话，会共享同一份checkpoint（即之前保存的 State），即为同一个session
    #             不同thread_id下的会话，互不干扰，相当于开启了多段独立的对话线程

    graph = build_graph()  # 定义 LangGraph 图

    # 测试用例
    prompts = [
        "介绍一下腾讯",  # 第一问。用于演示 LLM 调用 公司介绍 工具
        "计算 (23 + 17) * 4",  # 第二问。用于演示 LLM 调用 计算器 工具
        "北京和上海现在天气怎么样？",  # 第三问。用于演示 LLM 调用 天气查询 的工具
        "介绍一下 Google、字节、阿里、Apple这几家公司",  # 第四问。用于演示LLM同时并行调用多个工具（公司介绍）
        "我前面问了哪几个问题？",  # 第五问。用于演示 LLM 调用 记忆 工具，即根据之前的会话状态，回答用户的问题
    ]

    num_read = 0  # 已读取消息数
    config = {"configurable": {"thread_id": thread_id}}  # 配置 thread_id
    for prompt in prompts:
        input = {"messages": [HumanMessage(content=prompt)]}
        # 调用 graph.stream(...) 开始一次“会话”，并把结果流式产出。generator。
        events = graph.stream(
            input,
            config=config,
            stream_mode="values",
        )

        for event in events:
            num_cur_messages = len(event["messages"])
            print(f'\n[当前消息数] {num_cur_messages}')

            # 遍历读取新增消息：AIMessage和HumanMessage通常新增一条, ToolMessage可能新增多条（如并行调用多个工具）
            for i in range(num_read, num_cur_messages):
                message = event["messages"][i]
                print_message(message)  # 打印里面内容，观察内部行为
            num_read = num_cur_messages  # 更新已读取消息数

        print("-" * 40)

if __name__ == "__main__":
    main()
