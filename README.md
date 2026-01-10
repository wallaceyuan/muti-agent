# Multi-Agent 智能体系统

基于 LangGraph 的多智能体协作系统，实现了完整的医疗诊断场景。

## 📚 项目概述

本项目的核心是一个智能医疗诊断助手系统，展示了多智能体协作的完整流程：

- ✅ **多智能体协作**：分诊护士 + 专科医生
- ✅ **智能路由**：根据症状自动分配科室
- ✅ **人机协同**：支持人工确认和多科室会诊
- ✅ **外部工具集成**：Tavily 搜索 + Wikipedia 知识库
- ✅ **诊断历史**：记录所有科室的诊断意见

---

## 🚀 快速开始

### 环境要求

```
- Python >= 3.10
- pip 或 poetry
```

### 一键运行（推荐）

```bash
python run_medical_system_with_tools.py
```

---

## 📦 安装指南

### Python 版本安装

#### 1. 检查 Python 版本

```bash
python --version
# 确保 >= 3.10
```

#### 2. 创建虚拟环境（推荐）

```bash
# 使用 venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 使用 conda
conda create -n multi-agent python=3.11
conda activate multi-agent
```

#### 3. 安装依赖

```bash
# 安装核心依赖
pip install langchain>=0.3.0
pip install langchain-openai>=0.2.0
pip install langchain-community>=0.3.0
pip install langgraph>=0.2.0

# 或使用 requirements 文件
pip install -r requirements-medical-tools.txt
```

#### 4. 配置环境变量

创建 `.env` 文件：

```bash
# 必需：OpenAI API Key
OPENAI_API_KEY=your-openai-api-key-here

# 可选：Tavily API Key（用于网络搜索）
TAVILY_API_KEY=your-tavily-api-key-here
```

或直接在终端设置：

```bash
export OPENAI_API_KEY="your-key-here"
export TAVILY_API_KEY="your-tavily-key-here"
```

**获取 API Key：**
- OpenAI: https://platform.openai.com/api-keys
- Tavily: https://tavily.com/

---

## 🎮 运行说明

#### 运行人机协同版（最新）✨

```bash
python run_medical_system_with_tools.py
```

**新增功能：**
- 🤝 人机协同 - 诊断前需人工确认
- 🔄 多科室会诊 - 支持重新诊断
- 📜 诊断历史 - 查看所有科室意见
- 🔍 外部工具 - Tavily + Wikipedia

**交互流程：**

```bash
请输入患者信息：
姓名: 张三
症状: 发烧、咳嗽、头痛

🏥 [分诊护士] 正在评估病情...
   ✓ 紧急程度: 🟡 中 - 建议尽快就医
   ✓ 科室分类: internal

🔍 [Tavily搜索] 正在搜索最新医疗信息...
📚 [Wikipedia] 正在查询医疗百科...

🩺 [内科医生] 正在分析...

======================================================================
🤝 [人机协同] 请确认诊断结果
======================================================================

📋 患者：张三
🏥 诊断科室：内科

📊 诊断意见：
[诊断内容...]

======================================================================
请选择：
  1. ✅ 确认诊断，继续生成治疗方案
  2. 🔄 不满意，选择其他科室重新诊断
  3. 📝 查看诊断历史
======================================================================

请输入选项 (1/2/3):
```

## 🏥 医疗系统详解

### 系统特性

| 特性 | 说明 |
|------|------|
| **多智能体协作** | 分诊护士 + 4个专科医生 |
| **人机协同** | 诊断前人工确认，支持重新诊断 |
| **外部工具集成** | Tavily 搜索 + Wikipedia 知识库 |
| **并行搜索** | 同时使用多个数据源 |
| **诊断历史** | 记录所有科室的诊断意见 |
| **智能路由** | 根据症状自动分配科室 |

### 智能体角色

| 角色 | 代码 | 职责 | 诊断范围 |
|------|------|------|----------|
| **分诊护士** | `triage_nurse` | 评估紧急程度，判断科室 | 紧急度 + 科室 |
| **内科医生** | `internal_medicine_doctor` | 呼吸、消化系统疾病 | 感冒、胃痛、咳嗽 |
| **外科医生** | `surgery_doctor` | 创伤、骨折、疼痛 | 外伤、骨折、扭伤 |
| **皮肤科医生** | `dermatology_doctor` | 皮肤相关问题 | 皮疹、过敏、湿疹 |
| **全科医生** | `general_practitioner` | 综合性复杂问题 | 全身乏力、复杂症状 |

### Graph 工作流

```
                    START
                      ↓
                ┌──────────────┐
                │ triage_nurse │
                └──────┬───────┘
                       │
           ┌───────────┴───────────┐
           ↓                       ↓
    ┌─────────────┐      ┌──────────────┐
    │ search_web  │      │search_wikipedia│
    └──────┬──────┘      └──────┬───────┘
           │                     │
           └──────────┬──────────┘
                      ↓
             ┌─────────────────┐
             │ route_to_doctor │
             └────────┬────────┘
                      │
        ┌─────────────┼─────────────┐
        ↓             ↓             ↓
   ┌────────┐  ┌────────┐  ┌────────┐
   │Internal│  │Surgery │  │Derm-   │
   │Medicine│  │Doctor  │  │atology │
   └───┬────┘  └───┬────┘  └───┬────┘
       │          │           │
       └──────────┴───────────┘
                  ↓
        ┌─────────────────┐
        │ human_confirma- │
        │    tion         │
        └────────┬────────┘
                 │
        ┌────────┴────────┐
        │                 │
    确认↓              ↓不满意
   ┌──────────┐   选择其他科室
   │generate_ │       │
   │treatment_ │       │
   │   plan    │       │
   └─────┬────┘       │
         │            │
         ↓            │
   ┌─────────┐         │
   │  format │         │
   │  advice │         │
   └─────┬───┘         │
         │            │
         ↓            ↓
       END      重新诊断
```


## 🛠️ 常见问题

### Q1: ModuleNotFoundError: No module named 'langgraph'

**A:** 未安装依赖，执行：

```bash
pip install langgraph>=0.2.0
```

### Q2: 未找到 OPENAI_API_KEY

**A:** 需要设置 API Key：

```bash
# 方式1：环境变量
export OPENAI_API_KEY="your-key-here"

# 方式2：.env 文件
echo "OPENAI_API_KEY=your-key-here" > .env
```

### Q3: Tavily 搜索失败

**A:** 可选功能，不影响主流程。如需使用：

1. 注册账号：https://tavily.com/
2. 获取 API Key
3. 设置环境变量：`export TAVILY_API_KEY="your-key"`

### Q4: 如何添加新科室？

**A:** 参考代码模板：

```python
# 1. 定义新医生
def new_specialist_doctor(state):
    print(f"\n[新科室医生] 正在诊断...")
    response = llm.invoke([
        SystemMessage(content="你是...专家"),
        HumanMessage(content=f"症状：{state['symptoms']}")
    ])
    return {
        "doctor_diagnosis": response.content,
        "diagnosis_history": [...],
        "current_department": "新科室"
    }

# 2. 添加到图
builder.add_node("new_specialist", new_specialist_doctor)

# 3. 配置路由
builder.add_edge("search_web", "new_specialist")
```

### Q5: 如何部署为 Web 服务？

**A:** 使用 FastAPI（Python）或 Express（Node.js）：

```python
# Python + FastAPI
from fastapi import FastAPI

app = FastAPI()
graph = build_graph_with_tools()

@app.post("/diagnose")
async def diagnose(patient_name: str, symptoms: str):
    result = await graph.ainvoke({
        "patient_name": patient_name,
        "symptoms": symptoms,
        # ... 其他字段
    })
    return result
```

### Q6: 如何调试状态流转？

**A:** 使用 LangSmith 可视化：

```python
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "your-langsmith-key"

# 运行后可在 LangSmith 查看追踪
```

### Q7: 如何查看诊断历史？

**A:** 运行时选择选项 3：

```bash
请输入选项 (1/2/3): 3

📜 详细诊断历史：

======================================================================
第 1 次诊断 - 内科
时间: 2025-01-05 14:30:25
[诊断内容...]

======================================================================
第 2 次诊断 - 全科
时间: 2025-01-05 14:35:10
[诊断内容...]
```


## 📚 项目文档

| 文档 | 说明 |
|------|------|
| **ARCHITECTURE.md** | 系统架构设计文档 |
| **MEDICAL_SYSTEM_GUIDE.md** | 医疗系统详解 |
| **HUMAN_AI_GUIDE.md** | 人机协同功能说明 |
| **TOOLS_INTEGRATION_GUIDE.md** | 工具集成指南 |

---

## ⚠️ 重要声明

**本项目的代码仅供演示和参考用途！**

- ❌ 医疗系统不能替代专业医生诊断
- ❌ 不具备真实的医疗资质
- ✅ 仅用于演示多智能体系统架构
- ✅ 实际应用需要专业数据和验证

---

## 📞 支持

### 官方文档

- [LangGraph 文档](https://langchain-ai.github.io/langgraph/)
- [LangChain 文档](https://python.langchain.com/)

### 社区资源

- [LangChain Discord](https://discord.gg/langchain)
- [LangChain GitHub](https://github.com/langchain-ai/langgraph)

---

**最后更新**: 2025-01-05

**版本**: v2.0 (人机协同版)

**技术栈**:
- Python: 3.10+
- LangGraph: 0.2+
- LangChain: 0.3+

---
