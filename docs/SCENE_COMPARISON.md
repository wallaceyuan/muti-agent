# 多智能体系统 - 场景改造指南

## 🔄 核心模式：分诊 → 路由 → 专家 → 整合

无论是客服、医疗、教育还是金融，多智能体系统都遵循相同的模式：

```
用户输入 → 第一级智能体（识别/分类）→ 路由器 → 第二级智能体（专业处理）→ 整合输出
```

---

## 📊 三种场景对比

### 场景 1：智能客服系统

```python
# 状态
class CustomerServiceState(TypedDict):
    question: str          # 用户问题
    category: str          # 问题类型（价格/技术/服务）
    expert_response: str   # 专家回复
    final_answer: str      # 最终答案

# 智能体
接待员 → 分类问题（价格/技术/服务）
    ↓
路由器 → 根据分类转发专家
    ↓
专家 → 定价专家 / 技术专家 / 服务专家
    ↓
响应生成器 → 整合专家回复
```

**关键词识别**：
- 价格 → pricing_expert
- 技术/bug → technical_expert
- 退款/服务 → service_expert

---

### 场景 2：智能诊疗系统（您当前学习的）

```python
# 状态
class MedicalConsultationState(TypedDict):
    symptoms: str              # 症状描述
    urgency_level: str         # 紧急程度
    department: str            # 科室分类
    doctor_diagnosis: str      # 医生诊断
    medical_advice: str        # 医疗建议

# 智能体
分诊护士 → 评估紧急程度 + 判断科室
    ↓
路由器 → 根据科室转诊
    ↓
专科医生 → 内科 / 外科 / 皮肤科 / 全科
    ↓
建议生成器 → 整合诊断和建议
```

**关键词识别**：
- 发烧/咳嗽/胃痛 → internal_medicine_doctor
- 骨折/外伤/割伤 → surgery_doctor
- 皮疹/湿疹/瘙痒 → dermatology_doctor

---

### 场景 3：教育辅导系统（可以尝试）

```python
# 状态
class EducationState(TypedDict):
    question: str          # 学生问题
    subject: str           # 学科分类（数学/英语/科学）
    difficulty: str        # 难度等级
    teacher_response: str  # 老师解答
    study_plan: str        # 学习计划

# 智能体
学业顾问 → 识别学科 + 评估难度
    ↓
路由器 → 分配专业老师
    ↓
专业教师 → 数学老师 / 英语老师 / 科学老师
    ↓
学习规划师 → 生成学习计划 + 练习题推荐
```

**关键词识别**：
- 方程/函数/几何 → math_teacher
- 语法/阅读/写作 → english_teacher
- 物理/化学/生物 → science_teacher

---

## 🛠️ 通用改造模板

### 步骤 1：定义状态

```python
from typing import TypedDict

class YourSystemState(TypedDict):
    """根据您的场景定义状态字段"""
    user_input: str          # 用户输入
    category: str            # 分类结果
    expert_response: str     # 专家处理结果
    final_output: str        # 最终输出
```

### 步骤 2：创建第一级智能体（分类器）

```python
def classifier_agent(state: YourSystemState) -> dict:
    """识别用户需求，进行分类"""
    print(f"🤖 [分类器] 正在分析...")

    user_input = state["user_input"].lower()

    # 根据关键词分类
    if any(word in user_input for word in ["关键词1", "关键词2"]):
        category = "category_a"
    elif any(word in user_input for word in ["关键词3", "关键词4"]):
        category = "category_b"
    else:
        category = "general"

    print(f"   ✓ 分类结果: {category}")
    return {"category": category}
```

### 步骤 3：创建专业智能体（专家）

```python
def expert_a(state: YourSystemState) -> dict:
    """处理 A 类问题的专家"""
    print(f"👨‍🔬 [专家A] 正在处理...")

    response = llm.invoke([
        SystemMessage(content="你是处理 A 类问题的专家..."),
        HumanMessage(content=state["user_input"])
    ])

    return {"expert_response": response.content}

def expert_b(state: YourSystemState) -> dict:
    """处理 B 类问题的专家"""
    print(f"👨‍💼 [专家B] 正在处理...")

    response = llm.invoke([
        SystemMessage(content="你是处理 B 类问题的专家..."),
        HumanMessage(content=state["user_input"])
    ])

    return {"expert_response": response.content}
```

### 步骤 4：定义路由器

```python
from typing import Literal

def route_to_expert(state: YourSystemState) -> Literal["expert_a", "expert_b", "general_expert"]:
    """根据分类结果路由到相应专家"""
    category = state["category"]

    if category == "category_a":
        return "expert_a"
    elif category == "category_b":
        return "expert_b"
    else:
        return "general_expert"
```

### 步骤 5：构建图

```python
from langgraph.graph import START, END, StateGraph

builder = StateGraph(YourSystemState)

# 添加节点
builder.add_node("classifier", classifier_agent)
builder.add_node("expert_a", expert_a)
builder.add_node("expert_b", expert_b)
builder.add_node("formatter", format_response)

# 添加边
builder.add_edge(START, "classifier")
builder.add_conditional_edges(
    "classifier",
    route_to_expert,
    ["expert_a", "expert_b", "general_expert"]
)
builder.add_edge("expert_a", "formatter")
builder.add_edge("expert_b", "formatter")
builder.add_edge("formatter", END)

# 编译
graph = builder.compile()
```

---

## 🎯 更多场景灵感

### 1. 智能内容创作系统

```
用户输入主题
    ↓
选题策划 → 识别内容类型（文章/视频/脚本）
    ↓
创作者 → 技术文章创作者 / 视频脚本创作者 / 营销文案创作者
    ↓
质量审核 → 检查内容质量
    ↓
最终输出
```

### 2. 金融顾问系统

```
客户输入需求
    ↓
风险评估 → 评估风险承受能力（保守/稳健/激进）
    ↓
投资顾问 → 保守型投资顾问 / 稳健型投资顾问 / 激进型投资顾问
    ↓
报告生成 → 生成投资建议报告
    ↓
最终输出
```

### 3. 法律咨询系统

```
当事人描述案情
    ↓
案件分类 → 识别案件类型（民事/刑事/行政）
    ↓
专业律师 → 民事律师 / 刑事律师 / 行政律师
    ↓
建议生成 → 生成法律建议
    ↓
最终输出
```

### 4. 旅游规划系统

```
游客描述偏好
    ↓
需求分析 → 识别旅行类型（海滩/山区/城市）
    ↓
目的地专家 → 海滩度假专家 / 山区探险专家 / 城市文化专家
    ↓
行程规划 → 生成详细行程
    ↓
最终输出
```

---

## 📝 改造清单

当您想要将医疗系统改造成其他场景时：

### ✅ 必须修改的部分

- [ ] **状态定义**（TypedDict）：字段名称和数量
- [ ] **分类逻辑**：关键词和分类规则
- [ ] **智能体角色**：角色名称、数量、提示词
- [ ] **路由函数**：返回值（节点名称）
- [ ] **测试用例**：符合新场景的示例数据

### 🔧 可能需要修改的部分

- [ ] **LLM 提示词**：根据角色调整
- [ ] **输出格式**：最终报告的样式
- [ ] **特殊逻辑**：某些场景可能有特殊需求

### 💡 可以保持不变的部分

- [ ] **图结构**：分类 → 路由 → 专家 → 整合
- [ ] **状态管理机制**：TypedDict + 字典返回
- [ ] **编译逻辑**：builder.add_node/add_edge/compile
- [ ] **持久化机制**：MemorySaver

---

## 🚀 实战练习

### 练习 1：教育辅导系统（难度 ⭐⭐）

**目标**：创建一个可以回答数学、英语、科学问题的辅导系统

**提示**：
- 分类器识别学科关键词
- 每个老师有专门的提示词
- 最后添加学习建议

### 练习 2：金融顾问系统（难度 ⭐⭐⭐）

**目标**：根据客户风险偏好提供投资建议

**提示**：
- 评估保守/稳健/激进三种偏好
- 每种风格对应不同的投资策略
- 生成详细的投资报告

### 练习 3：添加工具集成（难度 ⭐⭐⭐⭐）

**目标**：为当前医疗系统添加真实工具

**工具选项**：
- 搜索工具：查找最新的医疗信息
- 知识库：查询药物相互作用
- API：获取实时天气（健康建议相关）

---

## 🎓 学习路径建议

```
第1周：理解基础
├─ 运行医疗系统示例
├─ 修改症状分类逻辑
└─ 添加一个新科室

第2周：场景迁移
├─ 选择一个新场景（教育/金融）
├─ 定义新的状态和智能体
└─ 实现完整的工作流

第3周：增强功能
├─ 集成外部工具（搜索/API）
├─ 添加人机协同中断点
└─ 实现记忆持久化

第4周：高级特性
├─ 实现并行执行
├─ 添加流式输出
└─ 部署为 Web 服务
```

---

**准备好尝试了吗？选择一个场景，告诉我您想实现的功能，我会提供详细的代码实现！** 💪
