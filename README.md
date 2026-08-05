# AI 求职知识库与岗位匹配 Agent

一个面向求职场景的本地 AI Agent Demo。它可以把个人简历、项目经历、面试复盘和岗位 JD 构造成求职知识库，再基于检索结果生成岗位匹配分析、面试回答和简历优化建议。

![AI Job Agent preview](assets/app-preview.png)

## 项目亮点

- **个人求职知识库**：支持维护简历、项目、面试题、岗位 JD、打招呼模板等 Markdown/TXT 资料。
- **RAG 检索流程**：先从本地知识库检索相关经历，再基于证据生成回答，降低“编造经历”的风险。
- **岗位匹配 Agent**：输入 JD 后，输出匹配点、能力缺口、简历关键词和可用于沟通的项目卖点。
- **面试问答辅助**：针对面试问题检索个人经历，生成结构化回答草稿。
- **简历优化建议**：根据目标岗位，给出更贴近 JD 的简历表达和项目 bullet。
- **本地兜底模式**：没有 API Key 时也能查看检索结果和结构化建议；配置 Claude API 后可生成更自然的回答。

## 技术栈

- Python
- Streamlit
- LangChain / Claude API
- RAG / Embedding / Prompt Engineering
- Markdown knowledge base

## 目录结构

```text
ai_job_agent/
├── app.py                  # Streamlit Web 界面
├── cli.py                  # 命令行 Demo
├── src/
│   ├── knowledge_base.py   # 文档读取、切分和检索
│   ├── job_agent.py        # 岗位匹配、面试问答、简历优化逻辑
│   ├── llm.py              # Claude 调用封装
│   └── prompts.py          # Prompt 模板
├── data/                   # 本地求职知识库
├── examples/               # 示例 JD 和输入材料
├── assets/                 # README 截图和展示图
├── requirements.txt
└── .env.example
```

## 快速开始

进入项目目录：

```powershell
cd C:\求职\ai个人库\ai_job_agent
```

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

如果你已经有 Claude API Key，可以复制 `.env.example` 为 `.env`，然后填写：

```text
ANTHROPIC_API_KEY=your_api_key_here
```

运行网页应用：

```powershell
python -m streamlit run app.py
```

也可以先跑命令行 Demo：

```powershell
python cli.py --demo --no-llm
```

如果已配置 Claude API：

```powershell
python cli.py --demo
```

## 使用方式

1. 在 **知识库管理** 中添加或上传个人材料，例如项目经历、面试复盘、目标岗位 JD。
2. 在 **岗位匹配** 中粘贴岗位描述，生成匹配度分析和简历优化方向。
3. 在 **面试问答** 中输入面试问题，生成基于个人经历的回答草稿。
4. 在 **简历优化** 中输入目标方向，得到更适合岗位的项目表达。

## 可写进简历的项目描述

**AI 求职知识库与岗位匹配 Agent | 个人项目**  
AI 应用开发 - Python, LangChain, Claude API, RAG, Embedding, Prompt Engineering

- 基于个人简历、项目经历、面试题库和岗位 JD 构建求职知识库，支持岗位匹配分析、简历优化建议和面试回答生成。
- 使用本地 Embedding 检索候选经历片段，并结合 Claude 生成结构化分析，降低回答与简历事实不一致的风险。
- 设计 Prompt 约束模型必须基于证据回答，输出匹配点、能力缺口、可补充关键词和面试表达建议。
- 使用 Streamlit 构建可交互页面，支持知识库新增、文件上传、检索测试、JD 分析和面试问答。

## 隐私提醒

开源前请确认不要上传真实 API Key、手机号、邮箱、身份证、成绩单、合同、Offer、聊天记录等敏感信息。本项目默认忽略 `.env` 和常见本地缓存文件。

