/**
 * 第3课：并行执行
 * ============
 *
 * 目标：让多个 Agent 同时工作，提高效率
 *
 * 流程：START → [Agent1 + Agent2 并行] → Agent3 (汇总) → END
 */

import { StateGraph, START, END } from "@langchain/langgraph";

console.log("=== 第3课：并行执行 ===\n");

// ========== 1. 定义状态 ==========
const stateStructure = {
  input: { value: null, default: () => "" },
  result1: { value: null, default: () => "" },
  result2: { value: null, default: () => "" },
  final: { value: null, default: () => "" }
};

// ========== 2. 定义 Agent ==========

// Agent 1: 任务A - 转大写
async function taskA(state) {
  console.log("🤖 Agent1 (任务A): 开始处理...");
  console.log(`   输入: ${state.input}`);

  // 模拟耗时操作
  await new Promise(resolve => setTimeout(resolve, 500));

  const result = state.input.toUpperCase();
  console.log(`   完成: ${result}`);

  return { result1: result };
}

// Agent 2: 任务B - 转小写
async function taskB(state) {
  console.log("🤖 Agent2 (任务B): 开始处理...");
  console.log(`   输入: ${state.input}`);

  // 模拟耗时操作
  await new Promise(resolve => setTimeout(resolve, 500));

  const result = state.input.toLowerCase();
  console.log(`   完成: ${result}`);

  return { result2: result };
}

// Agent 3: 汇总结果
async function summarize(state) {
  console.log("\n📊 Agent3 (汇总): 正在合并结果...");
  console.log(`   result1: ${state.result1}`);
  console.log(`   result2: ${state.result2}`);

  const final = `大写: [${state.result1}], 小写: [${state.result2}]`;

  console.log(`   汇总: ${final}\n`);

  return { final };
}

// ========== 3. 构建工作流 ==========

const builder = new StateGraph({
  channels: stateStructure
});

builder.addNode("taskA", taskA);
builder.addNode("taskB", taskB);
builder.addNode("summarize", summarize);

// 关键：并行执行
// START 同时连接到 taskA 和 taskB
builder.addEdge(START, "taskA");
builder.addEdge(START, "taskB");

// 关键：等待所有并行任务完成
// taskA 和 taskB 都连接到 summarize
// LangGraph 会自动等待两个任务都完成后再执行 summarize
builder.addEdge("taskA", "summarize");
builder.addEdge("taskB", "summarize");

builder.addEdge("summarize", END);

const graph = builder.compile();

// ========== 4. 运行 ==========

console.log("🚀 开始运行（并行执行）...\n");
console.log("⏱️  注意观察：Agent1 和 Agent2 会同时开始\n");

const startTime = Date.now();

const result = await graph.invoke({
  input: "Hello World",
  result1: "",
  result2: "",
  final: ""
});

const endTime = Date.now();

console.log("✅ 最终结果:");
console.log(result.final);
console.log(`\n⏱️  总耗时: ${endTime - startTime}ms`);
console.log("💡 如果顺序执行需要 1000ms，并行只需 500ms！\n");
console.log("=".repeat(50));
