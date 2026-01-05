# 多Agent系统学习路径

从零开始编写多Agent系统的完整学习指南

## 📚 学习阶段

### 阶段1️⃣：理解基础概念

先搞清楚这几个核心概念：

```
Agent（智能体）= 角色 + 工具 + 任务
    ↓
分诊护士 Agent → 角色：评估病情 → 工具：规则判断 → 任务：确定科室
内科医生 Agent → 角色：诊断疾病 → 工具：AI模型 → 任务：给出诊断
```

**关键点：**
- 每个 Agent 做一件事，做好一件事
- Agent 之间通过「状态」传递信息
- Graph 决定 Agent 的执行顺序

---

### 阶段2️⃣：最简单的示例

让我们从最简单的两个 Agent 开始：

```javascript
// 1. 定义状态（Agent 之间传递的数据）
const state = {
  input: "",      // 输入
  result: ""      // 处理结果
};

// 2. 定义第一个 Agent
async function agent1(state) {
  console.log("Agent1: 处理输入");
  return {
    result: state.input.toUpperCase()  // 转大写
  };
}

// 3. 定义第二个 Agent
async function agent2(state) {
  console.log("Agent2: 进一步处理");
  return {
    result: "【" + state.result + "】"  // 加括号
  };
}

// 4. 构建工作流
const builder = new StateGraph({
  channels: {
    input: { value: null, default: () => "" },
    result: { value: null, default: () => "" }
  }
});

builder.addNode("agent1", agent1);
builder.addNode("agent2", agent2);
builder.addEdge(START, "agent1");
builder.addEdge("agent1", "agent2");
builder.addEdge("agent2", END);

const graph = builder.compile();

// 5. 运行
const result = await graph.invoke({
  input: "hello",
  result: ""
});

console.log(result.result); // 输出: 【HELLO】
```

**这个例子展示了核心流程：**
1. 定义状态
2. 定义 Agent 函数
3. 添加节点
4. 连接边（定义顺序）
5. 编译运行

---

### 阶段3️⃣：添加条件路由

让工作流根据情况选择不同的 Agent：

```javascript
// 定义状态
const state = {
  text: "",
  category: "",  // 新增：分类结果
  result: ""
};

// Agent1: 分类
async function classifier(state) {
  const isLong = state.text.length > 10;
  return {
    category: isLong ? "long" : "short"
  };
}

// Agent2a: 处理长文本
async function handleLong(state) {
  return {
    result: "长文本处理: " + state.text.substring(0, 10) + "..."
  };
}

// Agent2b: 处理短文本
async function handleShort(state) {
  return {
    result: "短文本处理: " + state.text
  };
}

// 路由函数
function routeByCategory(state) {
  if (state.category === "long") {
    return "handleLong";
  } else {
    return "handleShort";
  }
}

// 构建图
const builder = new StateGraph({...});

builder.addNode("classifier", classifier);
builder.addNode("handleLong", handleLong);
builder.addNode("handleShort", handleShort);

builder.addEdge(START, "classifier");

// 条件路由：根据 category 选择不同路径
builder.addConditionalEdges(
  "classifier",
  routeByCategory,
  ["handleLong", "handleShort"]  // 可能的目标
);

builder.addEdge("handleLong", END);
builder.addEdge("handleShort", END);

const graph = builder.compile();

// 测试
const result1 = await graph.invoke({ text: "hello", category: "", result: "" });
console.log(result1.result); // 短文本处理: hello

const result2 = await graph.invoke({ text: "hello world this is a long text", category: "", result: "" });
console.log(result2.result); // 长文本处理: hello worl...
```

**关键点：**
- `addConditionalEdges` 实现分支
- 路由函数返回目标节点名称
- 需要列出所有可能的目标

---

### 阶段4️⃣：并行执行

让多个 Agent 同时工作：

```javascript
const state = {
  input: "",
  result1: "",
  result2: "",
  final: ""
};

// Agent1: 处理任务A
async function taskA(state) {
  return {
    result1: state.input.toUpperCase()
  };
}

// Agent2: 处理任务B（与 Agent1 并行）
async function taskB(state) {
  return {
    result2: state.input.toLowerCase()
  };
}

// Agent3: 汇总结果
async function summarize(state) {
  return {
    final: `大写: ${state.result1}, 小写: ${state.result2}`
  };
}

const builder = new StateGraph({...});

builder.addNode("taskA", taskA);
builder.addNode("taskB", taskB);
builder.addNode("summarize", summarize);

// 关键：一个节点连向多个节点 = 并行执行
builder.addEdge(START, "taskA");
builder.addEdge(START, "taskB");

// 汇聚
builder.addEdge("taskA", "summarize");
builder.addEdge("taskB", "summarize");

builder.addEdge("summarize", END);

const graph = builder.compile();

const result = await graph.invoke({
  input: "Hello",
  result1: "",
  result2: "",
  final: ""
});

console.log(result.final);
// 输出: 大写: HELLO, 小写: hello
```

**关键点：**
- 从 START 连到多个节点 = 并行开始
- 多个节点连到同一个节点 = 等待全部完成
- LangGraph 自动处理并行同步

---

### 阶段5️⃣：状态累积

多个 Agent 向同一个字段添加数据：

```javascript
const state = {
  findings: []  // 累积多个 Agent 的发现
};

// Agent1: 添加发现
async function agent1(state) {
  return {
    findings: ["Agent1 的发现"]
  };
}

// Agent2: 添加更多发现
async function agent2(state) {
  return {
    findings: ["Agent2 的发现"]
  };
}

// Agent3: 汇总
async function agent3(state) {
  return {
    summary: state.findings.join("; ")
  };
}

const builder = new StateGraph({
  channels: {
    findings: {
      // 关键：reducer 函数定义如何合并数据
      value: (existing, newValue) => {
        return [...(existing || []), ...(newValue || [])];
      },
      default: () => []
    },
    summary: { value: null, default: () => "" }
  }
});

builder.addNode("agent1", agent1);
builder.addNode("agent2", agent2);
builder.addNode("agent3", agent3);

// 并行执行
builder.addEdge(START, "agent1");
builder.addEdge(START, "agent2");
builder.addEdge("agent1", "agent3");
builder.addEdge("agent2", "agent3");
builder.addEdge("agent3", END);

const graph = builder.compile();

const result = await graph.invoke({ findings: [], summary: "" });
console.log(result.findings);
// 输出: ["Agent1 的发现", "Agent2 的发现"]
```

**关键点：**
- 使用 reducer 函数定义累积逻辑
- 返回新数组而不是修改原数组
- LangGraph 会自动应用 reducer

---

## 🎯 实战练习

### 练习1：客户服务系统

```
需求：
1. 接收用户消息
2. 判断类型（投诉/咨询/建议）
3. 分发给对应的 Agent 处理
4. 生成统一回复

提示：
- 使用条件路由
- 3个处理 Agent
- 1个汇总 Agent
```

### 练习2：文章生成系统

```
需求：
1. 接收主题
2. 并行执行：搜索资料 + 生成大纲
3. 基于搜索和大纲生成正文
4. 润色和排版

提示：
- 使用并行执行
- 2个搜索 Agent 并行
- 顺序执行后续步骤
```

### 练习3：代码审查系统

```
需求：
1. 接收代码
2. 并行执行：安全检查 + 性能分析 + 风格检查
3. 汇总所有问题
4. 生成审查报告

提示：
- 3个并行 Agent
- 使用状态累积
- 最后汇总
```

---

## 📝 编写模板

### 通用多Agent系统模板

```javascript
import { StateGraph, START, END } from "@langchain/langgraph";
import { MemorySaver } from "@langchain/langgraph";

// ========== 1. 定义状态 ==========
const stateStructure = {
  // 输入字段
  input: { value: null, default: () => "" },

  // 中间字段（可选）
  intermediate: { value: null, default: () => "" },

  // 累积字段（多个 Agent 添加数据）
  findings: {
    value: (x, y) => [...(x || []), ...(y || [])],
    default: () => []
  },

  // 输出字段
  output: { value: null, default: () => "" }
};

// ========== 2. 定义 Agent 函数 ==========
async function agent1(state) {
  // 处理逻辑
  return {
    intermediate: "处理结果",
    findings: ["发现1"]
  };
}

async function agent2(state) {
  // 处理逻辑
  return {
    findings: ["发现2"]
  };
}

async function agent3(state) {
  // 汇总逻辑
  return {
    output: `汇总: ${state.findings.join(", ")}`
  };
}

// ========== 3. 定义路由函数 ==========
function routeFunction(state) {
  // 根据状态决定下一步
  if (state.intermediate.includes("A")) {
    return "agent2";
  } else {
    return "agent3";
  }
}

// ========== 4. 构建图 ==========
const builder = new StateGraph({ channels: stateStructure });

// 添加节点
builder.addNode("agent1", agent1);
builder.addNode("agent2", agent2);
builder.addNode("agent3", agent3);

// 添加边
builder.addEdge(START, "agent1");

// 条件边
builder.addConditionalEdges(
  "agent1",
  routeFunction,
  ["agent2", "agent3"]
);

// 普通边
builder.addEdge("agent2", "agent3");
builder.addEdge("agent3", END);

// ========== 5. 编译和运行 ==========
const memory = new MemorySaver();
const graph = builder.compile({ checkpointer: memory });

// 执行
const result = await graph.invoke({
  input: "测试",
  intermediate: "",
  findings: [],
  output: ""
}, {
  configurable: { threadId: "session-1" }
});

console.log(result);
```

---

## 🚀 下一步建议

1. **复制模板** - 把上面的模板保存下来
2. **修改状态** - 根据你的需求定义状态
3. **实现 Agent** - 一个一个写 Agent 函数
4. **连接流程** - 用边把 Agent 连起来
5. **测试调试** - 用简单输入测试每个 Agent

从简单开始，逐步增加复杂度！

## 💡 常见模式

| 模式 | 使用场景 | 实现方式 |
|------|----------|----------|
| **顺序执行** | Agent 依次处理 | addEdge 链式连接 |
| **条件分支** | 根据情况选择 Agent | addConditionalEdges |
| **并行执行** | 多 Agent 同时工作 | 一对多 addEdge |
| **状态累积** | 收集多个结果 | 使用 reducer 函数 |
| **循环迭代** | 重复执行直到满足条件 | 条件边指回前面的节点 |
