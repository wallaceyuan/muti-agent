# Multi-Agent 智能体系统教程

基于 LangGraph 的多智能体系统渐进式学习教程，从简单到复杂，掌握多智能体协作的核心概念。

## 📚 项目概述

本项目提供了一套完整的学习材料，帮助您从零开始掌握 LangGraph 多智能体开发：

- ✅ **最小示例**：200行代码理解核心概念
- ✅ **医疗场景**：完整的智能诊疗助手系统
- ✅ **人机协同**：支持人工确认和多科室会诊
- ✅ **外部工具集成**：Tavily + Wikipedia
- ✅ **详细文档**：学习路径、架构设计、使用指南
- ✅ **双语言支持**：Python 和 JavaScript 版本

---

## 🚀 快速开始

### 环境要求

```
Python 版本:
- Python >= 3.10
- pip 或 poetry

Node.js 版本:
- Node.js >= 18.0.0
- npm 或 yarn
```

### 一键运行（推荐）

```bash
# Python 版本
python run_medical_system_with_tools.py

# Node.js 版本
node run_medical_system_with_tools.js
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

### Node.js 版本安装

#### 1. 检查 Node.js 版本

```bash
node --version
# 确保 >= 18.0.0
```

#### 2. 安装依赖

```bash
# 安装依赖
npm install

# 或使用 package.json
npm install --save @langchain/core @langchain/langgraph @langchain/openai @langchain/community
```

#### 3. 配置环境变量

创建 `.env` 文件：

```bash
OPENAI_API_KEY=your-openai-api-key-here
TAVILY_API_KEY=your-tavily-api-key-here
```

---

## 🎮 运行说明

### Python 版本运行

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

#### 运行原版系统

```bash
python run_medical_system.py

# 选择模式：
# 1. 交互式问诊（自定义输入）
# 2. 演示模式（预设案例）
```

#### 运行最小示例

```bash
python 01-minimal-multi-agent.py
```

### Node.js 版本运行

```bash
node run_medical_system_with_tools.js
```

功能与 Python 版本完全一致。

---

## 📁 项目结构

```
Muti-Agent/
├── 📂 核心代码
│   ├── run_medical_system_with_tools.py    # Python 主程序（人机协同版）
│   ├── run_medical_system_with_tools.js    # JavaScript 主程序
│   ├── run_medical_system.py               # Python 原版
│   ├── 02-medical-diagnosis-system.py       # Python 简化版
│   └── 01-minimal-multi-agent.py            # 最小示例
│
├── 📂 学习示例
│   ├── step1-simple.js                       # JS学习示例1
│   ├── step2-routing.js                      # JS学习示例2
│   ├── step3-parallel.js                     # JS学习示例3
│   └── step4-accumulator.js                  # JS学习示例4
│
├── 📂 配置文件
│   ├── requirements-medical-tools.txt        # Python 依赖
│   ├── package-medical-tools.json            # Node.js 依赖
│   └── .env.example                          # 环境变量示例
│
├── 📂 文档
│   ├── README.md                              # 本文件
│   ├── ARCHITECTURE.md                       # 系统架构设计文档 ⭐
│   ├── LEARNING_GUIDE.md                     # 完整学习指南
│   ├── LEARNING_QUICKSTART.md                # 快速开始指南
│   ├── HUMAN_AI_GUIDE.md                     # 人机协同功能说明
│   ├── MEDICAL_SYSTEM_GUIDE.md              # 医疗系统详解
│   ├── TOOLS_INTEGRATION_GUIDE.md            # 工具集成指南
│   ├── JS_VS_PYTHON.md                       # JS vs Python 对比
│   ├── RAG_GUIDE.md                           # RAG 开发指南
│   └── COMPUTE_GUIDE.md                       # 重计算任务说明
│
└── 📂 其他
    ├── setup_and_run.sh                       # 一键启动脚本
    └── .spec-workflow/                         # 工作流配置
```

---

## 🎯 学习路径

### 🎓 初学者路径（1-2天）

```
第1步：理解核心概念（1小时）
├─ 阅读 README.md
├─ 运行 01-minimal-multi-agent.py
├─ 理解状态、节点、路由
└─ 完成进阶练习

第2步：医疗系统实践（2-3小时）
├─ 运行 run_medical_system_with_tools.py
├─ 阅读 MEDICAL_SYSTEM_GUIDE.md
├─ 理解 Graph 结构
└─ 尝试添加新科室

第3步：深入学习（可选）
├─ 阅读 ARCHITECTURE.md（系统架构）
├─ 阅读 LEARNING_GUIDE.md（完整指南）
└─ 阅读 HUMAN_AI_GUIDE.md（人机协同）
```

### 💻 进阶开发者路径（3-5天）

```
第1天：基础掌握
├─ 完成初学者路径
└─ 理解所有核心概念

第2天：工具集成
├─ 阅读 TOOLS_INTEGRATION_GUIDE.md
├─ 实践 RAG（RAG_GUIDE.md）
└─ 集成外部 API

第3天：人机协同
├─ 阅读 HUMAN_AI_GUIDE.md
├─ 理解条件路由循环
└─ 实现自定义交互

第4天：架构设计
├─ 阅读 ARCHITECTURE.md
├─ 理解分层架构
└─ 设计新场景系统

第5天：实战项目
├─ 选择场景（教育/金融/法律）
├─ 参考场景对比（SCENE_COMPARISON.md）
└─ 完整实现
```

---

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

---

## 💡 核心概念速查

### 1. 状态定义

```python
from typing import TypedDict, Annotated
from operator import add

class State(TypedDict):
    # 输入字段
    patient_name: str
    symptoms: str

    # 累积字段（自动合并）
    web_search_results: Annotated[list, add]
    diagnosis_history: list

    # 输出字段
    doctor_diagnosis: str
    treatment_plan: str
```

### 2. Agent 节点

```python
def my_agent(state: State) -> dict:
    """Agent 函数模板"""
    # 1. 提取状态
    input_data = state["field"]

    # 2. 执行逻辑
    result = process(input_data)

    # 3. 返回更新
    return {"output_field": result}
```

### 3. 条件路由

```python
def router(state: State) -> str:
    """路由函数"""
    if state["field"] == "A":
        return "agent_a"
    else:
        return "agent_b"

# 配置路由
builder.add_conditional_edges(
    "source_node",
    router,
    ["agent_a", "agent_b"]
)
```

### 4. 图构建

```python
from langgraph.graph import START, END, StateGraph

builder = StateGraph(State)

# 添加节点
builder.add_node("agent", my_agent)

# 添加边
builder.add_edge(START, "agent")
builder.add_edge("agent", END)

# 编译
graph = builder.compile()

# 运行
result = graph.invoke(initial_state)
```

---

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

### Q7: Python 和 JavaScript 版本有什么区别？

**A:** 功能完全一致，区别：

| 方面 | Python | JavaScript |
|------|--------|------------|
| 语法 | 更简洁 | 类似前端开发 |
| 依赖 | pip | npm |
| 类型提示 | TypedDict | TypeScript |
| 异步 | asyncio | Promise/async-await |
| 生态 | 更成熟 | 快速发展中 |

**建议：**
- 后端开发 → Python
- 全栈开发 → JavaScript
- 根据团队技术栈选择

详见：`JS_VS_PYTHON.md`

### Q8: 如何查看诊断历史？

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

---

## 📊 场景对比

| 特性 | 客服系统 | 医疗系统 | 教育系统 | 法律系统 |
|------|---------|---------|---------|---------|
| **输入** | 用户问题 | 患者症状 | 学生问题 | 法律咨询 |
| **分类器** | 接待员 | 分诊护士 | 学科顾问 | 律师助理 |
| **专家** | 定价/技术/服务 | 4个专科 | 各科教师 | 民事/刑事/商法 |
| **紧急度** | 无 | 高/中/低 | 难度等级 | 紧急/一般 |
| **工具集成** | 知识库 | 搜索+百科 | 题库 | 法条检索 |
| **人机协同** | 转人工 | 多科室会诊 | 家长确认 | 律师审核 |

---

## 📖 推荐阅读顺序

### 入门阶段

```
1. README.md（本文件）
   └─ 了解项目全貌

2. LEARNING_QUICKSTART.md
   └─ 快速开始，运行示例

3. MEDICAL_SYSTEM_GUIDE.md
   └─ 深入理解代码结构
```

### 进阶阶段

```
1. HUMAN_AI_GUIDE.md
   └─ 学习人机协同实现

2. TOOLS_INTEGRATION_GUIDE.md
   └─ 学习外部工具集成

3. LEARNING_GUIDE.md
   └─ 完整学习指南
```

### 高级阶段

```
1. ARCHITECTURE.md
   └─ 系统架构设计文档

2. JS_VS_PYTHON.md
   └─ 技术选型对比

3. RAG_GUIDE.md
   └─ RAG 系统开发
```

---

## 🎓 进阶练习

### 练习 1：添加新科室（难度 ⭐⭐）

添加"儿科医生"：

```python
def pediatric_doctor(state):
    print("👶 [儿科医生] 评估儿童健康...")
    # 实现逻辑...

# 更新路由
def route_to_doctor(state):
    if state["department"] == "pediatrics":
        return "pediatric_doctor"
    # ...
```

### 练习 2：集成新工具（难度 ⭐⭐⭐）

集成天气 API（影响过敏诊断）：

```python
import requests

def get_weather_data(state):
    # 获取患者位置天气
    weather = requests.get(f"api?location={state['location']}")
    return {"weather": weather.json()}

# 在皮肤科诊断中使用天气数据
def dermatology_doctor(state):
    weather_context = state.get("weather", {})
    # 结合天气和症状诊断
    ...
```

### 练习 3：创建新场景（难度 ⭐⭐⭐⭐）

参考医疗系统，创建**教育辅导系统**：

```
学生提问 → 学科识别 → 路由器 → 专业教师 → 学习建议 → 最终报告
```

参考：`SCENE_COMPARISON.md`

---

## 🤝 参与贡献

欢迎提出问题和建议！

**有问题？**
- 查看对应的文档文件
- 检查环境配置
- 查看常见问题

**想扩展？**
- 告诉我您想实现的功能
- 我会提供详细的实现方案
- 包括代码框架和步骤指导

---

## 🚀 开始使用

```bash
# 1. 安装依赖
pip install -r requirements-medical-tools.txt

# 2. 配置 API Key
export OPENAI_API_KEY="your-key-here"

# 3. 运行系统
python run_medical_system_with_tools.py
```

---

## 📚 完整文档索引

| 文档 | 说明 | 适用人群 |
|------|------|----------|
| **README.md** | 项目总览（本文件） | 所有人 |
| **ARCHITECTURE.md** | 系统架构设计文档 ⭐ | 架构师、高级开发 |
| **LEARNING_GUIDE.md** | 完整学习指南 | 初学者、进阶学习 |
| **LEARNING_QUICKSTART.md** | 快速开始指南 | 初学者 |
| **MEDICAL_SYSTEM_GUIDE.md** | 医疗系统详解 | 想深入理解代码 |
| **HUMAN_AI_GUIDE.md** | 人机协同功能说明 | 想添加人工交互 |
| **TOOLS_INTEGRATION_GUIDE.md** | 工具集成指南 | 想集成外部API |
| **JS_VS_PYTHON.md** | JS vs Python 对比 | 技术选型决策 |
| **RAG_GUIDE.md** | RAG 开发指南 | 需要知识库功能 |
| **COMPUTE_GUIDE.md** | 重计算任务说明 | 性能优化参考 |
| **SCENE_COMPARISON.md** | 场景对比分析 | 想应用到其他领域 |

---

## ⚠️ 重要声明

**本教程的所有代码仅供学习和演示用途！**

- ❌ 医疗系统不能替代专业医生诊断
- ❌ 不具备真实的医疗/金融/法律资质
- ✅ 仅用于理解多智能体系统架构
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
- Node.js: 18+
- LangGraph: 0.2+
- LangChain: 0.3+

---

**祝学习愉快！** 🚀
