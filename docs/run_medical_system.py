#!/usr/bin/env python3
"""
智能诊疗助手 - 交互式启动脚本
运行此脚本可以像真正的患者一样咨询智能医生
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(__file__))

from langchain_openai import ChatOpenAI
from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Literal, TypedDict


class MedicalConsultationState(TypedDict):
    """医疗咨询状态管理"""
    patient_name: str
    symptoms: str
    urgency_level: str
    department: str
    doctor_diagnosis: str
    treatment_plan: str
    medical_advice: str
    medical_history: list


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def triage_nurse(state: MedicalConsultationState) -> dict:
    """分诊护士"""
    print(f"\n🏥 [分诊护士] 正在评估病情...")
    import time
    time.sleep(0.5)

    symptoms = state["symptoms"].lower()

    # 评估紧急程度
    if any(word in symptoms for word in ["胸痛", "呼吸困难", "昏迷", "大出血", "严重过敏"]):
        urgency_level = "🔴 高 - 建议立即就医"
    elif any(word in symptoms for word in ["发烧", "呕吐", "腹泻", "疼痛"]):
        urgency_level = "🟡 中 - 建议尽快就医"
    else:
        urgency_level = "🟢 低 - 可预约就诊"

    # 判断科室
    if any(word in symptoms for word in ["骨折", "外伤", "割伤", "扭伤"]):
        department = "surgery"
    elif any(word in symptoms for word in ["皮疹", "湿疹", "过敏", "瘙痒"]):
        department = "dermatology"
    elif any(word in symptoms for word in ["感冒", "咳嗽", "发烧", "头痛", "胃痛"]):
        department = "internal"
    else:
        department = "general"

    print(f"   紧急程度: {urgency_level}")
    print(f"   科室分类: {department}")

    return {"urgency_level": urgency_level, "department": department}


def internal_medicine_doctor(state: MedicalConsultationState) -> dict:
    """内科医生"""
    print("\n🩺 [内科医生] 正在分析...")

    response = llm.invoke([
        SystemMessage(content="""你是一位内科医生。请简洁地分析症状并给出建议。
⚠️ 务必强调这仅供参考，建议就医。"""),
        HumanMessage(content=f"症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def surgery_doctor(state: MedicalConsultationState) -> dict:
    """外科医生"""
    print("\n🔧 [外科医生] 正在评估...")

    response = llm.invoke([
        SystemMessage(content="""你是一位外科医生。请评估外伤问题。
⚠️ 对于严重外伤，强调立即就医。"""),
        HumanMessage(content=f"症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def dermatology_doctor(state: MedicalConsultationState) -> dict:
    """皮肤科医生"""
    print("\n🧴 [皮肤科医生] 正在观察...")

    response = llm.invoke([
        SystemMessage(content="""你是一位皮肤科医生。请分析皮肤问题。
⚠️ 建议不要自行使用激素类药物。"""),
        HumanMessage(content=f"症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def general_practitioner(state: MedicalConsultationState) -> dict:
    """全科医生"""
    print("\n👨‍⚕️ [全科医生] 进行综合评估...")

    response = llm.invoke([
        SystemMessage(content="""你是一位全科医生。请进行全面的健康评估。
⚠️ 如症状复杂，建议系统检查。"""),
        HumanMessage(content=f"症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}


def generate_treatment_plan(state: MedicalConsultationState) -> dict:
    """治疗方案"""
    print("\n📋 [治疗方案] 正在制定...")

    plan = f"""基于{state['department']}科室的诊断：

{state['doctor_diagnosis']}

建议：
1. 根据医生建议进行检查
2. 注意观察病情变化
3. 休息充足，保持良好作息
4. 如症状加重，及时复诊

⚠️ 以上仅供参考，请务必到医院就诊！"""

    return {"treatment_plan": plan}


def format_medical_advice(state: MedicalConsultationState) -> dict:
    """最终建议"""
    advice = f"""
{'='*60}
🏥 智能诊疗报告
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

⚠️ 重要声明：本系统仅供演示，不能替代专业医生！
{'='*60}
"""

    return {"medical_advice": advice}


def route_to_doctor(state: MedicalConsultationState) -> Literal[
    "internal_medicine_doctor",
    "surgery_doctor",
    "dermatology_doctor",
    "general_practitioner"
]:
    department = state["department"]
    if department == "internal":
        return "internal_medicine_doctor"
    elif department == "surgery":
        return "surgery_doctor"
    elif department == "dermatology":
        return "dermatology_doctor"
    else:
        return "general_practitioner"


def build_graph():
    builder = StateGraph(MedicalConsultationState)

    builder.add_node("triage_nurse", triage_nurse)
    builder.add_node("internal_medicine_doctor", internal_medicine_doctor)
    builder.add_node("surgery_doctor", surgery_doctor)
    builder.add_node("dermatology_doctor", dermatology_doctor)
    builder.add_node("general_practitioner", general_practitioner)
    builder.add_node("generate_treatment_plan", generate_treatment_plan)
    builder.add_node("format_medical_advice", format_medical_advice)

    builder.add_edge(START, "triage_nurse")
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

    builder.add_edge("internal_medicine_doctor", "generate_treatment_plan")
    builder.add_edge("surgery_doctor", "generate_treatment_plan")
    builder.add_edge("dermatology_doctor", "generate_treatment_plan")
    builder.add_edge("general_practitioner", "generate_treatment_plan")
    builder.add_edge("generate_treatment_plan", "format_medical_advice")
    builder.add_edge("format_medical_advice", END)

    memory = MemorySaver()
    return builder.compile(checkpointer=memory)


def interactive_mode():
    """交互式问诊模式"""
    print("\n" + "="*60)
    print("🏥 智能诊疗助手 - 交互式问诊")
    print("="*60)
    print("\n⚠️  重要声明：这是教学演示，不能替代真实医生！")
    print("="*60)

    graph = build_graph()

    while True:
        print("\n" + "-"*60)
        # 获取患者信息
        patient_name = input("\n请输入您的姓名（或输入 'quit' 退出）: ").strip()

        if patient_name.lower() in ['quit', 'exit', 'q', '退出']:
            print("\n👋 感谢使用，祝您健康！")
            break

        if not patient_name:
            print("❌ 请输入姓名")
            continue

        symptoms = input("\n请描述您的症状: ").strip()

        if not symptoms:
            print("❌ 请描述症状")
            continue

        # 执行诊断流程
        initial_state = {
            "patient_name": patient_name,
            "symptoms": symptoms,
            "urgency_level": "",
            "department": "",
            "doctor_diagnosis": "",
            "treatment_plan": "",
            "medical_advice": "",
            "medical_history": []
        }

        try:
            config = {"configurable": {"thread_id": f"patient_{patient_name}"}}
            result = graph.invoke(initial_state, config)

            print("\n" + result["medical_advice"])

        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            print("💡 请检查 API Key 是否正确设置")


def demo_mode():
    """演示模式 - 使用预设案例"""
    print("\n" + "="*60)
    print("🏥 智能诊疗助手 - 演示模式")
    print("="*60)
    print("\n⚠️  重要声明：这是教学演示，不能替代真实医生！")
    print("="*60)

    graph = build_graph()

    test_cases = [
        {
            "patient_name": "张三",
            "symptoms": "发烧、咳嗽、头痛，体温38.5度"
        },
        {
            "patient_name": "李四",
            "symptoms": "手臂有5厘米长的割伤，出血较多"
        },
        {
            "patient_name": "王五",
            "symptoms": "面部出现红色皮疹，伴有瘙痒"
        }
    ]

    for i, case in enumerate(test_cases, 1):
        input(f"\n按 Enter 键查看案例 {i}/{len(test_cases)}...")

        print(f"\n{'='*60}")
        print(f"案例 {i}: {case['patient_name']}")
        print(f"{'='*60}\n")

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

        try:
            config = {"configurable": {"thread_id": f"patient_{i}"}}
            result = graph.invoke(initial_state, config)
            print(result["medical_advice"])

        except Exception as e:
            print(f"\n❌ 发生错误: {e}")

    print("\n🎉 演示完成！")


if __name__ == "__main__":
    import os

    # 检查 API Key
    if not os.environ.get("OPENAI_API_KEY"):
        print("\n❌ 未找到 OPENAI_API_KEY 环境变量")
        print("\n请先设置 API Key:")
        print("  export OPENAI_API_KEY='your-api-key-here'")
        print("\n或者在运行时输入:")
        print("  OPENAI_API_KEY='your-key' python run_medical_system.py")
        sys.exit(1)

    # 选择模式
    print("\n" + "="*60)
    print("🏥 智能诊疗助手")
    print("="*60)
    print("\n请选择模式:")
    print("  1. 交互式问诊（自定义输入）")
    print("  2. 演示模式（预设案例）")

    choice = input("\n请输入选项 (1/2): ").strip()

    if choice == "1":
        interactive_mode()
    else:
        demo_mode()
