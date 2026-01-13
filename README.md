# LangGraph 快速上手（学习用 Demo）

这是一个能直接跑起来的 LangGraph 最小示例：用 `StateGraph` 串起一个“会思考 + 会调用工具”的助手节点，再加一个 `ToolNode` 去执行工具，最后用 `MemorySaver` + `thread_id` 做会话记忆。

## 你会学到什么

- 模型怎么产出 `tool_calls`，以及 LangGraph 怎么把它路由到工具节点执行
- 一次对话里并行调用多个工具（例如同时查北京和上海天气）
- 用 `thread_id` 把一段对话“串起来”（最后一问能回顾前面问过的问题）
- 用 `graph.stream(..., stream_mode="values")` 一步步观察 State 怎么变

对应代码：
- 图定义：[graph.py](src/langgraph_ark_demo/graph.py)
- 运行入口（带打印观测）：[main.py](src/langgraph_ark_demo/main.py)
- LLM（OpenAI 兼容接口封装）：[llm.py](src/langgraph_ark_demo/llm.py)
- 工具实现：[`src/langgraph_ark_demo/tool/`](src/langgraph_ark_demo/tool/)

## 目录结构

```text
.
├── .gitignore 
├── pyproject.toml 
├── requirements.txt
├── main_run_output_ansi.log  # 一次真实运行日志（带 ANSI 颜色码，适合本地 less -R）
├── main_run_output.txt       # 同一份日志的纯文本版（GitHub 网页直接可读）
├── main_run_output.svg       # 同一份日志的彩色预览（SVG，GitHub 直接显示）
└── src/
    └── langgraph_ark_demo/
        ├── __init__.py       # 包入口（让 python -m / import 正常工作）
        ├── main.py           # Demo 入口：跑 5 组示例 prompt，并打印每一步 messages 变化
        ├── graph.py          # 图定义：StateGraph + ToolNode + tools_condition + MemorySaver
        ├── llm.py            # LLM 封装：从 LLM_* 环境变量读取 base_url/api_key/model
        ├── tools.py          # 工具集合入口：把各个 tool 组装成列表给 ToolNode/LLM 绑定
        └── tool/             # 具体工具实现目录（每个函数都是一个可被调用的 tool）
            ├── __init__.py   # 导出工具并提供 all_tools()
            ├── weather.py    # get_weather：调用 open-meteo 查询天气
            ├── calculator.py # calculator：执行安全的表达式计算示例
            └── company_profile.py # top_internet_giant_profile：公司简介查询示例
```

## 环境要求

- Python >= 3.10

## 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

也可以用 `pyproject.toml` 走可执行脚本（推荐）：

```bash
pip install -e .
```

## 模型配置（OpenAI 兼容接口）

本项目默认示例对接火山引擎方舟（Ark）的 Doubao（豆包）模型，并通过 OpenAI 兼容接口调用（见 [llm.py](src/langgraph_ark_demo/llm.py#L9-L39)）。项目会尝试从根目录 `.env` 读取变量，你也可以直接在系统环境变量里设置。
如果你想改用其他家的 OpenAI 兼容模型服务（如 DeepSeek 等），把 `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` 换成对应服务的参数即可。

获取方式（在方舟控制台）：
- `LLM_API_KEY`：在控制台创建/查看 API Key，并复制出来使用
- `LLM_MODEL`：填写你创建的推理接入点 `endpoint_id`（即豆包模型的 Endpoint 标识），不是模型展示名称

必须：
- `LLM_API_KEY`
- `LLM_MODEL`

可选：
- `LLM_BASE_URL`（默认 `https://ark.cn-beijing.volces.com/api/v3`）
- `LLM_TEMPERATURE`（默认 `0.2`）

.env文件：

```bash
export LLM_API_KEY="your_api_key"
export LLM_MODEL="your_model_or_endpoint_id"
export LLM_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"
export LLM_TEMPERATURE="0.2"
```

## 运行 Demo

```bash
python3 src/langgraph_ark_demo/main.py
```

### 测试用例（5个prompt）

`main.py` 里测试了 5 个 prompt，以便能看到“工具调用、并行工具、记忆”这些典型行为（见 [main.py](src/langgraph_ark_demo/main.py#L79-L86)）：

1. `介绍一下腾讯`：演示调用公司简介工具 `top_internet_giant_profile`
2. `计算 (23 + 17) * 4`：演示调用计算器工具 `calculator`
3. `北京和上海现在天气怎么样？`：演示调用天气工具 `get_weather`
4. `介绍一下 Google、字节、阿里、Apple这几家公司`：演示同一轮里并行调用多个工具（多次公司简介查询）以及调用出错重试机制
5. `我前面问了哪几个问题？`：演示同一 `thread_id` 下如何利用历史 `messages` 的记忆


示例输出（建议先看一遍，你会很快“对上号”；包含 ANSI 颜色码，便于对照理解每一步发生了什么）：
- log文件：[`main_run_output_ansi.log`](main_run_output_ansi.log)
- 推荐查看方式：`less -R main_run_output_ansi.log`
- GitHub 网页可读版本：
  - 纯文本（无转义）：[`main_run_output.txt`](main_run_output.txt)
  - 彩色预览（SVG）：[`main_run_output.svg`](main_run_output.svg)

### 运行时会看到的典型行为

`main.py` 内置了 5 组 prompt。跑的时候它会把每一步 State 里新增的消息都打印出来（Human/AI/Tool），你可以用它来“从输出反推图是怎么跑的”。大概会看到这些现象：

- **State 会一直变大**：你会频繁看到 `[当前消息数] N`，它表示 `state["messages"]` 总条数变成了 N（这里用 `add_messages` 自动追加，见 [graph.py](src/langgraph_ark_demo/graph.py#L15-L17)）
- **图会在节点间“来回跑”**：多数问题会走 `START -> assistant -> (tools)? -> assistant`（节点/边定义见 [graph.py](src/langgraph_ark_demo/graph.py#L55-L64)）
- **看到 tool_call 就意味着要去 tools 节点**：当 `(AIMessage)` 里出现 `tool_call = xxx({...})`，说明模型产出了 `tool_calls`，图会用 `tools_condition` 从 `assistant` 跳去 `tools` 执行
- **ToolNode 就是负责“真调用工具”的**：进入 `tools` 节点后你会看到 `(ToolMessage) Tool Return:`，那就是工具结果；然后图会回到 `assistant` 让模型把结果整理成用户能读懂的话
- **并行工具调用也很常见**：同一个 `(AIMessage)` 里可能出现多条 `tool_call = ...`，后面也会跟着多条 `(ToolMessage)`（例如“北京和上海天气”会并行调用两次 `get_weather(city=...)`）
- **记忆靠 thread_id**：同一 `thread_id` 下，历史 `messages` 会被 checkpointer 复用，所以最后一问能回顾前面的内容；换个 `thread_id` 就相当于开了个新会话（见 [main.py](src/langgraph_ark_demo/main.py#L70-L90)）

对应到这 5 个示例 prompt，你通常会观察到：
- **公司简介**：触发 `top_internet_giant_profile(company=...)`
- **数学计算**：触发 `calculator(code=...)`，工具返回数值后再组织回答
- **多城市天气**：一次触发多次 `get_weather(city=...)` 并返回多条 `ToolMessage`

输出文件对照阅读会更快：
- 纯文本（GitHub 直接读）：[`main_run_output.txt`](main_run_output.txt)
- 彩色预览（GitHub 直接看）：[`main_run_output.svg`](main_run_output.svg)

## 关键概念速查（Messages / State / Nodes / Edges）

这个项目本质上是：把“对话消息”当成 State，让图沿着 Node/Edge 跑起来。所以先把下面这些词对齐，会省很多时间：

消息（Messages，见 [main.py](src/langgraph_ark_demo/main.py#L1-L67)）：
- `HumanMessage`：用户输入的消息（Prompt）
- `AIMessage`：模型输出的消息（可能带 `tool_calls`，表示“我想调用工具了”）
- `ToolMessage`：工具执行结果消息（由 `ToolNode` 写入到 `messages`）
- `SystemMessage`：系统指令消息（本项目每次调用模型都会先塞一条，见 [graph.py](src/langgraph_ark_demo/graph.py#L19-L27)）

状态（State，见 [graph.py](src/langgraph_ark_demo/graph.py#L15-L17)）：
- `GraphState`：整个图在运行时流转的状态容器
- `messages`：状态里的核心字段；使用 `add_messages` 聚合器，让节点只返回新增消息即可自动追加

节点与边（Nodes / Edges，见 [graph.py](src/langgraph_ark_demo/graph.py#L55-L64)）：
- Node（节点）：一个可执行的步骤，本项目只有 `assistant`（调用模型）和 `tools`（执行工具）
- Edge（边）：节点之间的转移关系，例如 `START -> assistant`、`tools -> assistant`
- Conditional Edge（条件边）：运行时根据条件选择走哪条边，本项目用 `tools_condition` 判断 `AIMessage` 是否包含 `tool_calls`

## 图定义的最小套路（照这个顺序写就行）

如果你要自己写一个最小 LangGraph 工具调用图，照着这 5 步搭一般就够了（本项目完整实现见 [graph.py](src/langgraph_ark_demo/graph.py#L29-L64)）：

1. 定义 State（至少要有 `messages`）
2. 准备工具列表，并对 LLM 执行 `bind_tools(...)`
3. 创建 `StateGraph(StateType)`，并 `add_node(...)` 添加 `assistant` / `tools`
4. 用 `add_edge(...)` 串起主流程，用 `add_conditional_edges(...)` 做工具调用路由
5. 选择一个 checkpointer（可选但强烈推荐），`compile(checkpointer=...)` 得到可运行的 graph

## LangGraph 在本项目中的最小用法

### 1) 定义 State（把消息作为状态的一部分）

见 [graph.py](src/langgraph_ark_demo/graph.py#L15-L17)：

- `GraphState` 只有一个字段：`messages`
- `messages` 用 `add_messages` 做“聚合器”：每个节点只需要返回新增消息，LangGraph 会把它们追加进状态

### 2) 准备工具 + 绑定到 LLM（Tool Calling 的关键）

见 [graph.py](src/langgraph_ark_demo/graph.py#L47-L53)：

- `tools = all_tools()`：收集所有工具（见 [tool/__init__.py](src/langgraph_ark_demo/tool/__init__.py#L8-L9)）
- `llm = get_llm()`：构造 `ChatOpenAI`（OpenAI 兼容接口）
- `llm = llm.bind_tools(tools)`：把工具 schema 交给模型，让模型在需要时产出 `tool_calls`

### 3) 用 StateGraph 串起两个节点：assistant + tools

见 [graph.py](src/langgraph_ark_demo/graph.py#L55-L64)：

- `assistant` 节点：`llm.invoke([SystemMessage, *messages])` 得到 `AIMessage`
- `tools` 节点：`ToolNode(tools)` 自动执行 `AIMessage.tool_calls` 并写入 `ToolMessage`
- 边：
  - `START -> assistant`
  - `assistant -(tools_condition)-> tools`（当模型产出 tool_calls 时走这条边）
  - `tools -> assistant`（工具执行完回到模型组织最终回答）

### 4) 加上 checkpointer，用 thread_id 让对话“可记忆”

见 [graph.py](src/langgraph_ark_demo/graph.py#L63-L64)：

- `MemorySaver()` 是内存级 checkpoint
- `compile(checkpointer=...)` 后，运行时用 `config={"configurable":{"thread_id":...}}` 指定会话

同一个 `thread_id`：同一段对话（共享历史状态）  
不同 `thread_id`：多段隔离对话（互不影响）

## 最小代码：一句话调用（invoke）

`main.py` 用的是 `stream` 来展示中间过程；如果你只关心最终结果，可以用 `invoke`：

```python
from langchain_core.messages import HumanMessage
from langgraph_ark_demo.graph import build_graph

graph = build_graph()
config = {"configurable": {"thread_id": "quickstart"}}

state = graph.invoke({"messages": [HumanMessage(content="计算 (23 + 17) * 4")]}, config=config)
print(state["messages"][-1].content)
```

## 最小代码：流式观察每一步（stream）

```python
from langchain_core.messages import HumanMessage
from langgraph_ark_demo.graph import build_graph

graph = build_graph()
config = {"configurable": {"thread_id": "debug"}}

events = graph.stream(
    {"messages": [HumanMessage(content="北京和上海现在天气怎么样？")]},
    config=config,
    stream_mode="values",
)

for event in events:
    last = event["messages"][-1]
    print(type(last).__name__, getattr(last, "content", ""))
```

## 如何添加一个新工具

1) 在 [`src/langgraph_ark_demo/tool/`](src/langgraph_ark_demo/tool/) 新增一个函数，并用 `@tool` 装饰：

```python
from langchain_core.tools import tool

@tool
def my_tool(x: str) -> str:
    """用一句话描述该工具做什么、输入输出是什么。"""
    return f"got: {x}"
```

2) 在 [tool/__init__.py](src/langgraph_ark_demo/tool/__init__.py#L1-L9) 里导出并加入 `all_tools()` 返回列表。

3) 不需要改图结构：`ToolNode(tools)` 会自动执行新工具；`llm.bind_tools(tools)` 会把新工具 schema 交给模型。

## 常见问题

### Q: 为什么最后一问能“记住”前面的问题？

因为图在编译时绑定了 `MemorySaver`，并且 `main.py` 在每次调用时都传了相同的 `thread_id`。因此每次运行都会从 checkpoint 里恢复同一份状态并追加新消息。

### Q: 天气工具要 Key 吗？

不需要。`get_weather` 使用 open-meteo 的公开接口（见 [weather.py](src/langgraph_ark_demo/tool/weather.py#L23-L117)）。
