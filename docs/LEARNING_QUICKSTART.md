# 快速开始：从零学习多Agent系统

## 📦 安装依赖

```bash
npm install
```

## 🎯 学习路径

### 第1课：最简单的系统 (step1-simple.js)

**学习目标：** 理解 Agent 的基本结构

**运行：**
```bash
npm run step1
```

**你会看到：**
```
🤖 Agent1: 正在处理...
   输入: hello world
   输出: HELLO WORLD
🤖 Agent2: 正在处理...
   输入: HELLO WORLD
   输出: 【HELLO WORLD】
✅ 最终结果: 【HELLO WORLD】
```

**关键点：**
- 每个 Agent 是一个函数，接收状态，返回更新的状态
- 使用 `addEdge` 连接 Agent，定义执行顺序
- START 和 END 标记流程的开始和结束

---

### 第2课：条件路由 (step2-routing.js)

**学习目标：** 根据情况选择不同的 Agent

**运行：**
```bash
npm run step2
```

**你会看到：**
```
🔍 分类器: 正在分析...
   文本: "hi"
   分类: short
🔀 路由器: category = "short"
   → 转到: handleShort
📝 短文本处理器: 正在工作...
```

**关键点：**
- 使用 `addConditionalEdges` 实现分支
- 路由函数返回目标 Agent 的名称
- 需要列出所有可能的目标

**修改练习：**
1. 改变分类阈值（比如改成 > 5）
2. 添加第三个分类（medium）

---

### 第3课：并行执行 (step3-parallel.js)

**学习目标：** 让多个 Agent 同时工作

**运行：**
```bash
npm run step3
```

**你会看到：**
```
🤖 Agent1 (任务A): 开始处理...
🤖 Agent2 (任务B): 开始处理...
   ← 注意：两个 Agent 同时开始！
📊 Agent3 (汇总): 正在合并结果...
```

**关键点：**
- START 连接多个节点 = 并行开始
- 多个节点连到同一个节点 = 自动等待全部完成
- 并行执行可以大大提高效率

**修改练习：**
1. 添加第三个并行任务
2. 调整延迟时间，观察并行效果

---

### 第4课：状态累积 (step4-accumulator.js)

**学习目标：** 多个 Agent 向同一个字段添加数据

**运行：**
```bash
npm run step4
```

**你会看到：**
```
🔤 Agent1 (拼写检查): 正在检查...
   发现: 1 个问题
📝 Agent2 (语法检查): 正在检查...
   发现: 1 个问题
🎨 Agent3 (风格检查): 正在检查...
   发现: 1 个建议

📊 Agent4 (汇总): 生成报告...
   共收集到 3 条发现
```

**关键点：**
- 使用 reducer 函数定义如何合并数据
- 返回新数组而不是修改原数组
- LangGraph 自动应用 reducer 累积数据

**reducer 函数详解：**
```javascript
findings: {
  value: (existing, newValue) => {
    // existing: 已有的数据
    // newValue: 新返回的数据
    return [...(existing || []), ...(newValue || [])];
  },
  default: () => []
}
```

**修改练习：**
1. 添加第四个检查（如：重复内容检查）
2. 改变累积方式（如：去重）

---

## 🎓 学习建议

### 第1遍：只看运行结果
```bash
npm run step1  # 看输出，理解流程
npm run step2  # 看输出，理解分支
npm run step3  # 看输出，理解并行
npm run step4  # 看输出，理解累积
```

### 第2遍：阅读代码
- 打开每个文件
- 找到 `async function` - 这是 Agent
- 找到 `builder.addNode` - 添加节点
- 找到 `builder.addEdge` - 连接节点
- 理解状态是如何传递的

### 第3遍：修改代码
- 改变输入值
- 添加新的 Agent
- 修改路由逻辑
- 观察效果

### 第4遍：自己写
根据模板，尝试写一个类似的小系统：
- 客户服务（投诉/咨询/建议分流）
- 文章处理（搜索/大纲/正文）
- 代码审查（安全/性能/风格）

---

## 📝 核心概念对照表

| 概念 | 代码 | 作用 |
|------|------|------|
| **状态** | `stateStructure` | Agent 之间传递的数据 |
| **Agent** | `async function` | 处理逻辑，返回新状态 |
| **节点** | `addNode(name, func)` | 把 Agent 注册到图中 |
| **边** | `addEdge(from, to)` | 定义执行顺序 |
| **条件边** | `addConditionalEdges` | 根据状态选择路径 |
| **路由函数** | `function(state) { return name }` | 决定下一步去哪 |
| **reducer** | `value: (old, new) => merged` | 定义数据累积方式 |

---

## ❓ 常见问题

**Q: 我改了代码但没效果？**
A: 确保重新运行了 `npm run stepX`

**Q: 报错 "Cannot find module"？**
A: 先运行 `npm install` 安装依赖

**Q: 怎么调试？**
A: 在 Agent 函数中添加 `console.log` 打印状态

**Q: Agent 执行顺序不对？**
A: 检查 `addEdge` 的连接顺序

**Q: 并行执行没效果？**
A: 确保多个节点都连到同一个汇聚节点

---

## 🚀 下一步

完成这4个课后，你可以：

1. **阅读完整的医疗系统代码** (`run_medical_system_with_tools.js`)
2. **尝试实现练习**（见 LEARNING_GUIDE.md）
3. **修改医疗系统** - 添加新的科室或功能
4. **设计自己的多Agent系统**

记住：从简单开始，逐步增加复杂度！

## 💡 编程口诀

```
1. 先定义状态 - Agent 之间传什么
2. 再写 Agent - 每个 Agent 做什么
3. 后连节点 - 用 addEdge 连起来
4. 最后运行 - invoke 传入初始状态
```
