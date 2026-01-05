"""
============================================
智能诊疗助手 - 多智能体医疗咨询系统
============================================
这是一个模拟医疗咨询场景的多智能体系统：

架构：
    患者描述症状 → 分诊护士 → 路由器 → 专科医生 → 健康建议生成
                          ↓
                       存储病历

智能体角色：
1. 分诊护士：初步评估病情紧急程度和科室分类
2. 内科医生：处理感冒、发烧、消化等内科问题
3. 外科医生：处理创伤、骨折、疼痛等外科问题
4. 皮肤科医生：处理皮肤相关问题
5. 全科医生：处理不确定或复杂的综合性问题

⚠️  重要声明：这是一个教学演示项目，不是真实的医疗诊断工具！
            实际医疗问题请务必咨询专业医生。
"""

from typing import Literal, TypedDict
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import MemorySaver
import json

# ========================================
# 1. 定义状态（数据传递的核心）
# ========================================
class MedicalConsultationState(TypedDict):
    """医疗咨询状态管理"""
    patient_name: str          # 患者姓名
    symptoms: str              # 症状描述
    urgency_level: str         # 紧急程度（高/中/低）
    department: str            # 科室分类
    doctor_diagnosis: str      # 医生诊断意见
    treatment_plan: str        # 治疗方案
    medical_advice: str        # 最终医疗建议
    medical_history: list      # 病历记录（用于持久化）

# ========================================
# 2. 定义智能体节点
# ========================================

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def triage_nurse(state: MedicalConsultationState) -> dict:
    """
    分诊护士智能体：负责初步评估

    类似医院分诊台的工作：
    1. 评估病情紧急程度
    2. 判断应该挂哪个科室
    """
    print(f"🏥 [分诊护士] 正在评估 {state['patient_name']} 的病情...")

    symptoms = state["symptoms"].lower()

    # 评估紧急程度
    urgency_keywords_high = ["胸痛", "呼吸困难", "昏迷", "大出血", "严重过敏", "高烧不退", "剧烈疼痛"]
    urgency_keywords_medium = ["发烧", "呕吐", "腹泻", "持续疼痛", "红肿"]

    if any(word in symptoms for word in urgency_keywords_high):
        urgency_level = "🔴 高 - 建议立即就医"
    elif any(word in symptoms for word in urgency_keywords_medium):
        urgency_level = "🟡 中 - 建议尽快就医"
    else:
        urgency_level = "🟢 低 - 可预约就诊"

    # 判断科室
    if any(word in symptoms for word in ["骨折", "外伤", "割伤", "扭伤", "疼痛", "脱臼"]):
        department = "surgery"  # 外科
    elif any(word in symptoms for word in ["皮疹", "湿疹", "过敏", "瘙痒", "痘痘", "皮炎"]):
        department = "dermatology"  # 皮肤科
    elif any(word in symptoms for word in ["感冒", "咳嗽", "发烧", "头痛", "胃痛", "恶心"]):
        department = "internal"  # 内科
    else:
        department = "general"  # 全科

    print(f"   ✓ 紧急程度: {urgency_level}")
    print(f"   ✓ 科室分类: {department}")

    return {
        "urgency_level": urgency_level,
        "department": department
    }


def internal_medicine_doctor(state: MedicalConsultationState) -> dict:
    """
    内科医生：处理内科相关问题

    专长：呼吸系统、消化系统、循环系统等内部器官疾病
    """
    print("🩺 [内科医生] 正在分析内科症状...")

    response = llm.invoke([
        SystemMessage(content="""你是一位经验丰富的内科医生。

你的职责：
1. 分析患者的症状描述
2. 给出可能的诊断（要说明是初步诊断）
3. 建议进一步的检查项目
4. 提供暂时性的缓解建议

⚠️ 重要提醒：
- 始终强调这只是一个初步评估
- 建议患者务必到正规医院就诊
- 不要给出确定的诊断结论
- 如果症状严重，建议立即就医

请用专业但易懂的语言回复，保持医者的关怀和严谨。"""),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def surgery_doctor(state: MedicalConsultationState) -> dict:
    """
    外科医生：处理外科相关问题

    专长：创伤、骨折、疼痛、需要手术干预的疾病
    """
    print("🔧 [外科医生] 正在评估外科问题...")

    response = llm.invoke([
        SystemMessage(content="""你是一位专业的外科医生。

你的职责：
1. 评估创伤或外科问题的严重程度
2. 判断是否需要立即手术处理
3. 提供紧急处理建议（如止血、固定等）
4. 建议患者前往急诊还是门诊

⚠️ 重要提醒：
- 对于严重外伤，强烈建议立即就医
- 不要让患者自行处理复杂伤口
- 提供实用的急救指导
- 强调专业医疗的重要性

请用专业但易懂的语言回复，保持医者的冷静和果断。"""),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def dermatology_doctor(state: MedicalConsultationState) -> dict:
    """
    皮肤科医生：处理皮肤相关问题

    专长：各种皮肤疾病、过敏、美容皮肤科问题
    """
    print("🧴 [皮肤科医生] 正在观察皮肤问题...")

    response = llm.invoke([
        SystemMessage(content="""你是一位专业的皮肤科医生。

你的职责：
1. 根据症状描述判断可能的皮肤问题
2. 分析可能的原因（过敏、感染、环境因素等）
3. 建议合适的用药和护理方法
4. 提醒注意事项和禁忌

⚠️ 重要提醒：
- 皮肤问题很多需要面诊才能准确判断
- 建议不要自行使用激素类药物
- 强调避免抓挠和刺激
- 提醒可能的传染性

请用专业但易懂的语言回复，保持医者的细致和耐心。"""),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def general_practitioner(state: MedicalConsultationState) -> dict:
    """
    全科医生：处理综合性或不确定的问题

    专长：多系统疾病、未分化疾病、健康管理
    """
    print("👨‍⚕️ [全科医生] 进行综合评估...")

    response = llm.invoke([
        SystemMessage(content="""你是一位经验丰富的全科医生。

你的职责：
1. 进行全面的健康评估
2. 识别多个系统之间可能的关联
3. 推荐合适的专科检查
4. 提供综合性的健康建议

⚠️ 重要提醒：
- 强调整体健康观念
- 注意识别可能的多种病因
- 建议系统性的检查
- 提供生活方式改善建议

请用专业但易懂的语言回复，保持医者的全面和负责。"""),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def generate_treatment_plan(state: MedicalConsultationState) -> dict:
    """
    治疗方案生成器：整合医生诊断，制定治疗计划
    """
    print("📋 [治疗方案] 正在制定个性化方案...")

    treatment_plan = f"""
基于{state['department']}科室的诊断意见：

{state['doctor_diagnosis']}

建议：
1. 根据医生建议进行相应的检查
2. 按时用药，注意观察病情变化
3. 休息充足，保持良好的作息
4. 如症状加重，请及时复诊

⚠️ 重要：以上建议仅供参考，请务必到医院进行专业诊疗！
""".strip()

    return {"treatment_plan": treatment_plan}


def format_medical_advice(state: MedicalConsultationState) -> dict:
    """
    医疗建议生成器：整合所有信息，生成最终建议
    """
    print("✨ [医疗建议] 正在生成最终健康指导...")

    advice = f"""
{'='*60}
🏥 智能诊疗助手 - 健康咨询报告
{'='*60}

👤 患者：{state['patient_name']}
📋 症状：{state['symptoms']}

⚠️  紧急程度：{state['urgency_level']}
🏥 建议科室：{state['department']}

{'='*60}
📊 诊断意见
{'='*60}

{state['doctor_diagnosis']}

{'='*60}
💊 治疗建议
{'='*60}

{state['treatment_plan']}

{'='*60}
⚠️  重要声明
{'='*60}

本系统仅供健康咨询参考，不能替代专业医生的诊断和治疗。
如有不适，请务必到正规医院就诊！

祝您早日康复！💪
{'='*60}
""".strip()

    return {"medical_advice": advice}


# ========================================
# 3. 定义路由逻辑（条件边）
# ========================================

def route_to_doctor(state: MedicalConsultationState) -> Literal[
    "internal_medicine_doctor",
    "surgery_doctor",
    "dermatology_doctor",
    "general_practitioner"
]:
    """
    路由函数：根据科室分类，将患者转到相应的专科医生
    """
    department = state["department"]
    print(f"🔀 [路由器] 将患者转诊到 {department} 科")

    if department == "internal":
        return "internal_medicine_doctor"
    elif department == "surgery":
        return "surgery_doctor"
    elif department == "dermatology":
        return "dermatology_doctor"
    else:
        return "general_practitioner"


# ========================================
# 4. 构建工作流图
# ========================================

def build_medical_consultation_graph():
    """构建医疗咨询系统的工作流图"""

    # 创建状态图
    builder = StateGraph(MedicalConsultationState)

    # 添加所有节点（智能体）
    builder.add_node("triage_nurse", triage_nurse)
    builder.add_node("internal_medicine_doctor", internal_medicine_doctor)
    builder.add_node("surgery_doctor", surgery_doctor)
    builder.add_node("dermatology_doctor", dermatology_doctor)
    builder.add_node("general_practitioner", general_practitioner)
    builder.add_node("generate_treatment_plan", generate_treatment_plan)
    builder.add_node("format_medical_advice", format_medical_advice)

    # 设置入口点
    builder.add_edge(START, "triage_nurse")

    # 添加条件边：分诊护士 → 路由 → 专科医生
    builder.add_conditional_edges(
        "triage_nurse",
        route_to_doctor,
        [
            "internal_medicine_doctor",
            "surgery_doctor",
            "dermatology_doctor",
            "general_practitioner"
        ]
    )

    # 所有医生都流向治疗方案生成器
    builder.add_edge("internal_medicine_doctor", "generate_treatment_plan")
    builder.add_edge("surgery_doctor", "generate_treatment_plan")
    builder.add_edge("dermatology_doctor", "generate_treatment_plan")
    builder.add_edge("general_practitioner", "generate_treatment_plan")

    # 治疗方案完成后，生成最终建议
    builder.add_edge("generate_treatment_plan", "format_medical_advice")

    # 最终建议后结束
    builder.add_edge("format_medical_advice", END)

    # 编译图（添加记忆持久化）
    memory = MemorySaver()
    return builder.compile(checkpointer=memory)


# ========================================
# 5. 运行示例
# ========================================

if __name__ == "__main__":
    # 构建图
    graph = build_medical_consultation_graph()

    print("="*60)
    print("🏥 智能诊疗助手 - 多智能体医疗咨询系统")
    print("="*60)
    print()
    print("⚠️  重要声明：这是一个教学演示项目！")
    print("             实际医疗问题请务必咨询专业医生！")
    print("="*60)
    print()

    # 测试用例（覆盖不同科室）
    test_cases = [
        {
            "patient_name": "张三",
            "symptoms": "最近两天出现发烧、咳嗽、头痛，体温38.5度"
        },
        {
            "patient_name": "李四",
            "symptoms": "手臂有5厘米长的割伤，出血较多，伤口较深"
        },
        {
            "patient_name": "王五",
            "symptoms": "面部出现红色皮疹，伴有瘙痒，已经持续三天"
        },
        {
            "patient_name": "赵六",
            "symptoms": "感觉全身乏力，食欲不振，睡眠质量差"
        }
    ]

    for i, case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"🚨 案例 {i}: {case['patient_name']}")
        print(f"{'='*60}\n")

        # 初始状态
        initial_state = {
            "patient_name": case["patient_name"],
            "symptoms": case["symptoms"],
            "urgency_level": "",
            "department": "",
            "doctor_diagnosis": "",
            "treatment_plan": "",
            "medical_advice": "",
            "medical_history": []
        }

        # 执行工作流
        config = {"configurable": {"thread_id": f"patient_{i}"}}
        result = graph.invoke(initial_state, config)

        # 输出最终建议
        print("\n" + result["medical_advice"])
        print("\n")

    print("\n🎉 所有案例处理完成！")
    print("\n💡 提示：您可以修改症状描述，测试不同的诊疗场景")
