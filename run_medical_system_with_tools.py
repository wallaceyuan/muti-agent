#!/usr/bin/env python3
"""
智能诊疗助手 - 集成外部工具版本 (人机协同)
========================================

新增功能：
✅ Tavily Search - 搜索最新医疗信息
✅ Wikipedia - 获取权威医疗知识
✅ 人机协同 - 诊断前需人工确认
✅ 多科室会诊 - 支持重新诊断

工作流程：
患者症状 → 分诊护士 → 并行搜索 → 医生诊断 → [人工确认]
  ├─ 确认 → 治疗方案 → 最终报告
  └─ 不满意 → 选择其他科室 → 重新诊断 → [再次人工确认]
"""

import sys
import os
from datetime import datetime
from typing import Literal, TypedDict, Annotated
from operator import add

# LangGraph 和 LangChain 核心组件
from langchain_openai import ChatOpenAI
from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# 外部工具集成
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.document_loaders import WikipediaLoader

# 搜索工具配置
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")


class MedicalConsultationState(TypedDict):
    """医疗咨询状态管理 - 增强版（人机协同）"""
    patient_name: str
    symptoms: str
    urgency_level: str
    department: str
    current_department: str  # 新增：当前诊断科室

    # 搜索结果
    web_search_results: Annotated[list, add]
    wikipedia_results: Annotated[list, add]

    doctor_diagnosis: str
    diagnosis_history: list  # 新增：诊断历史
    confirmation: str  # 新增：人工确认结果
    treatment_plan: str
    medical_advice: str
    medical_history: list


# ========================================
# 初始化模型和工具
# ========================================

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# 初始化搜索工具
tavily_search = TavilySearchResults(
    max_results=3,
    search_depth="advanced",
    include_answer=True,
    include_raw_content=False
)

wikipedia_loader = WikipediaLoader(
    query="",
    load_max_docs=2,
    lang="zh"
)


# ========================================
# 工具节点函数
# ========================================

def search_web_medical(state: MedicalConsultationState) -> dict:
    """使用 Tavily 搜索最新医疗信息"""
    print("\n🔍 [Tavily搜索] 正在搜索最新医疗信息...")

    try:
        symptoms = state["symptoms"]
        search_query = f"医学 症状 {symptoms} 诊断 治疗"

        search_results = tavily_search.invoke(search_query)

        formatted_results = []
        for i, result in enumerate(search_results, 1):
            if isinstance(result, dict):
                title = result.get("title", "未知标题")
                url = result.get("url", "")
                content = result.get("content", "")

                formatted = f"""
[网页 {i}] {title}
URL: {url}
内容: {content[:300]}...
"""
                formatted_results.append(formatted)

        print(f"   ✓ 找到 {len(formatted_results)} 条相关信息")

        return {"web_search_results": formatted_results}

    except Exception as e:
        print(f"   ⚠️ 搜索失败: {e}")
        print(f"   💡 使用 Tavily 需要设置 TAVILY_API_KEY")
        return {"web_search_results": []}


def search_wikipedia_medical(state: MedicalConsultationState) -> dict:
    """使用 Wikipedia 查询权威医疗知识"""
    print("\n📚 [Wikipedia] 正在查询医疗百科...")

    try:
        symptoms = state["symptoms"]

        keyword_mapping = {
            "发烧": "发热",
            "咳嗽": "咳嗽",
            "头痛": "头痛",
            "胃痛": "胃痛",
            "皮疹": "皮疹",
            "骨折": "骨折",
            "过敏": "过敏",
            "外伤": "创伤"
        }

        keywords = []
        for key, value in keyword_mapping.items():
            if key in symptoms:
                keywords.append(value)

        if not keywords:
            keywords = [symptoms[:5]]

        all_results = []
        for keyword in keywords[:2]:
            try:
                loader = WikipediaLoader(
                    query=keyword,
                    load_max_docs=1,
                    lang="zh"
                )
                docs = loader.load()

                for doc in docs:
                    source = doc.metadata.get("source", "Wikipedia")
                    content = doc.page_content

                    formatted = f"""
[百科] {source}
{content[:500]}...
"""
                    all_results.append(formatted)

            except Exception as e:
                continue

        print(f"   ✓ 查询到 {len(all_results)} 条百科信息")

        return {"wikipedia_results": all_results}

    except Exception as e:
        print(f"   ⚠️ 百科查询失败: {e}")
        return {"wikipedia_results": []}


# ========================================
# 智能体节点函数
# ========================================

def triage_nurse(state: MedicalConsultationState) -> dict:
    """分诊护士 - 评估病情紧急程度和科室"""
    print(f"\n🏥 [分诊护士] 正在评估病情...")
    import time
    time.sleep(0.3)

    symptoms = state["symptoms"].lower()

    # 评估紧急程度
    if any(word in symptoms for word in ["胸痛", "呼吸困难", "昏迷", "大出血", "严重过敏", "剧烈疼痛"]):
        urgency_level = "🔴 高 - 建议立即就医"
    elif any(word in symptoms for word in ["发烧", "呕吐", "腹泻", "持续疼痛", "红肿"]):
        urgency_level = "🟡 中 - 建议尽快就医"
    else:
        urgency_level = "🟢 低 - 可预约就诊"

    # 判断科室（如果是重新诊断，使用指定的科室）
    if state.get("department") and state["department"]:
        department = state["department"]
    else:
        if any(word in symptoms for word in ["骨折", "外伤", "割伤", "扭伤", "脱臼"]):
            department = "surgery"
        elif any(word in symptoms for word in ["皮疹", "湿疹", "过敏", "瘙痒", "痘痘", "皮炎"]):
            department = "dermatology"
        elif any(word in symptoms for word in ["感冒", "咳嗽", "发烧", "头痛", "胃痛", "恶心", "腹泻"]):
            department = "internal"
        else:
            department = "general"

    print(f"   ✓ 紧急程度: {urgency_level}")
    print(f"   ✓ 科室分类: {department}")

    return {"urgency_level": urgency_level, "department": department}


def internal_medicine_doctor(state: MedicalConsultationState) -> dict:
    """内科医生 - 基于搜索结果进行诊断"""
    print("\n🩺 [内科医生] 正在分析...")

    # 整合搜索结果
    search_context = ""
    if state.get("web_search_results"):
        search_context += "\n【网络搜索结果】\n" + "\n".join(state["web_search_results"])

    if state.get("wikipedia_results"):
        search_context += "\n【百科知识】\n" + "\n".join(state["wikipedia_results"])

    # 构建提示词
    system_prompt = """你是一位经验丰富的内科医生。

请基于提供的搜索结果和患者症状，给出专业的诊断建议：

诊断要点：
1. 分析症状的可能原因
2. 参考搜索结果中的医学信息
3. 给出具体的建议和注意事项
4. 标注信息来源（搜索/百科）

⚠️ 重要提醒：
- 始终强调这仅供参考
- 建议患者务必到医院就诊
- 不要给出确定的诊断结论
- 如果症状严重，建议立即就医

请用专业但易懂的语言回复，保持医者的关怀和严谨。"""

    if search_context:
        system_prompt += f"""

{search_context}

请参考以上信息进行诊断。"""
    else:
        system_prompt += "\n\n（未获取到外部信息，基于一般医学知识分析）"

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    # 记录诊断历史
    diagnosis_history = state.get("diagnosis_history", [])
    diagnosis_history.append({
        "department": "内科",
        "diagnosis": response.content,
        "timestamp": datetime.now().isoformat()
    })

    return {
        "doctor_diagnosis": response.content,
        "diagnosis_history": diagnosis_history,
        "current_department": "内科"
    }


def surgery_doctor(state: MedicalConsultationState) -> dict:
    """外科医生 - 基于搜索结果评估外伤"""
    print("\n🔧 [外科医生] 正在评估...")

    search_context = ""
    if state.get("web_search_results"):
        search_context += "\n" + "\n".join(state["web_search_results"])
    if state.get("wikipedia_results"):
        search_context += "\n" + "\n".join(state["wikipedia_results"])

    system_prompt = """你是一位专业的外科医生。

请评估外伤或外科问题：

评估要点：
1. 判断伤情严重程度
2. 提供紧急处理建议
3. 判断是否需要立即就医
4. 参考搜索结果中的专业信息

⚠️ 重要提醒：
- 对于严重外伤，强烈建议立即就医
- 提供实用的急救指导
- 强调专业医疗的重要性"""

    if search_context:
        system_prompt += f"\n\n参考信息：{search_context}"

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    # 记录诊断历史
    diagnosis_history = state.get("diagnosis_history", [])
    diagnosis_history.append({
        "department": "外科",
        "diagnosis": response.content,
        "timestamp": datetime.now().isoformat()
    })

    return {
        "doctor_diagnosis": response.content,
        "diagnosis_history": diagnosis_history,
        "current_department": "外科"
    }


def dermatology_doctor(state: MedicalConsultationState) -> dict:
    """皮肤科医生 - 基于搜索结果分析皮肤问题"""
    print("\n🧴 [皮肤科医生] 正在观察...")

    search_context = ""
    if state.get("web_search_results"):
        search_context += "\n" + "\n".join(state["web_search_results"])
    if state.get("wikipedia_results"):
        search_context += "\n" + "\n".join(state["wikipedia_results"])

    system_prompt = """你是一位专业的皮肤科医生。

请分析皮肤问题：

分析要点：
1. 判断可能的皮肤问题类型
2. 分析可能的原因（过敏、感染等）
3. 建议合适的护理方法
4. 参考搜索结果中的皮肤科知识

⚠️ 重要提醒：
- 建议不要自行使用激素类药物
- 强调避免抓挠和刺激
- 提醒可能的传染性"""

    if search_context:
        system_prompt += f"\n\n参考信息：{search_context}"

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    # 记录诊断历史
    diagnosis_history = state.get("diagnosis_history", [])
    diagnosis_history.append({
        "department": "皮肤科",
        "diagnosis": response.content,
        "timestamp": datetime.now().isoformat()
    })

    return {
        "doctor_diagnosis": response.content,
        "diagnosis_history": diagnosis_history,
        "current_department": "皮肤科"
    }


def general_practitioner(state: MedicalConsultationState) -> dict:
    """全科医生 - 基于搜索结果进行综合评估"""
    print("\n👨‍⚕️ [全科医生] 进行综合评估...")

    search_context = ""
    if state.get("web_search_results"):
        search_context += "\n" + "\n".join(state["web_search_results"])
    if state.get("wikipedia_results"):
        search_context += "\n" + "\n".join(state["wikipedia_results"])

    system_prompt = """你是一位经验丰富的全科医生。

请进行全面的健康评估：

评估要点：
1. 综合分析各种可能的病因
2. 识别多个系统之间的关联
3. 推荐合适的检查项目
4. 提供综合性的健康建议
5. 参考搜索结果中的医学知识

⚠️ 重要提醒：
- 强调整体健康观念
- 注意识别可能的多种病因
- 建议系统性的检查"""

    if search_context:
        system_prompt += f"\n\n参考信息：{search_context}"

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    # 记录诊断历史
    diagnosis_history = state.get("diagnosis_history", [])
    diagnosis_history.append({
        "department": "全科",
        "diagnosis": response.content,
        "timestamp": datetime.now().isoformat()
    })

    return {
        "doctor_diagnosis": response.content,
        "diagnosis_history": diagnosis_history,
        "current_department": "全科"
    }


# ========================================
# 人机协同节点
# ========================================

def human_confirmation(state: MedicalConsultationState) -> dict:
    """人工确认诊断结果"""
    print("\n" + "=" * 70)
    print("🤝 [人机协同] 请确认诊断结果")
    print("=" * 70)

    print(f"\n📋 患者：{state['patient_name']}")
    print(f"🏥 诊断科室：{state['current_department']}")
    print(f"\n📊 诊断意见：")
    print("-" * 70)
    print(state['doctor_diagnosis'])
    print("-" * 70)

    # 显示诊断历史
    if state.get("diagnosis_history") and len(state["diagnosis_history"]) > 1:
        print(f"\n📜 诊断历史（共 {len(state['diagnosis_history'])} 次诊断）：")
        for i, d in enumerate(state["diagnosis_history"]):
            timestamp = datetime.fromisoformat(d["timestamp"]).strftime("%H:%M:%S")
            print(f"   {i + 1}. {d['department']} - {timestamp}")

    print("\n" + "=" * 70)
    print("请选择：")
    print("  1. ✅ 确认诊断，继续生成治疗方案")
    print("  2. 🔄 不满意，选择其他科室重新诊断")
    print("  3. 📝 查看诊断历史")
    print("=" * 70)

    choice = input("\n请输入选项 (1/2/3): ").strip()

    # 处理查看诊断历史
    while choice == "3":
        if state.get("diagnosis_history") and len(state["diagnosis_history"]) > 0:
            print("\n📜 详细诊断历史：\n")
            for i, d in enumerate(state["diagnosis_history"]):
                print("=" * 70)
                print(f"第 {i + 1} 次诊断 - {d['department']}")
                timestamp = datetime.fromisoformat(d["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                print(f"时间: {timestamp}")
                print(f"\n{d['diagnosis']}")
            print("=" * 70 + "\n")
        else:
            print("\n暂无诊断历史\n")

        print("请选择：")
        print("  1. ✅ 确认诊断，继续生成治疗方案")
        print("  2. 🔄 不满意，选择其他科室重新诊断")
        print("  3. 📝 查看诊断历史")

        choice = input("\n请输入选项 (1/2/3): ").strip()

    if choice == "1":
        print("\n✅ 您已确认诊断，继续生成治疗方案...")
        return {"confirmation": "confirmed"}
    elif choice == "2":
        return select_other_department(state)
    else:
        print("\n⚠️  无效选项，默认确认诊断")
        return {"confirmation": "confirmed"}


def select_other_department(state: MedicalConsultationState) -> dict:
    """选择其他科室重新诊断"""
    department_map = {
        "surgery": "外科",
        "dermatology": "皮肤科",
        "internal": "内科",
        "general": "全科"
    }

    # 获取已诊断过的科室
    diagnosed_departments = set()
    if state.get("diagnosis_history"):
        for d in state["diagnosis_history"]:
            for code, name in department_map.items():
                if name == d["department"]:
                    diagnosed_departments.add(code)

    print("\n" + "=" * 70)
    print("🔄 请选择其他科室进行诊断")
    print("=" * 70)

    print("\n可用科室：")
    print("  1. 内科")
    print("  2. 外科")
    print("  3. 皮肤科")
    print("  4. 全科")

    # 标记已诊断的科室
    if len(diagnosed_departments) > 0:
        print("\n已诊断过的科室：")
        for dept in diagnosed_departments:
            print(f"   ✓ {department_map[dept]}")

    print("=" * 70)

    dept_choice = input("\n请输入科室编号 (1/2/3/4): ").strip()

    new_department_map = {
        "1": "internal",
        "2": "surgery",
        "3": "dermatology",
        "4": "general"
    }

    selected_department = new_department_map.get(dept_choice)

    if not selected_department:
        print("\n⚠️  无效选项，保持当前诊断")
        return {"confirmation": "confirmed"}

    if selected_department in diagnosed_departments:
        print(f"\n⚠️  {department_map[selected_department]} 已经诊断过了")
        retry = input("是否仍要继续？(y/n): ").strip().lower()

        if retry != 'y':
            return select_other_department(state)

    print(f"\n🔄 已选择 {department_map[selected_department]}，正在重新诊断...\n")

    return {
        "confirmation": "re_diagnose",
        "department": selected_department
    }


def generate_treatment_plan(state: MedicalConsultationState) -> dict:
    """治疗方案 - 基于诊断结果制定方案"""
    print("\n📋 [治疗方案] 正在制定...")

    has_search_results = bool(state.get("web_search_results") or state.get("wikipedia_results"))

    department_map = {
        "surgery": "外科",
        "dermatology": "皮肤科",
        "internal": "内科",
        "general": "全科"
    }

    plan = f"""基于 {department_map.get(state['department'], state['department'])} 科室的诊断：

{state['doctor_diagnosis']}

建议：
1. 根据医生建议进行相应的检查
2. 按时用药，注意观察病情变化
3. 休息充足，保持良好的作息
4. 如症状加重，请及时复诊
"""

    # 如果有多次诊断，整合所有意见
    if state.get("diagnosis_history") and len(state["diagnosis_history"]) > 1:
        plan += f"\n【多科室会诊意见】\n"
        plan += f"本次诊断经过了 {len(state['diagnosis_history'])} 个科室的专业评估：\n\n"

        for i, d in enumerate(state["diagnosis_history"]):
            plan += f"{i + 1}. {d['department']}：已提供专业意见\n"

        plan += f"\n综合以上科室的专业意见，建议您重点关注共性问题，"
        plan += f"并根据实际情况选择合适的就诊科室。\n"

    if has_search_results:
        plan += "\n💡 本诊断参考了最新的医疗信息和权威百科知识。"

    plan += "\n\n⚠️ 以上建议仅供参考，请务必到正规医院进行专业诊疗！"

    return {"treatment_plan": plan}


def format_medical_advice(state: MedicalConsultationState) -> dict:
    """最终建议 - 格式化输出完整报告"""
    advice = f"""
{'=' * 70}
🏥 智能诊疗报告 (增强版 - 人机协同)
{'=' * 70}

👤 患者：{state['patient_name']}
📋 症状：{state['symptoms']}

⚠️  紧急程度：{state['urgency_level']}
🏥 建议科室：{state['current_department']}

🔍 信息来源：
"""

    if state.get("web_search_results"):
        advice += f"   ✓ Tavily 搜索: {len(state['web_search_results'])} 条\n"
    else:
        advice += "   ⚠️ Tavily 搜索失败（需设置 TAVILY_API_KEY）\n"

    if state.get("wikipedia_results"):
        advice += f"   ✓ Wikipedia: {len(state['wikipedia_results'])} 条\n"
    else:
        advice += "   ⚠️ Wikipedia 查询无结果\n"

    advice += f"""
{'=' * 70}
📊 最终诊断意见
{'=' * 70}
{state['doctor_diagnosis']}

{'=' * 70}
💊 治疗建议
{'=' * 70}
{state['treatment_plan']}
"""

    if state.get("diagnosis_history") and len(state["diagnosis_history"]) > 1:
        advice += f"""
{'=' * 70}
📜 诊断历程
{'=' * 70}
本次诊疗经过了 {len(state['diagnosis_history'])} 个科室的专业评估：

"""

        for i, d in enumerate(state["diagnosis_history"]):
            timestamp = datetime.fromisoformat(d["timestamp"]).strftime("%H:%M:%S")
            advice += f"{i + 1}. {d['department']} ({timestamp})\n"

        advice += "\n这种多科室会诊模式可以为您提供更全面的医疗建议。\n"

    advice += f"""
{'=' * 70}
⚠️ 重要声明
{'=' * 70}

本系统仅供健康咨询参考，不能替代专业医生的诊断和治疗。
如有不适，请务必到正规医院就诊！

本次诊断使用了外部工具增强：
• Tavily Search - 搜索最新医疗信息
• Wikipedia - 获取权威医疗知识
• 人机协同 - 诊断过程由您确认

祝您早日康复！💪
{'=' * 70}
"""

    return {"medical_advice": advice}


# ========================================
# 路由函数
# ========================================

def route_to_doctor(state: MedicalConsultationState) -> Literal[
    "internal_medicine_doctor",
    "surgery_doctor",
    "dermatology_doctor",
    "general_practitioner"
]:
    """根据科室分类，路由到相应的专科医生"""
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


def route_after_confirmation(state: MedicalConsultationState) -> Literal[
    "internal_medicine_doctor",
    "surgery_doctor",
    "dermatology_doctor",
    "general_practitioner",
    "generate_treatment_plan"
]:
    """根据人工确认结果决定下一步"""
    if state.get("confirmation") == "re_diagnose":
        # 重新诊断，回到医生节点
        print(f"🔄 [路由器] 重新诊断，转诊到 {state['department']} 科")
        return route_to_doctor(state)
    else:
        # 确认诊断，继续生成治疗方案
        print(f"✅ [路由器] 诊断已确认，生成治疗方案")
        return "generate_treatment_plan"


# ========================================
# 图构建
# ========================================

def build_graph_with_tools():
    """构建集成外部工具和人机协同的医疗咨询图"""

    builder = StateGraph(MedicalConsultationState)

    # 添加节点
    builder.add_node("triage_nurse", triage_nurse)
    builder.add_node("search_web", search_web_medical)
    builder.add_node("search_wikipedia", search_wikipedia_medical)
    builder.add_node("internal_medicine_doctor", internal_medicine_doctor)
    builder.add_node("surgery_doctor", surgery_doctor)
    builder.add_node("dermatology_doctor", dermatology_doctor)
    builder.add_node("general_practitioner", general_practitioner)
    builder.add_node("human_confirmation", human_confirmation)
    builder.add_node("generate_treatment_plan", generate_treatment_plan)
    builder.add_node("format_medical_advice", format_medical_advice)

    # 构建工作流
    builder.add_edge(START, "triage_nurse")

    # 并行搜索
    builder.add_edge("triage_nurse", "search_web")
    builder.add_edge("triage_nurse", "search_wikipedia")

    # 搜索后路由到医生
    builder.add_conditional_edges(
        "search_web",
        route_to_doctor,
        ["internal_medicine_doctor", "surgery_doctor", "dermatology_doctor", "general_practitioner"]
    )

    builder.add_conditional_edges(
        "search_wikipedia",
        route_to_doctor,
        ["internal_medicine_doctor", "surgery_doctor", "dermatology_doctor", "general_practitioner"]
    )

    # 医生诊断后，进入人工确认
    builder.add_edge("internal_medicine_doctor", "human_confirmation")
    builder.add_edge("surgery_doctor", "human_confirmation")
    builder.add_edge("dermatology_doctor", "human_confirmation")
    builder.add_edge("general_practitioner", "human_confirmation")

    # 人工确认后的条件路由（支持循环）
    builder.add_conditional_edges(
        "human_confirmation",
        route_after_confirmation,
        ["internal_medicine_doctor", "surgery_doctor", "dermatology_doctor", "general_practitioner", "generate_treatment_plan"]
    )

    # 治疗方案和最终报告
    builder.add_edge("generate_treatment_plan", "format_medical_advice")
    builder.add_edge("format_medical_advice", END)

    # 编译图
    memory = MemorySaver()
    return builder.compile(checkpointer=memory)


# ========================================
# 主程序
# ========================================

def main():
    """主程序入口"""
    # 检查 OpenAI API Key
    if not os.environ.get("OPENAI_API_KEY"):
        print("\n❌ 未找到 OPENAI_API_KEY 环境变量")
        print("\n请先设置 API Key:")
        print("  export OPENAI_API_KEY='your-api-key-here'")
        print("\n或者在 .env 文件中配置:")
        print("  OPENAI_API_KEY=your-key-here")
        sys.exit(1)

    print("\n" + "=" * 70)
    print("🏥 智能诊疗助手 - 增强版（人机协同）")
    print("=" * 70)
    print("\n🔧 集成工具：")
    print("   • Tavily Search - 最新医疗信息搜索")
    print("   • Wikipedia - 权威医疗百科")
    print("   • 人机协同 - 诊断前需您确认")
    print("\n⚠️  重要声明：这是教学演示，不能替代真实医生！")
    print("=" * 70)

    # 检查 Tavily API Key
    if not TAVILY_API_KEY:
        print("\n💡 提示：未设置 TAVILY_API_KEY，网络搜索功能将受限\n")

    graph = build_graph_with_tools()

    print("\n请输入患者信息：")

    patient_name = input("姓名: ").strip()
    symptoms = input("症状: ").strip()

    if not patient_name or not symptoms:
        print("\n❌ 姓名和症状不能为空")
        sys.exit(1)

    initial_state = {
        "patient_name": patient_name,
        "symptoms": symptoms,
        "urgency_level": "",
        "department": "",
        "current_department": "",
        "web_search_results": [],
        "wikipedia_results": [],
        "doctor_diagnosis": "",
        "diagnosis_history": [],
        "confirmation": "",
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
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
