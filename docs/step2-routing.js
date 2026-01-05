/**
 * 第2课：条件路由
 * ============
 *
 * 目标：根据情况选择不同的 Agent
 *
 * 流程：分类器 → [如果长 → handleLong] / [如果短 → handleShort]
 */

import { StateGraph, START, END } from "@langchain/langgraph";

console.log("=== 第2课：条件路由 ===\n");

// ========== 1. 定义状态 ==========
const stateStructure = {
  text: { value: null, default: () => "" },
  category: { value: null, default: () => "" },
  result: { value: null, default: () => "" }
};

// ========== 2. 定义 Agent ==========

// Agent: 分类器 - 判断文本长短
async function classifier(state) {
  console.log("🔍 分类器: 正在分析...");
  console.log(`   文本: "${state.text}"`);
  console.log(`   长度: ${state.text.length}`);

  const isLong = state.text.length > 10;
  const category = isLong ? "long" : "short";

  console.log(`   分类: ${category}`);

  return { category };
}

// Agent: 处理长文本
async function handleLong(state) {
  console.log("📄 长文本处理器: 正在工作...");
  const shortened = state.text.substring(0, 10) + "...";
  const result = `长文本处理: ${shortened}`;
  console.log(`   结果: ${result}`);
  return { result };
}

// Agent: 处理短文本
async function handleShort(state) {
  console.log("📝 短文本处理器: 正在工作...");
  const result = `短文本处理: ${state.text}`;
  console.log(`   结果: ${result}`);
  return { result };
}

// ========== 3. 定义路由函数 ==========

// 根据分类结果决定下一步
function routeByCategory(state) {
  console.log(`🔀 路由器: category = "${state.category}"`);

  if (state.category === "long") {
    console.log(`   → 转到: handleLong\n`);
    return "handleLong";
  } else {
    console.log(`   → 转到: handleShort\n`);
    return "handleShort";
  }
}

// ========== 4. 构建工作流 ==========

const builder = new StateGraph({
  channels: stateStructure
});

builder.addNode("classifier", classifier);
builder.addNode("handleLong", handleLong);
builder.addNode("handleShort", handleShort);

builder.addEdge(START, "classifier");

// 关键：条件路由
// classifier 执行完后，根据 routeByCategory 的返回值选择路径
builder.addConditionalEdges(
  "classifier",           // 源节点
  routeByCategory,        // 路由函数
  ["handleLong", "handleShort"]  // 可能的目标节点
);

builder.addEdge("handleLong", END);
builder.addEdge("handleShort", END);

const graph = builder.compile();

// ========== 5. 测试 ==========

console.log("🚀 测试1 - 短文本:\n");

const result1 = await graph.invoke({
  text: "hi",
  category: "",
  result: ""
});

console.log(`\n结果: ${result1.result}\n`);
console.log("=".repeat(50) + "\n");

console.log("🚀 测试2 - 长文本:\n");

const result2 = await graph.invoke({
  text: "this is a very long text",
  category: "",
  result: ""
});

console.log(`\n结果: ${result2.result}\n`);
console.log("=".repeat(50));
