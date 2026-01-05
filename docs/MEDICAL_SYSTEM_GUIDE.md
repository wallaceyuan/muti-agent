# 智能诊疗助手 - 使用指南

## 📋 系统概述

这是一个基于 LangGraph 的多智能体医疗咨询系统，模拟真实的医院诊疗流程。

### 智能体角色

```
患者 → 分诊护士 → 专科医生 → 治疗方案 → 健康建议
         ↓
    [评估紧急程度]
    [判断科室]
```

| 角色 | 职责 | 场景示例 |
|------|------|----------|
| **分诊护士** | 初步评估病情紧急程度，判断科室 | "发烧38度" → 内科；"手臂割伤" → 外科 |
| **内科医生** | 处理呼吸、消化、循环系统疾病 | 感冒、发烧、胃痛、头痛 |
| **外科医生** | 处理创伤、骨折、疼痛等 | 外伤、骨折、扭伤、割伤 |
| **皮肤科医生** | 处理皮肤相关问题 | 皮疹、湿疹、过敏、瘙痒 |
| **全科医生** | 处理综合性或不确定问题 | 全身乏力、复杂症状 |

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install langgraph langchain-openai langchain-core
```

### 2. 设置 API Key

```bash
export OPENAI_API_KEY="your-api-key-here"
```

### 3. 运行系统

```bash
cd /Users/dfl/Documents/learn/Muti-Agent/02-agent-multi-role
python 02-medical-diagnosis-system.py
```

---

## 💡 工作流程详解

### 示例 1：感冒症状

```
输入：张三，发烧、咳嗽、头痛，体温38.5度

执行流程：
🏥 [分诊护士] 评估...
   ✓ 紧急程度: 🟡 中 - 建议尽快就医
   ✓ 科室分类: internal
🔀 [路由器] 转诊到 internal 科
🩺 [内科医生] 分析内科症状...
📋 [治疗方案] 制定个性化方案...
✨ [医疗建议] 生成最终健康指导...

输出：完整的医疗建议报告
```

### 示例 2：外伤

```
输入：李四，手臂5厘米长的割伤，出血较多

执行流程：
🏥 [分诊护士] 评估...
   ✓ 紧急程度: 🔴 高 - 建议立即就医
   ✓ 科室分类: surgery
🔀 [路由器] 转诊到 surgery 科
🔧 [外科医生] 评估外科问题...
📋 [治疗方案] 制定个性化方案...
✨ [医疗建议] 生成最终健康指导...

输出：强调立即就医的紧急建议
```

---

## 📊 代码结构分析

### 1. 状态管理（第 22-31 行）

```python
class MedicalConsultationState(TypedDict):
    patient_name: str          # 患者姓名
    symptoms: str              # 症状描述
    urgency_level: str         # 紧急程度
    department: str            # 科室分类
    doctor_diagnosis: str      # 医生诊断
    treatment_plan: str        # 治疗方案
    medical_advice: str        # 最终建议
    medical_history: list      # 病历记录
```

**理解要点**：
- 状态是智能体之间传递数据的"容器"
- 每个节点函数接收完整状态，返回需要更新的字段
- LangGraph 会自动合并返回的字典到状态中

### 2. 节点函数（第 40-200 行）

每个智能体都是一个节点函数：

```python
def triage_nurse(state: MedicalConsultationState) -> dict:
    """
    1. 接收当前状态
    2. 执行业务逻辑
    3. 返回需要更新的状态字段
    """
    # 业务逻辑...

    return {
        "urgency_level": urgency_level,
        "department": department
    }
```

**理解要点**：
- 节点函数必须是纯函数（相同输入产生相同输出）
- 返回的字典只包含需要更新的字段
- 可以调用 LLM、API、数据库等

### 3. 路由函数（第 277-291 行）

```python
def route_to_doctor(state) -> Literal["doctor1", "doctor2", ...]:
    """
    根据状态中的某个字段，决定下一个节点
    """
    department = state["department"]

    if department == "internal":
        return "internal_medicine_doctor"
    elif department == "surgery":
        return "surgery_doctor"
    # ...
```

**理解要点**：
- 路由函数控制流程的分支
- 返回值必须是下一个节点的名称（字符串）
- 使用 `Literal` 类型注解帮助 IDE 提示

### 4. 图构建（第 294-330 行）

```python
builder = StateGraph(MedicalConsultationState)

# 添加节点
builder.add_node("triage_nurse", triage_nurse)
builder.add_node("internal_medicine_doctor", internal_medicine_doctor)
# ...

# 添加边
builder.add_edge(START, "triage_nurse")
builder.add_conditional_edges(
    "triage_nurse",
    route_to_doctor,
    ["doctor1", "doctor2", ...]
)

# 编译
graph = builder.compile(checkpointer=memory)
```

**理解要点**：
- `add_edge`：无条件边，始终从 A 到 B
- `add_conditional_edges`：条件边，根据路由函数决定
- `checkpointer`：启用状态持久化

---

## 🎯 进阶练习

### 练习 1：添加新科室

添加一个"儿科医生"，处理儿童相关问题：

```python
def pediatric_doctor(state: MedicalConsultationState) -> dict:
    print("👶 [儿科医生] 评估儿童健康...")

    response = llm.invoke([
        SystemMessage(content="你是一位儿科专家..."),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}

# 在 route_to_doctor 中添加路由
def route_to_doctor(state):
    department = state["department"]
    if department == "pediatrics":
        return "pediatric_doctor"
    # ...

# 在 build_medical_consultation_graph 中添加节点
builder.add_node("pediatric_doctor", pediatric_doctor)
```

### 练习 2：添加医疗工具

集成真实的医疗知识库（如 MCP 服务器）：

```python
# 假设有一个医疗知识库工具
from langchain.tools import Tool

def search_medical_database(symptoms: str) -> str:
    """搜索医疗知识库"""
    # 调用真实的医疗 API 或数据库
    return "搜索结果..."

def triage_nurse(state):
    # 使用工具增强判断
    medical_info = search_medical_database(state['symptoms'])

    response = llm.invoke([
        SystemMessage(content=f"你是分诊护士。参考医疗知识：{medical_info}"),
        HumanMessage(content=state['symptoms'])
    ])
    # ...
```

### 练习 3：添加人机协同

在医生诊断后添加中断点，让人类医生可以审核：

```python
def human_doctor_review(state):
    """人机协同节点：等待真实医生审核"""
    pass  # 这里会中断，等待人类输入

# 在图中添加中断
builder.add_edge("internal_medicine_doctor", "human_doctor_review")

# 编译时设置中断点
graph = builder.compile(
    interrupt_before=["human_doctor_review"],
    checkpointer=memory
)
```

---

## 🛠️ 自定义和扩展

### 修改症状分类逻辑

当前使用简单的关键词匹配，您可以：

1. **使用 LLM 分类**（更智能）

```python
def triage_nurse(state):
    symptoms = state["symptoms"]

    # 使用 LLM 进行分类
    classification = llm.invoke([
        SystemMessage(content="""分析症状，判断：
1. 紧急程度（高/中/低）
2. 建议科室（internal/surgery/dermatology/general）

返回格式：紧急程度|科室"""),
        HumanMessage(content=symptoms)
    ])

    urgency, department = classification.content.split("|")
    # ...
```

2. **添加机器学习模型**（更专业）

```python
from transformers import pipeline

classifier = pipeline("text-classification", model="medical-model")

def triage_nurse(state):
    prediction = classifier(state["symptoms"])
    department = prediction[0]["label"]
    # ...
```

### 添加记忆功能

利用 LangGraph 的 checkpointer 保存患者病历：

```python
# 查询患者历史病历
config = {"configurable": {"thread_id": "patient_123"}}
current_state = graph.get_state(config)

# 访问历史记录
medical_history = current_state.values.get("medical_history", [])

# 在诊断时考虑历史
def internal_medicine_doctor(state):
    history = "\n".join(state.get("medical_history", []))
    context = f"病史：{history}\n当前症状：{state['symptoms']}"

    response = llm.invoke([
        SystemMessage(content="你是医生，参考患者病史..."),
        HumanMessage(content=context)
    ])
    # ...
```

---

## 📚 学习重点

### ✅ 您已经学会：

1. **状态定义**：使用 TypedDict 管理数据流
2. **节点函数**：编写智能体的业务逻辑
3. **条件路由**：根据状态动态分支
4. **图构建**：使用 StateGraph 组装工作流
5. **持久化**：使用 MemorySaver 保存状态

### 🎯 下一步学习：

1. **工具集成**：连接外部 API 和数据库
2. **并行执行**：多个智能体同时工作
3. **流式输出**：实时返回中间结果
4. **错误处理**：重试和降级策略
5. **部署服务**：将智能体部署为 Web 服务

---

## ⚠️ 重要声明

**本系统仅供学习和演示用途！**

- ❌ 不能替代专业医生的诊断和治疗
- ❌ 不具备真实的医疗资质
- ❌ 所有的建议都是模拟生成的
- ✅ 仅用于理解多智能体系统的架构
- ✅ 实际应用需要专业医疗数据支持

---

## 🤝 需要帮助？

如果您想：
- 添加更多智能体角色
- 集成真实的医疗工具
- 实现更复杂的路由逻辑
- 部署为 Web 服务

**随时告诉我，我会提供详细的实现方案！** 🚀
