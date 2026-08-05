from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path

try:
    import streamlit as st
except ModuleNotFoundError:
    print("请先安装 Streamlit：python -m pip install streamlit python-dotenv")
    sys.exit(1)

from src.job_agent import analyze_job, answer_interview_question, suggest_resume
from src.knowledge_base import KnowledgeBase


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"


def safe_filename(name: str) -> str:
    name = name.strip() or "new_note"
    name = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", name)
    return name[:40].strip("_") or "new_note"


def save_knowledge_note(title: str, category: str, content: str) -> Path:
    DATA_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"user_{timestamp}_{safe_filename(title)}.md"
    path = DATA_DIR / filename
    body = f"# {title.strip()}\n\n分类：{category.strip() or '未分类'}\n\n{content.strip()}\n"
    path.write_text(body, encoding="utf-8")
    return path


def save_uploaded_file(uploaded_file) -> Path:
    DATA_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    original = safe_filename(Path(uploaded_file.name).stem)
    suffix = Path(uploaded_file.name).suffix.lower() or ".md"
    if suffix not in [".md", ".txt"]:
        suffix = ".txt"
    path = DATA_DIR / f"upload_{timestamp}_{original}{suffix}"
    text = uploaded_file.getvalue().decode("utf-8", errors="ignore")
    path.write_text(text, encoding="utf-8")
    return path


def list_knowledge_files() -> list[Path]:
    DATA_DIR.mkdir(exist_ok=True)
    return sorted(DATA_DIR.glob("*.md")) + sorted(DATA_DIR.glob("*.txt"))


st.set_page_config(page_title="AI 求职知识库 Agent", layout="wide")

st.title("AI 求职知识库与岗位匹配 Agent")
st.caption("先构建个人知识库，再把 JD、面试问题或目标岗位粘贴进来生成分析。")

with st.sidebar:
    st.header("设置")
    use_llm = st.toggle("调用 Claude 生成回答", value=True)
    top_k = st.slider("检索证据数量", min_value=3, max_value=10, value=6)
    st.info("保存到知识库的新资料，会在下一次分析时自动参与检索。")

tab_kb, tab_match, tab_interview, tab_resume = st.tabs(
    ["知识库管理", "岗位匹配", "面试问答", "简历优化"]
)

with tab_kb:
    st.subheader("新增知识")
    st.caption("可以把新项目经历、面试复盘、岗位 JD、打招呼模板、简历版本说明放进来。")

    with st.form("add_knowledge_note"):
        title = st.text_input("标题", placeholder="例如：字节大模型测试开发面试复盘")
        category = st.selectbox(
            "分类",
            ["项目经历", "面试复盘", "岗位 JD", "简历素材", "打招呼模板", "学习笔记", "其他"],
        )
        content = st.text_area(
            "内容",
            height=220,
            placeholder="把你想让 Agent 记住的内容粘贴在这里。越真实、越具体，后面匹配和回答越稳。",
        )
        submitted = st.form_submit_button("保存到知识库", type="primary")

    if submitted:
        if not title.strip() or not content.strip():
            st.warning("标题和内容都要填写。")
        else:
            path = save_knowledge_note(title, category, content)
            st.success(f"已保存：{path.name}")

    st.divider()
    st.subheader("上传知识文件")
    uploaded_file = st.file_uploader("上传 Markdown 或文本文件", type=["md", "txt"])
    if uploaded_file and st.button("保存上传文件"):
        path = save_uploaded_file(uploaded_file)
        st.success(f"已保存：{path.name}")

    st.divider()
    st.subheader("当前知识库")
    files = list_knowledge_files()
    st.write(f"当前共有 {len(files)} 个知识文件。")

    if files:
        selected_name = st.selectbox("选择文件预览", [file.name for file in files])
        selected_path = DATA_DIR / selected_name
        file_text = selected_path.read_text(encoding="utf-8", errors="ignore")
        st.text_area("文件内容预览", file_text, height=260)

        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button("刷新知识库列表"):
                st.rerun()
        with col_b:
            st.caption("如需删除文件，建议先在本地 data 文件夹里手动确认后再删。")

    st.divider()
    st.subheader("测试知识库检索")
    query = st.text_input("输入检索问题", placeholder="例如：我有哪些经历匹配 Agent 开发？")
    if st.button("检索相关资料"):
        if not query.strip():
            st.warning("先输入一个问题。")
        else:
            kb = KnowledgeBase.from_directory(DATA_DIR)
            results = kb.search(query, top_k=top_k)
            for chunk, score in results:
                with st.expander(f"{chunk.source}#{chunk.chunk_id} | score={score:.3f}"):
                    st.write(chunk.text)

with tab_match:
    jd_text = st.text_area(
        "粘贴岗位 JD",
        height=260,
        placeholder="把 BOSS、官网或猎聘上的岗位描述粘贴到这里。",
    )
    if st.button("分析岗位匹配", type="primary"):
        if not jd_text.strip():
            st.warning("先粘贴一段岗位 JD。")
        else:
            with st.spinner("正在检索知识库并生成分析..."):
                result = analyze_job(jd_text, use_llm=use_llm, top_k=top_k)
            st.subheader("分析结果")
            st.write(result["answer"])
            st.subheader("引用证据")
            for chunk, score in result["evidence"]:
                with st.expander(f"{chunk.source}#{chunk.chunk_id} | score={score:.3f}"):
                    st.write(chunk.text)

with tab_interview:
    question = st.text_area(
        "输入面试问题",
        height=160,
        placeholder="例如：你为什么适合大模型测试开发岗位？",
    )
    if st.button("生成面试回答"):
        if not question.strip():
            st.warning("先输入一个面试问题。")
        else:
            with st.spinner("正在准备回答..."):
                result = answer_interview_question(question, use_llm=use_llm, top_k=top_k)
            st.subheader("回答草稿")
            st.write(result["answer"])
            st.subheader("引用证据")
            for chunk, score in result["evidence"]:
                with st.expander(f"{chunk.source}#{chunk.chunk_id} | score={score:.3f}"):
                    st.write(chunk.text)

with tab_resume:
    role = st.text_input("目标岗位", value="AI Agent 开发实习生")
    if st.button("生成简历优化建议"):
        with st.spinner("正在分析简历优化方向..."):
            result = suggest_resume(role, use_llm=use_llm, top_k=top_k)
        st.subheader("优化建议")
        st.write(result["answer"])
        st.subheader("引用证据")
        for chunk, score in result["evidence"]:
            with st.expander(f"{chunk.source}#{chunk.chunk_id} | score={score:.3f}"):
                st.write(chunk.text)
