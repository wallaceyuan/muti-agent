"""
============================================
最小多智能体示例 - 智能客服系统
============================================
这是一个最简化的多智能体实现，帮助理解核心概念：

架构：
    用户输入 → 接待员 → 路由器 → 专家 → 响应生成
                          ↓
                       存储记忆
"""

import os
from typing import Literal, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import MemorySaver

# 加载 .env 文件
load_dotenv()

# 配置 OpenAI
openai_api_key = os.getenv("OPENAI_API_KEY")
openai_base_url = os.getenv("OPENAI_BASE_URL")  # 支持自定义 API 地址（代理）

# ========================================
# 1. 定义状态（数据传递的核心）
# ========================================
class CustomerServiceState(TypedDict):
    """客服系统状态管理"""
    question: str          # 用户问题
    category: str          # 问题分类
    expert_response: str   # 专家回复
    final_answer: str      # 最终答案
    conversation_history: list  # 对话历史（用于持久化）

# ========================================
# 2. 定义智能体节点
# ========================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=openai_api_key,
    base_url=openai_base_url
)

def receptionist_agent(state: CustomerServiceState) -> dict:
    """
    接待员智能体：负责问题分类
    类似医院的分诊台，判断用户需要哪种帮助
    """
    print("🎯 [接待员] 正在分析问题类型...")

    question = state["question"]

    # 简单的关键词分类（实际项目中可用 LLM）
    if any(word in question.lower() for word in ["价格", "多少钱", "费用"]):
        category = "pricing"
    elif any(word in question.lower() for word in ["技术", "bug", "错误", "问题"]):
        category = "technical"
    elif any(word in question.lower() for word in ["退款", "退货", "服务"]):
        category = "service"
    else:
        category = "general"

    print(f"   ✓ 分类结果: {category}")
    return {"category": category}


def pricing_expert(state: CustomerServiceState) -> dict:
    """定价专家：回答价格相关问题"""
    print("💰 [定价专家] 正在解答价格问题...")

    response = llm.invoke([
        SystemMessage(content="你是一位专业的定价顾问，请简洁地回答用户的价格问题。"),
        HumanMessage(content=state["question"])
    ])

    return {"expert_response": response.content}


def technical_expert(state: CustomerServiceState) -> dict:
    """技术专家：回答技术问题"""
    print("🔧 [技术专家] 正在分析技术问题...")

    response = llm.invoke([
        SystemMessage(content="你是一位技术支持专家，请提供专业的技术解决方案。"),
        HumanMessage(content=state["question"])
    ])

    return {"expert_response": response.content}


def service_expert(state: CustomerServiceState) -> dict:
    """服务专家：处理服务相关请求"""
    print("🤝 [服务专家] 正在处理服务请求...")

    response = llm.invoke([
        SystemMessage(content="你是一位客户服务专家，请友好地处理客户的服务请求。"),
        HumanMessage(content=state["question"])
    ])

    return {"expert_response": response.content}


def general_expert(state: CustomerServiceState) -> dict:
    """通用助手：处理一般性问题"""
    print("💬 [通用助手] 正在回答一般问题...")

    response = llm.invoke([
        SystemMessage(content="你是一位友好的客服助手，请帮助解答用户的问题。"),
        HumanMessage(content=state["question"])
    ])

    return {"expert_response": response.content}


def format_response(state: CustomerServiceState) -> dict:
    """响应生成器：整合专家回复为最终答案"""
    print("✨ [响应生成器] 正在生成最终答案...")

    final_answer = f"""
根据您的问题「{state['question']}」，我们的{state['category']}专家为您解答：

{state['expert_response']}

如有其他问题，欢迎继续咨询！
""".strip()

    return {"final_answer": final_answer}


# ========================================
# 3. 定义路由逻辑（条件边）
# ========================================

def route_to_expert(state: CustomerServiceState) -> Literal["pricing_expert", "technical_expert", "service_expert", "general_expert"]:
    """
    路由函数：根据问题分类，将任务路由到对应的专家
    这是 LangGraph 条件路由的核心
    """
    category = state["category"]
    print(f"🔀 [路由器] 将问题转发到 {category}_expert")

    if category == "pricing":
        return "pricing_expert"
    elif category == "technical":
        return "technical_expert"
    elif category == "service":
        return "service_expert"
    else:
        return "general_expert"


# ========================================
# 4. 构建工作流图
# ========================================

def build_customer_service_graph():
    """构建客服系统的工作流图"""

    # 创建状态图
    builder = StateGraph(CustomerServiceState)

    # 添加所有节点（智能体）
    builder.add_node("receptionist", receptionist_agent)
    builder.add_node("pricing_expert", pricing_expert)
    builder.add_node("technical_expert", technical_expert)
    builder.add_node("service_expert", service_expert)
    builder.add_node("general_expert", general_expert)
    builder.add_node("format_response", format_response)

    # 设置入口点
    builder.add_edge(START, "receptionist")

    # 添加条件边：接待员 → 路由 → 专家
    builder.add_conditional_edges(
        "receptionist",           # 源节点
        route_to_expert,          # 路由函数
        [                          # 可能的目标节点
            "pricing_expert",
            "technical_expert",
            "service_expert",
            "general_expert"
        ]
    )

    # 所有专家都流向响应生成器
    builder.add_edge("pricing_expert", "format_response")
    builder.add_edge("technical_expert", "format_response")
    builder.add_edge("service_expert", "format_response")
    builder.add_edge("general_expert", "format_response")

    # 响应生成后结束
    builder.add_edge("format_response", END)

    # 编译图（添加记忆持久化）
    memory = MemorySaver()
    return builder.compile(checkpointer=memory)


# ========================================
# 5. 运行示例
# ========================================

if __name__ == "__main__":
    # 构建图
    graph = build_customer_service_graph()

    print("=" * 60)
    print("🤖 智能客服系统 - 多智能体演示")
    print("=" * 60)
    print()

    # 测试用例
    test_questions = [
        "你们的产品价格是多少？",
        "我的系统出现了技术错误，怎么解决？",
        "我想申请退款"
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"\n{'='*60}")
        print(f"📞 用户问题 {i}: {question}")
        print(f"{'='*60}\n")

        # 初始状态
        initial_state = {
            "question": question,
            "category": "",
            "expert_response": "",
            "final_answer": "",
            "conversation_history": []
        }

        # 执行工作流
        config = {"configurable": {"thread_id": f"conversation_{i}"}}
        result = graph.invoke(initial_state, config)

        # 输出结果
        print("\n" + "="*60)
        print("✅ 最终答案:")
        print("="*60)
        print(result["final_answer"])
        print()

    print("\n🎉 所有测试完成！")
