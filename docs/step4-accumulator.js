/**
 * 第4课：状态累积
 * ============
 *
 * 目标：多个 Agent 向同一个字段添加数据
 *
 * 流程：START → [Agent1 + Agent2 + Agent3 并行] → 汇总 → END
 */

import { StateGraph, START, END } from "@langchain/langgraph";

console.log("=== 第4课：状态累积 ===\n");

// ========== 1. 定义状态 ==========
const stateStructure = {
  input: { value: null, default: () => "" },

  // 关键：使用 reducer 函数实现累积
  // reducer 函数定义了如何合并新旧值
  findings: {
    value: (existing, newValue) => {
      // 将新数组合并到现有数组
      return [...(existing || []), ...(newValue || [])];
    },
    default: () => []
  },

  summary: { value: null, default: () => "" }
};

// ========== 2. 定义 Agent ==========

// Agent 1: 检查拼写
async function spellingCheck(state) {
  console.log("🔤 Agent1 (拼写检查): 正在检查...");
  await new Promise(resolve => setTimeout(resolve, 300));

  const errors = ["拼写错误: 'teh' 应为 'the'"];
  console.log(`   发现: ${errors.length} 个问题`);

  // 返回要累积的数据
  return {
    findings: errors
  };
}

// Agent 2: 检查语法
async function grammarCheck(state) {
  console.log("📝 Agent2 (语法检查): 正在检查...");
  await new Promise(resolve => setTimeout(resolve, 300));

  const errors = ["语法错误: 主谓不一致"];
  console.log(`   发现: ${errors.length} 个问题`);

  return {
    findings: errors
  };
}

// Agent 3: 检查风格
async function styleCheck(state) {
  console.log("🎨 Agent3 (风格检查): 正在检查...");
  await new Promise(resolve => setTimeout(resolve, 300));

  const suggestions = ["风格建议: 句子过长，建议拆分"];
  console.log(`   发现: ${suggestions.length} 个建议`);

  return {
    findings: suggestions
  };
}

// Agent 4: 汇总报告
async function generateReport(state) {
  console.log("\n📊 Agent4 (汇总): 生成报告...");
  console.log(`   共收集到 ${state.findings.length} 条发现`);

  const report = "=== 审查报告 ===\n" +
                state.findings.map((f, i) => `${i + 1}. ${f}`).join("\n");

  console.log("   ✅ 报告生成完成\n");

  return {
    summary: report
  };
}

// ========== 3. 构建工作流 ==========

const builder = new StateGraph({
  channels: stateStructure
});

builder.addNode("spellingCheck", spellingCheck);
builder.addNode("grammarCheck", grammarCheck);
builder.addNode("styleCheck", styleCheck);
builder.addNode("generateReport", generateReport);

// 并行执行三个检查
builder.addEdge(START, "spellingCheck");
builder.addEdge(START, "grammarCheck");
builder.addEdge(START, "styleCheck");

// 等待所有检查完成后汇总
builder.addEdge("spellingCheck", "generateReport");
builder.addEdge("grammarCheck", "generateReport");
builder.addEdge("styleCheck", "generateReport");

builder.addEdge("generateReport", END);

const graph = builder.compile();

// ========== 4. 运行 ==========

console.log("🚀 开始运行（三个检查并行执行）...\n");

const startTime = Date.now();

const result = await graph.invoke({
  input: "This is a test document with some errors.",
  findings: [],
  summary: ""
});

const endTime = Date.now();

console.log("📄 最终报告:");
console.log(result.summary);
console.log(`\n⏱️  总耗时: ${endTime - startTime}ms`);
console.log("💡 三个 Agent 并行工作，节省了大量时间！\n");
console.log("=".repeat(50));
