# 智能诊疗助手 - 系统架构设计文档

## 📋 文档信息

| 项目 | 信息 |
|------|------|
| **系统名称** | 智能诊疗助手 (Medical Diagnosis Assistant) |
| **版本** | v2.0 (人机协同版) |
| **文档日期** | 2025-01-05 |
| **文档类型** | 系统架构设计文档 |
| **作者** | AI 系统架构师 |

---

## 📑 目录

1. [系统概述](#1-系统概述)
2. [架构设计原则](#2-架构设计原则)
3. [系统架构](#3-系统架构)
4. [核心组件](#4-核心组件)
5. [数据流设计](#5-数据流设计)
6. [状态管理](#6-状态管理)
7. [路由策略](#7-路由策略)
8. [技术栈](#8-技术栈)
9. [部署架构](#9-部署架构)
10. [扩展性设计](#10-扩展性设计)
11. [安全性考虑](#11-安全性考虑)
12. [性能优化](#12-性能优化)
13. [监控与日志](#13-监控与日志)
14. [未来演进](#14-未来演进)

---

## 1. 系统概述

### 1.1 系简介

智能诊疗助手是一个基于**多智能体（Multi-Agent）**架构的医疗咨询系统，通过模拟真实医院的诊疗流程，为用户提供智能化的健康咨询服务。

### 1.2 核心特性

```
✅ 多智能体协作 - 分诊护士、专科医生协同工作
✅ 外部工具集成 - Tavily 搜索 + Wikipedia 知识库
✅ 人机协同 - 诊断结果需人工确认
✅ 多科室会诊 - 支持重新诊断和跨科室协作
✅ 并行处理 - 搜索任务并行执行，提高效率
✅ 状态持久化 - 完整的诊断历史追踪
```

### 1.3 业务流程

```
┌─────────┐
│ 用户输入 │ 症状描述
└────┬────┘
     ↓
┌─────────────┐
│ 分诊护士Agent │ 评估紧急程度和科室分类
└──────┬──────┘
       ↓
  ┌────┴────┐
  ↓          ↓
┌──────┐  ┌──────┐
│Tavily│  │Wiki- │ 并行搜索
│搜索  │  │pedia │
└───┬──┘  └───┬──┘
    └────┬───┘
         ↓
  ┌──────┴──────┐
  │  路由分发     │
  └──────┬──────┘
         ↓
  ┌──────┴──────┐
  ↓              ↓
┌────────┐  ┌────────┐
│专科医生│  │ 人工确认 │ 人机协同
│ Agent  │  └────┬───┘
└───┬────┘       │
    │            ├─ 确认 → 生成方案 → 报告
    └────────────┼─ 重新诊断 → 循环
                 ↓
           选择其他科室
```

### 1.4 技术亮点

| 特性 | 实现方式 |
|------|----------|
| **多智能体协作** | LangGraph StateGraph |
| **并行搜索** | Graph 条件边 + 自动同步 |
| **人机协同** | 条件路由 + 循环支持 |
| **状态管理** | TypedDict + 累积器模式 |
| **外部集成** | LangChain Community Tools |
| **会话持久化** | MemorySaver Checkpointer |

---

## 2. 架构设计原则

### 2.1 SOLID 原则

```
S - Single Responsibility (单一职责)
   └─ 每个 Agent 只负责一个专业领域的诊断

O - Open/Closed (开闭原则)
   └─ 通过添加新节点扩展功能，无需修改现有代码

L - Liskov Substitution (里氏替换)
   └─ 所有医生 Agent 可互相替换

I - Interface Segregation (接口隔离)
   └─ 每个节点只依赖必要的状态字段

D - Dependency Inversion (依赖倒置)
   └─ 依赖抽象的 StateGraph，而非具体实现
```

### 2.2 设计模式应用

```
✅ Strategy Pattern (策略模式)
   └─ 不同科室医生采用不同诊断策略

✅ Chain of Responsibility (责任链模式)
   └─ 分诊 → 搜索 → 诊断 → 确认 → 治疗

✅ State Pattern (状态模式)
   └─ StateGraph 管理系统状态流转

✅ Observer Pattern (观察者模式)
   └─ 诊断历史记录所有 Agent 的输出

✅ Template Method (模板方法模式)
   └─ 所有医生 Agent 遵循相同的诊断流程
```

### 2.3 架构特性

```
🎯 高内聚低耦合
   └─ 每个 Agent 独立实现，通过状态通信

🔄 可扩展性
   └─ 轻松添加新的科室、工具、功能

⚡ 高性能
   └─ 并行搜索，异步处理

🛡️ 可维护性
   └─ 清晰的模块划分，标准化的接口

📊 可观测性
   └─ 完整的诊断历史追踪
```

---

## 3. 系统架构

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        用户交互层                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  命令行   │  │  Web UI  │  │  API    │  │ 移动端   │   │
│  │  输入    │  │  界面    │  │ 接口    │  │ 应用    │   │
│  └─────┬────┘  └─────┬────┘  └─────┬────┘  └─────┬────┘   │
└────────┼─────────────┼─────────────┼─────────────┼─────────┘
         │             │             │             │
         └─────────────┴─────────────┴─────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                     应用服务层 (LangGraph)                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  Agent编排  │  │  状态管理   │  │  路由控制   │         │
│  │  Orchestration│  │  State      │  │  Routing    │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
└─────────┼─────────────────┼─────────────────┼───────────────┘
          │                 │                 │
          ↓                 ↓                 ↓
┌─────────────────────────────────────────────────────────────┐
│                      业务逻辑层 (Agents)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │分诊护士  │  │搜索Agent │  │医生Agent │  │人机协同  │    │
│  │  Triage  │  │  Search  │  │  Doctor  │  │ Human-AI │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                     服务集成层 (Integrations)                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │LLM Service│  │Tavily API│  │Wikipedia │  │ 向量DB   │    │
│  │OpenAI/... │  │  Search  │  │  Loader  │  │Vector DB │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                       数据持久层                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ 会话存储  │  │ 诊断历史  │  │ 知识库   │                  │
│  │Checkpoint│  │  History  │  │Knowledge │                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 分层架构详解

#### 3.2.1 用户交互层

**职责：** 处理用户输入和输出展示

**组件：**
- 命令行接口 (CLI)
- Web 界面 (可扩展)
- API 接口 (可扩展)
- 移动应用 (可扩展)

**接口定义：**
```python
class UserInterface:
    def get_input() -> dict:
        """获取用户输入"""
        pass

    def display_output(result: dict):
        """展示输出结果"""
        pass
```

#### 3.2.2 应用服务层

**职责：** 编排业务逻辑，管理状态流转

**核心组件：**
- **StateGraph**: 工作流编排引擎
- **StateBuilder**: 状态构建器
- **Router**: 路由控制器
- **Checkpointer**: 状态持久化

**架构模式：**
```
StateGraph (编排引擎)
    ├── Nodes (节点)
    │   ├── Triage Agent
    │   ├── Search Agents
    │   ├── Doctor Agents
    │   ├── Human Confirmation
    │   └── Treatment Generator
    ├── Edges (边)
    │   ├── Start Edges
    │   ├── Conditional Edges
    │   └── End Edges
    └── Checkpointer (持久化)
```

#### 3.2.3 业务逻辑层

**职责：** 实现具体的业务逻辑

**Agent 分类：**
```
基础 Agent (Base Agents)
├── Triage Nurse (分诊护士)
├── Search Web (网络搜索)
└── Search Wikipedia (百科搜索)

专科 Agent (Specialist Agents)
├── Internal Medicine Doctor (内科)
├── Surgery Doctor (外科)
├── Dermatology Doctor (皮肤科)
└── General Practitioner (全科)

协同 Agent (Collaboration Agents)
├── Human Confirmation (人工确认)
├── Treatment Planner (治疗方案)
└── Report Formatter (报告生成)
```

#### 3.2.4 服务集成层

**职责：** 集成外部服务

**集成组件：**
```
LLM Services
├── OpenAI (GPT-4)
├── Anthropic (Claude)
└── 其他兼容服务

Search Services
├── Tavily Search (实时搜索)
├── Wikipedia (知识库)
└── 自定义搜索

Data Services
├── Vector Database (向量存储)
├── Knowledge Base (知识库)
└── Cache Layer (缓存)
```

#### 3.2.5 数据持久层

**职责：** 数据存储和检索

**存储类型：**
```
会话存储 (Session Storage)
├── MemorySaver (内存存储)
├── SQLite (本地存储)
└── PostgreSQL (分布式存储)

业务数据 (Business Data)
├── Diagnosis History (诊断历史)
├── User Records (用户记录)
└── Audit Logs (审计日志)
```

---

## 4. 核心组件

### 4.1 状态管理 (State Management)

#### 4.1.1 状态定义

```python
class MedicalConsultationState(TypedDict):
    """系统状态定义"""

    # 用户输入
    patient_name: str           # 患者姓名
    symptoms: str              # 症状描述

    # 分诊信息
    urgency_level: str         # 紧急程度
    department: str            # 科室分类
    current_department: str    # 当前诊断科室

    # 搜索结果 (累积)
    web_search_results: Annotated[list, add]
    wikipedia_results: Annotated[list, add]

    # 诊断信息
    doctor_diagnosis: str      # 当前诊断意见
    diagnosis_history: list    # 诊断历史
    confirmation: str         # 人工确认结果

    # 输出结果
    treatment_plan: str       # 治疗方案
    medical_advice: str       # 最终建议
    medical_history: list     # 医疗历史
```

#### 4.1.2 状态流转

```
Initial State
    ↓
[Triage Nurse] → urgency_level + department
    ↓
[Search Agents] → web_search_results + wikipedia_results
    ↓
[Doctor Agent] → doctor_diagnosis + diagnosis_history + current_department
    ↓
[Human Confirmation] → confirmation
    ↓ (循环或继续)
[Treatment Plan] → treatment_plan
    ↓
[Report Formatter] → medical_advice
    ↓
Final State
```

### 4.2 Agent 组件

#### 4.2.1 Agent 接口

```python
from typing import Protocol

class Agent(Protocol):
    """Agent 接口定义"""

    def __call__(self, state: MedicalConsultationState) -> dict:
        """
        Agent 执行接口

        Args:
            state: 当前状态

        Returns:
            dict: 状态更新
        """
        ...
```

#### 4.2.2 Agent 实现

**基础 Agent 模板：**
```python
def base_agent_template(state: MedicalConsultationState) -> dict:
    """Agent 基础模板"""

    # 1. 提取状态
    input_data = state["field"]

    # 2. 执行逻辑
    result = process(input_data)

    # 3. 返回更新
    return {
        "output_field": result,
        # 可以更新多个字段
    }
```

**具体 Agent 示例：**
```python
def internal_medicine_doctor(state: MedicalConsultationState) -> dict:
    """内科医生 Agent"""

    # 1. 准备上下文
    context = prepare_context(state)

    # 2. 调用 LLM
    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=state["symptoms"])
    ])

    # 3. 记录历史
    history = state.get("diagnosis_history", [])
    history.append({
        "department": "内科",
        "diagnosis": response.content,
        "timestamp": datetime.now().isoformat()
    })

    # 4. 返回更新
    return {
        "doctor_diagnosis": response.content,
        "diagnosis_history": history,
        "current_department": "内科"
    }
```

### 4.3 路由组件

#### 4.3.1 路由类型

**1. 条件路由 (Conditional Routing)**

```python
def route_to_doctor(state: MedicalConsultationState) -> str:
    """根据科室路由到对应医生"""
    department = state["department"]

    route_map = {
        "internal": "internal_medicine_doctor",
        "surgery": "surgery_doctor",
        "dermatology": "dermatology_doctor",
        "general": "general_practitioner"
    }

    return route_map.get(department, "general_practitioner")
```

**2. 循环路由 (Loop Routing)**

```python
def route_after_confirmation(state: MedicalConsultationState) -> str:
    """人工确认后的路由（支持循环）"""

    if state["confirmation"] == "re_diagnose":
        # 回到医生节点（循环）
        return route_to_doctor(state)
    else:
        # 继续下一步
        return "generate_treatment_plan"
```

#### 4.3.2 路由配置

```python
# 添加条件边
builder.add_conditional_edges(
    "source_node",           # 源节点
    routing_function,        # 路由函数
    [                        # 可能的目标节点
        "target_node_1",
        "target_node_2",
        "target_node_3"
    ]
)
```

### 4.4 外部集成组件

#### 4.4.1 LLM 集成

```python
from langchain_openai import ChatOpenAI

# 初始化
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY")
)

# 调用
response = llm.invoke([
    SystemMessage(content="系统提示"),
    HumanMessage(content="用户输入")
])
```

#### 4.4.2 搜索工具集成

**Tavily 搜索：**
```python
from langchain_community.tools.tavily_search import TavilySearchResults

tavily_search = TavilySearchResults(
    max_results=3,
    search_depth="advanced",
    include_answer=True
)

results = tavily_search.invoke(search_query)
```

**Wikipedia 集成：**
```python
from langchain_community.document_loaders import WikipediaLoader

loader = WikipediaLoader(
    query="搜索关键词",
    load_max_docs=2,
    lang="zh"
)

docs = loader.load()
```

---

## 5. 数据流设计

### 5.1 数据流图

```
┌─────────┐
│  用户   │ input: patient_name, symptoms
└────┬────┘
     │
     ↓
┌─────────────┐
│  StateGraph │ state: { ... }
└──────┬──────┘
       │
       ├────────────────────────────────────┐
       │                                    │
       ↓                                    ↓
┌─────────────┐                    ┌─────────────┐
│triage_nurse │                    │  Checkpoint │
└──────┬──────┘                    │  (Memory)   │
       │                            └──────┬──────┘
       │                                   │
       ↓                                   │
  state += {                               │
    urgency_level,                        │
    department                            │
  }                                       │
       │                                   │
       ↓                                   │
┌──────┴──────────┐                       │
│  并行执行       │                       │
│ ┌──┴──┐  ┌───┴──┐│                       │
│ │Web  │  │Wiki  ││                       │
│ │Search│  │Search││                       │
│ └──┬──┘  └───┬──┘│                       │
│    │        │   │                       │
│    └────────┘   │                       │
│       ↓         │                       │
│  state += {     │                       │
│    search_results                       │
│  }             │                       │
└────────────────┘                       │
       │                                 │
       ↓                                 │
┌─────────────┐                         │
│ route_to_    │                         │
│   doctor     │                         │
└──────┬──────┘                         │
       │                                 │
       ↓                                 │
┌─────────────┐                         │
│ doctor_agent │                         │
└──────┬──────┘                         │
       │                                 │
       ↓                                 │
  state += {                             │
    doctor_diagnosis,                     │
    diagnosis_history,                   │
    current_department                    │
  }                                       │
       │                                 │
       ↓                                 │
┌─────────────┐                         │
│   human_     │                         │
│confirmation │                         │
└──────┬──────┘                         │
       │                                 │
       ├──────────────┐                 │
       │              │                 │
       ↓              ↓                 │
  confirmed       re_diagnose           │
       │              │                 │
       │              └─────────────────→│
       │                                │
       ↓                                │
┌─────────────┐                         │
│ generate_   │                         │
│treatment_   │                         │
│   plan      │                         │
└──────┬──────┘                         │
       │                                 │
       ↓                                 │
┌─────────────┐                         │
│ format_      │                         │
│ medical_     │                         │
│  advice      │                         │
└──────┬──────┘                         │
       │                                 │
       ↓                                 │
┌─────────────┐                         │
│   Output    │                         │
└─────────────┘                         │
       │                                 │
       └─────────────────────────────────┘
                    (会话持久化)
```

### 5.2 数据变换

#### 5.2.1 状态累积模式

```python
# 使用 Annotated[list, add] 实现累积
from typing import Annotated
from operator import add

class State(TypedDict):
    # 新值会累加到旧值
    web_search_results: Annotated[list, add]
    wikipedia_results: Annotated[list, add]
```

**累积过程：**
```
初始状态: web_search_results = []

执行 search_web:
  return {"web_search_results": [result1, result2]}
  → web_search_results = [result1, result2]

执行 search_wikipedia:
  return {"wikipedia_results": [result3, result4]}
  → web_search_results = [result1, result2, result3, result4]
```

#### 5.2.2 历史记录模式

```python
# 手动管理历史列表
diagnosis_history = state.get("diagnosis_history", [])
diagnosis_history.append({
    "department": "内科",
    "diagnosis": "...",
    "timestamp": "..."
})

return {
    "diagnosis_history": diagnosis_history
}
```

### 5.3 数据验证

```python
from pydantic import BaseModel, validator

class PatientInput(BaseModel):
    """用户输入验证"""
    patient_name: str
    symptoms: str

    @validator('patient_name')
    def name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('患者姓名不能为空')
        return v.strip()

    @validator('symptoms')
    def symptoms_not_empty(cls, v):
        if not v or len(v.strip()) < 5:
            raise ValueError('症状描述至少5个字符')
        return v.strip()
```

---

## 6. 状态管理

### 6.1 状态结构

```python
{
    # 输入字段 (Input Fields)
    "patient_name": "张三",
    "symptoms": "发烧、咳嗽",

    # 中间状态 (Intermediate State)
    "urgency_level": "🟡 中",
    "department": "internal",
    "current_department": "内科",

    # 累积字段 (Accumulated Fields)
    "web_search_results": [result1, result2, ...],
    "wikipedia_results": [wiki1, wiki2, ...],
    "diagnosis_history": [
        {"department": "内科", "diagnosis": "...", "timestamp": "..."},
        {"department": "全科", "diagnosis": "...", "timestamp": "..."}
    ],

    # 控制字段 (Control Fields)
    "confirmation": "confirmed",  # or "re_diagnose"

    # 输出字段 (Output Fields)
    "doctor_diagnosis": "...",
    "treatment_plan": "...",
    "medical_advice": "..."
}
```

### 6.2 状态生命周期

```
1. 初始化 (Initialization)
   └─> initial_state = {...}

2. 分诊阶段 (Triage)
   └─> state += {urgency_level, department}

3. 搜索阶段 (Search)
   └─> state += {web_search_results, wikipedia_results}

4. 诊断阶段 (Diagnosis)
   └─> state += {doctor_diagnosis, diagnosis_history, current_department}

5. 确认阶段 (Confirmation)
   └─> state += {confirmation}
   └─> [如重新诊断] 回到步骤4

6. 生成阶段 (Generation)
   └─> state += {treatment_plan, medical_advice}

7. 完成 (Completion)
   └─> final_state
```

### 6.3 状态持久化

```python
from langgraph.checkpoint.memory import MemorySaver

# 创建检查点
memory = MemorySaver()

# 编译图时启用
graph = builder.compile(checkpointer=memory)

# 使用检查点
config = {"configurable": {"thread_id": "patient_001"}}
result = graph.invoke(initial_state, config)
```

**检查点存储位置：**
- 内存存储 (MemorySaver)
- SQLite (SqliteSaver)
- PostgreSQL (PostgresSaver)

---

## 7. 路由策略

### 7.1 路由类型

```
1. 直接路由 (Direct Routing)
   builder.add_edge(node_a, node_b)
   └─> node_a → node_b (无条件)

2. 条件路由 (Conditional Routing)
   builder.add_conditional_edges(
       node_a,
       routing_function,
       [node_b, node_c, node_d]
   )
   └─> 根据函数返回值选择目标

3. 并行路由 (Parallel Routing)
   builder.add_edge(start, node_a)
   builder.add_edge(start, node_b)
   └─> start → {node_a, node_b} (同时执行)

4. 汇聚路由 (Converge Routing)
   builder.add_edge(node_a, converge)
   builder.add_edge(node_b, converge)
   └─> {node_a, node_b} → converge (等待全部完成)

5. 循环路由 (Loop Routing)
   builder.add_conditional_edges(
       node_a,
       lambda s: node_b if condition else node_c,
       [node_b, node_c]
   )
   └─> node_a → node_b → node_a (循环)
```

### 7.2 路由函数设计

**简单路由：**
```python
def simple_router(state: State) -> str:
    """简单路由：根据状态值选择"""
    if state["value"] > 10:
        return "node_a"
    else:
        return "node_b"
```

**复杂路由：**
```python
def complex_router(state: State) -> str:
    """复杂路由：多条件判断"""

    # 条件1：检查状态
    if state.get("error"):
        return "error_handler"

    # 条件2：检查权限
    if not state.get("authenticated"):
        return "login"

    # 条件3：业务逻辑
    if state["type"] == "urgent":
        return "priority_handler"
    else:
        return "normal_handler"
```

**循环路由：**
```python
def loop_router(state: State) -> str:
    """循环路由：支持重新执行"""
    if state.get("retry_count", 0) < 3:
        return "retry_node"
    else:
        return "final_node"
```

### 7.3 路由配置示例

```python
# 本系统的路由配置

# 1. 并行搜索路由
builder.add_edge("triage_nurse", "search_web")
builder.add_edge("triage_nurse", "search_wikipedia")

# 2. 条件路由到医生
builder.add_conditional_edges(
    "search_web",
    route_to_doctor,
    ["internal_medicine_doctor", "surgery_doctor",
     "dermatology_doctor", "general_practitioner"]
)

# 3. 统一路由到人工确认
builder.add_edge("internal_medicine_doctor", "human_confirmation")
builder.add_edge("surgery_doctor", "human_confirmation")
builder.add_edge("dermatology_doctor", "human_confirmation")
builder.add_edge("general_practitioner", "human_confirmation")

# 4. 循环路由（支持重新诊断）
builder.add_conditional_edges(
    "human_confirmation",
    route_after_confirmation,
    ["internal_medicine_doctor", "surgery_doctor",
     "dermatology_doctor", "general_practitioner",
     "generate_treatment_plan"]
)
```

---

## 8. 技术栈

### 8.1 核心技术栈

```
编程语言: Python 3.10+

AI/ML 框架:
  ├─ LangChain 0.3+        (LLM 编排框架)
  ├─ LangGraph 0.2+       (工作流编排)
  └─ OpenAI API           (大语言模型)

数据处理:
  ├─ Pydantic             (数据验证)
  └─ TypedDict            (类型定义)

外部集成:
  ├─ Tavily Python        (搜索 API)
  ├─ Wikipedia API        (知识库)
  └─ Requests             (HTTP 客户端)

存储:
  ├─ SQLite               (本地存储)
  └─ PostgreSQL           (可选，生产环境)
```

### 8.2 开发工具

```
开发环境:
  ├─ Python 3.10+
  ├─ pip / poetry         (包管理)
  └─ venv / conda         (虚拟环境)

代码质量:
  ├─ mypy                 (类型检查)
  ├─ black                (代码格式化)
  ├─ pylint               (代码检查)
  └─ pytest               (单元测试)

文档工具:
  ├─ Sphinx               (文档生成)
  └─ MkDocs               (文档网站)
```

### 8.3 依赖管理

```txt
# requirements-medical-tools.txt

# LangChain 核心
langchain>=0.3.0
langchain-openai>=0.2.0
langchain-community>=0.3.0
langgraph>=0.2.0

# 外部服务
tavily-python>=0.5.0

# 数据验证
pydantic>=2.0.0

# 环境管理
python-dotenv>=1.0.0
```

---

## 9. 部署架构

### 9.1 本地部署

```
┌─────────────────────────────┐
│       本地机器               │
│  ┌─────────────────────┐    │
│  │  Python 应用        │    │
│  │  (LangGraph)        │    │
│  └──────────┬──────────┘    │
│             │               │
│  ┌──────────▼──────────┐    │
│  │  MemorySaver        │    │
│  │  (内存存储)         │    │
│  └─────────────────────┘    │
└─────────────────────────────┘
         │
         ↓
    [外部 API]
  ┌────────────────┐
  │ OpenAI API     │
  │ Tavily API     │
  │ Wikipedia API  │
  └────────────────┘
```

### 9.2 生产部署

```
                        ┌─────────────────┐
                        │   负载均衡器    │
                        │   (Nginx/ALB)   │
                        └────────┬────────┘
                                 │
                ┌────────────────┴────────────────┐
                │                                  │
        ┌───────▼────────┐              ┌───────▼────────┐
        │   应用实例 1    │              │   应用实例 2    │
        │  (LangGraph)    │              │  (LangGraph)    │
        └───────┬────────┘              └───────┬────────┘
                │                                  │
                └────────────────┬─────────────────┘
                                 │
                        ┌────────▼────────┐
                        │  PostgreSQL      │
                        │  (会话存储)       │
                        └─────────────────┘

                        [外部 API 集成]
  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
  │  OpenAI API  │  │ Tavily API   │  │ Wikipedia API │
  └──────────────┘  └──────────────┘  └──────────────┘
```

### 9.3 容器化部署

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements-medical-tools.txt .
RUN pip install --no-cache-dir -r requirements-medical-tools.txt

COPY . .

ENV OPENAI_API_KEY=""
ENV TAVILY_API_KEY=""

CMD ["python", "run_medical_system_with_tools.py"]
```

**Docker Compose:**
```yaml
version: '3.8'

services:
  medical-assistant:
    build: .
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - TAVILY_API_KEY=${TAVILY_API_KEY}
    ports:
      - "8000:8000"
    depends_on:
      - postgres

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=medical
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### 9.4 Kubernetes 部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: medical-assistant
spec:
  replicas: 3
  selector:
    matchLabels:
      app: medical-assistant
  template:
    metadata:
      labels:
        app: medical-assistant
    spec:
      containers:
      - name: app
        image: medical-assistant:latest
        ports:
        - containerPort: 8000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: openai
        - name: TAVILY_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: tavily
---
apiVersion: v1
kind: Service
metadata:
  name: medical-assistant-service
spec:
  selector:
    app: medical-assistant
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

---

## 10. 扩展性设计

### 10.1 水平扩展

**新墢单个 Agent：**
```python
# 1. 定义新 Agent
def new_specialist_doctor(state: MedicalConsultationState) -> dict:
    """新的专科医生"""
    # 实现逻辑
    pass

# 2. 添加到图
builder.add_node("new_specialist", new_specialist_doctor)

# 3. 配置路由
builder.add_edge("triage_nurse", "new_specialist")
```

**新增工作流分支：**
```python
# 1. 定义新分支的节点
builder.add_node("new_step_1", func1)
builder.add_node("new_step_2", func2)

# 2. 连接到现有流程
builder.add_conditional_edges(
    "existing_node",
    lambda s: "new_step_1" if condition else "original_step",
    ["new_step_1", "original_step"]
)
```

### 10.2 垂直扩展

**性能优化：**
```python
# 1. 并行处理
from concurrent.futures import ThreadPoolExecutor

async def parallel_search(queries):
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = executor.map(search, queries)
    return list(results)

# 2. 缓存机制
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_llm_call(prompt):
    return llm.invoke(prompt)
```

### 10.3 模块化扩展

**插件系统设计：**
```python
class AgentPlugin:
    """Agent 插件基类"""

    def get_name(self) -> str:
        """返回 Agent 名称"""
        pass

    def execute(self, state: dict) -> dict:
        """执行逻辑"""
        pass

    def get_routes(self) -> list:
        """返回路由配置"""
        pass

# 插件注册
class AgentRegistry:
    def __init__(self):
        self.plugins = {}

    def register(self, plugin: AgentPlugin):
        self.plugins[plugin.get_name()] = plugin

    def setup_graph(self, builder):
        for plugin in self.plugins.values():
            builder.add_node(plugin.get_name(), plugin.execute)
```

### 10.4 配置驱动

**配置文件设计：**
```yaml
# config.yaml
agents:
  triage_nurse:
    enabled: true
    priority: 1

  internal_medicine_doctor:
    enabled: true
    model: gpt-4
    temperature: 0

  surgery_doctor:
    enabled: true
    model: gpt-4
    temperature: 0

routing:
  default_doctor: general_practitioner
  fallback_enabled: true

integrations:
  tavily:
    enabled: true
    max_results: 3

  wikipedia:
    enabled: true
    lang: zh
```

---

## 11. 安全性考虑

### 11.1 API 密钥管理

```python
# 1. 环境变量（推荐）
import os
api_key = os.getenv("OPENAI_API_KEY")

# 2. 密钥管理服务
from aws_secretsmanager import get_secret_value

secret = get_secret_value("openai/api_key")
api_key = secret["api_key"]

# 3. 密钥轮换
class KeyManager:
    def __init__(self):
        self.keys = []
        self.current_index = 0

    def get_key(self):
        return self.keys[self.current_index]

    def rotate_key(self):
        self.current_index = (self.current_index + 1) % len(self.keys)
```

### 11.2 数据隐私

**敏感数据处理：**
```python
# 1. 数据脱敏
def mask_patient_data(data: dict) -> dict:
    """脱敏处理"""
    masked = data.copy()
    if "patient_name" in masked:
        # 只保留姓氏
        masked["patient_name"] = masked["patient_name"][0] + "**"
    return masked

# 2. 加密存储
from cryptography.fernet import Fernet

def encrypt_data(data: str, key: bytes) -> str:
    f = Fernet(key)
    return f.encrypt(data.encode()).decode()

# 3. 访问控制
def check_permission(user: str, resource: str) -> bool:
    """检查访问权限"""
    permissions = {
        "admin": ["read", "write", "delete"],
        "user": ["read"]
    }
    return resource in permissions.get(user, [])
```

### 11.3 输入验证

```python
from pydantic import BaseModel, validator

class MedicalInput(BaseModel):
    """医疗输入验证"""

    symptoms: str

    @validator('symptoms')
    def validate_symptoms(cls, v):
        # 长度验证
        if len(v) < 5:
            raise ValueError('症状描述太短')

        # 内容验证
        if not v.strip():
            raise ValueError('症状不能为空')

        # 安全验证（防注入）
        dangerous = [
            'DROP TABLE', 'DELETE FROM',
            '<script>', 'javascript:'
        ]
        v_lower = v.lower()
        if any(d in v_lower for d in dangerous):
            raise ValueError('包含非法字符')

        return v
```

### 11.4 审计日志

```python
import logging
from datetime import datetime

class AuditLogger:
    def __init__(self):
        self.logger = logging.getLogger("audit")
        handler = logging.FileHandler("audit.log")
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(handler)

    def log_diagnosis(self, patient_id: str, doctor: str, diagnosis: str):
        """记录诊断日志"""
        self.logger.info({
            "event": "diagnosis",
            "patient_id": patient_id,
            "doctor": doctor,
            "diagnosis": diagnosis,
            "timestamp": datetime.now().isoformat()
        })

    def log_access(self, user: str, resource: str):
        """记录访问日志"""
        self.logger.info({
            "event": "access",
            "user": user,
            "resource": resource,
            "timestamp": datetime.now().isoformat()
        })
```

---

## 12. 性能优化

### 12.1 并行处理

```python
import asyncio

async def parallel_search(queries: list):
    """并行搜索"""
    tasks = [
        tavily_search.invoke(q)
        for q in queries
    ]
    results = await asyncio.gather(*tasks)
    return results
```

### 12.2 缓存策略

```python
from functools import lru_cache
from datetime import timedelta

class CacheConfig:
    """缓存配置"""
    LLM_CACHE_SIZE = 100
    LLM_CACHE_TTL = timedelta(hours=1)
    SEARCH_CACHE_SIZE = 500
    SEARCH_CACHE_TTL = timedelta(minutes=30)

@lru_cache(maxsize=CacheConfig.LLM_CACHE_SIZE)
def cached_llm_call(prompt: str):
    """缓存 LLM 调用"""
    return llm.invoke(prompt)
```

### 12.3 批处理

```python
def batch_diagnose(patients: list) -> list:
    """批量诊断"""
    results = []

    for i in range(0, len(patients), 10):
        batch = patients[i:i+10]

        # 并行处理批次
        with ThreadPoolExecutor() as executor:
            batch_results = executor.map(diagnose, batch)
            results.extend(batch_results)

    return results
```

### 12.4 数据库优化

```python
# 索引优化
CREATE INDEX idx_diagnosis_timestamp
ON diagnosis_history(timestamp);

# 分区表
CREATE TABLE diagnosis_2025 PARTITION OF diagnosis
FOR VALUES FROM '2025-01-01' TO '2026-01-01';

# 连接池
from psycopg2 import pool
connection_pool = pool.SimpleConnectionPool(
    minconn=5,
    maxconn=20,
    host="localhost",
    database="medical"
)
```

---

## 13. 监控与日志

### 13.1 应用监控

```python
from prometheus_client import Counter, Histogram, Gauge

# 定义指标
diagnosis_counter = Counter(
    'diagnoses_total',
    'Total diagnoses',
    ['department', 'urgency_level']
)

diagnosis_duration = Histogram(
    'diagnosis_duration_seconds',
    'Diagnosis duration',
    ['department']
)

active_sessions = Gauge(
    'active_sessions',
    'Active consultation sessions'
)

# 使用指标
@diagnosis_duration.labels(department='internal').time()
def internal_medicine_doctor(state):
    diagnosis_counter.labels(
        department='internal',
        urgency_level=state['urgency_level']
    ).inc()

    # 诊断逻辑
    pass
```

### 13.2 日志系统

```python
import logging
from logging.handlers import RotatingFileHandler

# 配置日志
logger = logging.getLogger("medical_assistant")
logger.setLevel(logging.INFO)

# 文件处理器（自动轮转）
file_handler = RotatingFileHandler(
    "app.log",
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
))

# 控制台处理器
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter(
    '%(levelname)s - %(message)s'
))

logger.addHandler(file_handler)
logger.addHandler(console_handler)

# 使用日志
logger.info("System started")
logger.error("Search failed", exc_info=True)
```

### 13.3 错误追踪

```python
import sentry_sdk
from sentry_sdk.integrations.logging import LoggingIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[
        LoggingIntegration(
            level=logging.INFO,
            event_level=logging.ERROR
        )
    ]
)

# 自动捕获异常
try:
    result = risky_operation()
except Exception as e:
    logger.exception("Operation failed")
    # Sentry 自动上报
```

### 13.4 健康检查

```python
from fastapi import FastAPI
from typing import Dict

app = FastAPI()

@app.get("/health")
async def health_check() -> Dict:
    """健康检查端点"""
    checks = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {}
    }

    # 检查 OpenAI
    try:
        llm.invoke("test")
        checks["services"]["openai"] = "ok"
    except Exception as e:
        checks["services"]["openai"] = f"error: {str(e)}"
        checks["status"] = "degraded"

    # 检查数据库
    try:
        db.execute("SELECT 1")
        checks["services"]["database"] = "ok"
    except Exception as e:
        checks["services"]["database"] = f"error: {str(e)}"
        checks["status"] = "degraded"

    return checks
```

---

## 14. 未来演进

### 14.1 短期规划 (3个月)

```
Q1: 功能增强
├── 支持语音输入/输出
├── 添加图片识别（皮肤科）
├── 集成更多医疗数据源
└── 优化诊断准确率

Q2: 用户体验
├── Web UI 开发
├── 移动端适配
├── 多语言支持
└── 个性化推荐

Q3: 性能优化
├── 引入向量数据库
├── 实现智能缓存
├── API 性能优化
└── 成本优化
```

### 14.2 中期规划 (6-12个月)

```
企业级功能
├── 多租户支持
├── 权限管理系统
├── 审计和合规
└── SLA 保证

智能化升级
├── 引入医疗知识图谱
├── 实现深度学习模型
├── 支持多模态诊断
└── 自动化学习系统

生态建设
├── 开放 API 平台
├── 插件市场
├── 第三方集成
└── 开发者社区
```

### 14.3 长期愿景 (1-3年)

```
AI 医疗生态
├── 医院信息管理系统集成
├── 智能诊断辅助系统
├── 个性化健康管理
└── 远程医疗平台

技术创新
├── 边缘计算部署
├── 联邦学习应用
├── 区块链存证
└── 量子计算探索

行业应用
├── 家庭医生助手
├── 健康监测预警
├── 慢病管理系统
└── 医学教育培训
```

### 14.4 技术债务管理

```
代码质量
├── 单元测试覆盖 > 80%
├── 集成测试完善
├── 代码审查规范
└── 文档完整更新

架构优化
├── 微服务化改造
├── 事件驱动架构
├── 领域驱动设计
└── 云原生转型

团队成长
├── 技术分享机制
├── 代码规范建设
├── 最佳实践沉淀
└─ 持续集成/部署
```

---

## 附录

### A. 术语表

| 术语 | 说明 |
|------|------|
| **Agent** | 智能体，能独立完成特定任务的软件模块 |
| **LangGraph** | LangChain 的图形化工作流编排库 |
| **StateGraph** | LangGraph 中的状态图，用于管理工作流 |
| **Checkpoint** | 检查点，用于保存和恢复状态 |
| **Tavily** | AI 搜索引擎，专门优化用于大语言模型 |
| **RAG** | Retrieval Augmented Generation，检索增强生成 |
| **Human-in-the-loop** | 人机协同，人工参与 AI 决策过程 |

### B. 参考资料

```
官方文档
├─ LangChain: https://python.langchain.com/
├─ LangGraph: https://langchain-ai.github.io/langgraph/
├─ OpenAI API: https://platform.openai.com/docs/
└─ Tavily: https://developer.tavily.com/

技术文章
├─ Multi-Agent Systems: A Survey
├─ Human-AI Collaboration: Best Practices
├─ Medical AI: Applications and Challenges
└─ Graph-based Workflow Orchestration

开源项目
├─ LangChain Templates
├─ Agent Prototypes
└─ Medical AI Systems
```

### C. 联系方式

```
项目维护: AI 系统架构师
技术支持: support@example.com
文档反馈: docs@example.com
问题反馈: https://github.com/example/issues
```

---

**文档版本**: v2.0
**最后更新**: 2025-01-05
**下次审查**: 2025-04-05
