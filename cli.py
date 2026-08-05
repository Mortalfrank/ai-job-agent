from __future__ import annotations

import argparse
from pathlib import Path

from src.job_agent import analyze_job, answer_interview_question, suggest_resume


DEMO_JD = """
大模型测试开发实习生
岗位职责：
1. 深度参与大模型质量保障方向的落地，解决大模型在落地过程中的问题。
2. 基于 LLM 构建高效可靠的 Agent 核心引擎，实现流程智能化测试开发。
3. 通过对使用结果的数据分析，不断提升模型效果和使用体验。
4. 跟踪 Agent、RAG、Prompt Engineering 等前沿技术，推动技术落地。
岗位要求：
计算机相关专业，熟悉 Python 或 Java，了解 LangChain、RAG、Agent、Prompt 工程，有良好的沟通能力。
""".strip()


def print_evidence(evidence: list[tuple[object, float]]) -> None:
    print("\n=== 命中的知识库证据 ===")
    for chunk, score in evidence:
        print(f"- {chunk.source}#{chunk.chunk_id} score={score:.3f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="AI job matching agent")
    parser.add_argument("--mode", choices=["match", "interview", "resume"], default="match")
    parser.add_argument("--jd-file", help="Path to a job description text file")
    parser.add_argument("--question", help="Interview question or target role")
    parser.add_argument("--demo", action="store_true", help="Run with a demo JD")
    parser.add_argument("--no-llm", action="store_true", help="Do not call Claude")
    args = parser.parse_args()

    use_llm = not args.no_llm

    if args.mode == "match":
        if args.demo:
            jd_text = DEMO_JD
        elif args.jd_file:
            jd_text = Path(args.jd_file).read_text(encoding="utf-8")
        else:
            raise SystemExit("请使用 --demo 或 --jd-file 提供岗位 JD。")
        result = analyze_job(jd_text, use_llm=use_llm)
    elif args.mode == "interview":
        question = args.question or "请介绍一个你最匹配 AI 岗位的项目。"
        result = answer_interview_question(question, use_llm=use_llm)
    else:
        target_role = args.question or "AI Agent 开发实习生"
        result = suggest_resume(target_role, use_llm=use_llm)

    print("\n=== Agent 输出 ===\n")
    print(result["answer"])
    print_evidence(result["evidence"])


if __name__ == "__main__":
    main()

