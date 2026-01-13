from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


def get_llm() -> ChatOpenAI:
    """
    构造 OpenAI 兼容接口对应的 ChatOpenAI 实例。
    """

    root_dir = Path(__file__).resolve().parents[2]
    load_dotenv(dotenv_path=root_dir / ".env", override=False)


    api_key = os.getenv("LLM_API_KEY")
    model = os.getenv("LLM_MODEL")
    base_url = os.getenv("LLM_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")

    if not api_key or not model:
        root_dir = Path(__file__).resolve().parents[2]
        raise ValueError(
            "缺少环境变量：LLM_API_KEY / LLM_MODEL。\n"
            "请在系统环境变量中设置，或在项目根目录创建 .env 文件。\n"
            f"当前会尝试读取：{root_dir / '.env'}\n"
            "示例：\n"
            "LLM_API_KEY=your_api_key\n"
            "LLM_MODEL=your_model\n"
            "LLM_BASE_URL=https://ark.cn-beijing.volces.com/api/v3\n"
        )

    return ChatOpenAI(
        api_key=api_key,
        base_url=base_url,
        model=model,
        temperature=float(os.getenv("LLM_TEMPERATURE", "0.2")),
    )
