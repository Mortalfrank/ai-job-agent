from __future__ import annotations

from pathlib import Path

from .knowledge_base import KnowledgeBase, format_evidence
from .llm import call_claude
from .prompts import interview_prompt, job_match_prompt, resume_suggestion_prompt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


def load_kb() -> KnowledgeBase:
    return KnowledgeBase.from_directory(DATA_DIR)


def analyze_job(jd_text: str, use_llm: bool = True, top_k: int = 6) -> dict[str, object]:
    kb = load_kb()
    evidence_results = kb.search(jd_text, top_k=top_k)
    evidence = format_evidence(evidence_results)
    answer = call_claude(job_match_prompt(jd_text, evidence), use_llm=use_llm)
    return {"answer": answer, "evidence": evidence_results}


def answer_interview_question(question: str, use_llm: bool = True, top_k: int = 6) -> dict[str, object]:
    kb = load_kb()
    evidence_results = kb.search(question, top_k=top_k)
    evidence = format_evidence(evidence_results)
    answer = call_claude(interview_prompt(question, evidence), use_llm=use_llm)
    return {"answer": answer, "evidence": evidence_results}


def suggest_resume(target_role: str, use_llm: bool = True, top_k: int = 8) -> dict[str, object]:
    kb = load_kb()
    evidence_results = kb.search(target_role, top_k=top_k)
    evidence = format_evidence(evidence_results)
    answer = call_claude(resume_suggestion_prompt(target_role, evidence), use_llm=use_llm)
    return {"answer": answer, "evidence": evidence_results}

