/**
 * 第1课：最简单的两个 Agent
 * ============================
 *
 * 目标：理解 Agent 的基本结构
 *
 * 流程：Agent1 (转大写) → Agent2 (加括号) → 结束
 */

import { StateGraph, START, END } from "@langchain/langgraph";

console.log("=== 第1课：最简单的多Agent系统 ===\n");

// ========== 1. 定义状态 ==========
// 状态是 Agent 之间传递的数据
const stateStructure = {
  input: { value: null, default: () => "" },
  result: { value: null, default: () => "" }
};

// ========== 2. 定义 Agent 函数 ==========

// Agent 1: 将文本转为大写
async function agent1(state) {
  console.log("🤖 Agent1: 正在处理...");
  console.log(`   输入: ${state.input}`);

  const uppercased = state.input.toUpperCase();

  console.log(`   输出: ${uppercased}`);

  // 返回更新的状态
  return {
    result: uppercased
  };
}

// Agent 2: 给文本加上括号
async function agent2(state) {
  console.log("🤖 Agent2: 正在处理...");
  console.log(`   输入: ${state.result}`);

  const bracketed = `【${state.result}】`;

  console.log(`   输出: ${bracketed}`);

  return {
    result: bracketed
  };
}

// ========== 3. 构建工作流 ==========

const builder = new StateGraph({
  channels: stateStructure
});

// 添加节点（Agent）
builder.addNode("agent1", agent1);
builder.addNode("agent2", agent2);

// 添加边（连接 Agent）
// START → agent1 → agent2 → END
builder.addEdge(START, "agent1");
builder.addEdge("agent1", "agent2");
builder.addEdge("agent2", END);

// 编译图
const graph = builder.compile();

// ========== 4. 运行 ==========

console.log("🚀 开始运行...\n");

const result = await graph.invoke({
  input: "hello world",
  result: ""
});

console.log("\n✅ 最终结果:");
console.log(result.result);
console.log("\n=", repeat(50), "=");

function repeat(char, times) {
  return char.repeat(times);
}
