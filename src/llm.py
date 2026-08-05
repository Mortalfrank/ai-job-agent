from __future__ import annotations

import os

from .prompts import SYSTEM_PROMPT


DEFAULT_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")


def call_claude(prompt: str, use_llm: bool = True, model: str = DEFAULT_MODEL) -> str:
    if not use_llm:
        return local_fallback(prompt, reason="已启用本地模式")

    try:
        from langchain_anthropic import ChatAnthropic
        from langchain_core.messages import HumanMessage, SystemMessage

        llm = ChatAnthropic(model=model, temperature=0.2, max_tokens=1600)
        response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)])
        return str(response.content)
    except Exception as exc:
        return local_fallback(prompt, reason=f"Claude 调用失败：{type(exc).__name__}: {exc}")


def local_fallback(prompt: str, reason: str) -> str:
    preview = prompt[:1600]
    return f"""
{reason}

我已经完成了知识库检索，但当前没有调用大模型生成最终文案。你可以先根据下面的检索上下文手动整理回答，或配置 API 后重新运行。

建议回答框架：
1. 先用一句话总结岗位要求。
2. 从 Curu、Camin、VLA 或 AI 求职 Agent 中选 2-3 个最贴近的证据。
3. 明确说出你能做什么，以及还需要补什么。
4. 面试表达要诚实，不要把 Demo 包装成企业级项目。

检索与任务预览：
{preview}
""".strip()

