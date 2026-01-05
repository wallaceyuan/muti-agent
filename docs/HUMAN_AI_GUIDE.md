# 人机协同功能说明

## 🎯 新增功能

在原有的医疗诊断系统中添加了**人机协同交互**功能，实现了：
1. **人工确认** - 诊断结果需用户确认后继续
2. **多科室会诊** - 可选择其他科室重新诊断
3. **诊断历史** - 查看所有科室的诊断意见

---

## 📊 新的工作流

```
                    START
                      ↓
                分诊护士评估
                      ↓
              ┌───────┴───────┐
              ↓               ↓
         Tavily搜索      Wikipedia搜索
              └───────┬───────┘
                      ↓
              专科医生诊断
                      ↓
           🤝 [人机协同节点]
                      │
        ┌─────────────┼─────────────┐
        │             │             │
    确认诊断        查看历史      重新诊断
        ↓             │             │
   生成治疗方案      ←┘       选择其他科室
        ↓                         ↓
   最终报告                  新的专科医生
                                    ↓
                             🤝 [再次确认]
                                    │
                            ┌───────┴───────┐
                            ↓               ↓
                        确认诊断         重新诊断（循环）
```

---

## 🔧 核心代码改动

### 1. 新增状态字段

```javascript
const stateStructure = {
  // ... 原有字段

  // 新增：当前诊断的科室
  currentDepartment: { value: null, default: () => "" },

  // 新增：诊断历史记录
  diagnosisHistory: { value: null, default: () => [] },

  // 新增：人工确认结果
  confirmation: { value: null, default: () => "" }
};
```

### 2. 人机协同节点

```javascript
async function humanConfirmation(state) {
  // 显示诊断结果
  console.log("🏥 诊断科室：", state.currentDepartment);
  console.log("📊 诊断意见：", state.doctorDiagnosis);

  // 显示诊断历史
  if (state.diagnosisHistory.length > 1) {
    console.log("📜 已诊断科室：", state.diagnosisHistory);
  }

  // 用户选择
  console.log("1. ✅ 确认诊断");
  console.log("2. 🔄 重新诊断");
  console.log("3. 📝 查看历史");

  const choice = await question("请选择 (1/2/3): ");

  if (choice === "1") {
    return { confirmation: "confirmed" };
  } else if (choice === "2") {
    return await selectOtherDepartment(state);
  } else {
    // 查看历史...
  }
}
```

### 3. 选择其他科室

```javascript
async function selectOtherDepartment(state) {
  // 获取已诊断的科室
  const diagnosed = new Set(
    state.diagnosisHistory.map(d => d.department)
  );

  // 显示可用科室，标记已诊断的
  console.log("可用科室：");
  console.log("1. 内科" + (diagnosed.has("内科") ? " ✓" : ""));
  console.log("2. 外科" + (diagnosed.has("外科") ? " ✓" : ""));
  // ...

  const choice = await question("请选择科室：");

  return {
    confirmation: "re_diagnose",
    department: selectedDepartment
  };
}
```

### 4. 条件路由

```javascript
function routeAfterConfirmation(state) {
  if (state.confirmation === "re_diagnose") {
    // 重新诊断，回到医生节点
    return routeToDoctor(state);
  } else {
    // 确认诊断，继续生成治疗方案
    return "generateTreatmentPlan";
  }
}
```

### 5. 诊断历史记录

```javascript
async function internalMedicineDoctor(state) {
  // ... 诊断逻辑

  // 记录到历史
  const diagnosisHistory = state.diagnosisHistory || [];
  diagnosisHistory.push({
    department: "内科",
    diagnosis: response.content,
    timestamp: new Date().toISOString()
  });

  return {
    doctorDiagnosis: response.content,
    diagnosisHistory,
    currentDepartment: "内科"
  };
}
```

---

## 🎮 使用示例

### 场景1：确认诊断

```
🤝 [人机协同] 请确认诊断结果
======================================================================

📋 患者：张三
🏥 诊断科室：内科

📊 诊断意见：
----------------------------------------------------------------------
根据您的症状（发烧、咳嗽、头痛），这很可能是上呼吸道感染...
----------------------------------------------------------------------

======================================================================
请选择：
  1. ✅ 确认诊断，继续生成治疗方案
  2. 🔄 不满意，选择其他科室重新诊断
  3. 📝 查看诊断历史
======================================================================

请输入选项 (1/2/3): 1

✅ 您已确认诊断，继续生成治疗方案...
```

### 场景2：重新诊断

```
请输入选项 (1/2/3): 2

======================================================================
🔄 请选择其他科室进行诊断
======================================================================

可用科室：
  1. 内科
  2. 外科
  3. 皮肤科
  4. 全科

已诊断过的科室：
   ✓ 内科

======================================================================

请输入科室编号 (1/2/3/4): 4

🔄 已选择全科，正在重新诊断...

👨‍⚕️ [全科医生] 进行综合评估...
```

### 场景3：多科室会诊

```
🤝 [人机协同] 请确认诊断结果
======================================================================

📋 患者：李四
🏥 诊断科室：皮肤科

📊 诊断意见：
----------------------------------------------------------------------
根据皮疹和瘙痒症状，可能是过敏性皮炎...
----------------------------------------------------------------------

📜 诊断历史（共 3 次诊断）：
   1. 内科 - 14:30:25
   2. 全科 - 14:32:10
   3. 皮肤科 - 14:34:05

======================================================================
```

---

## 📋 关键技术点

### 1. 诊断历史累积

```javascript
// 使用普通数组累积
diagnosisHistory: { value: null, default: () => [] }

// 每次诊断后 push
diagnosisHistory.push({
  department: "内科",
  diagnosis: "...",
  timestamp: "2025-01-05T14:30:00.000Z"
});
```

### 2. 条件路由回环

```javascript
// 人工确认后可能回到医生节点
builder.addConditionalEdges(
  "humanConfirmation",
  routeAfterConfirmation,
  [
    "internalMedicineDoctor",  // 重新诊断
    "surgeryDoctor",
    "dermatologyDoctor",
    "generalPractitioner",
    "generateTreatmentPlan"   // 确认后继续
  ]
);
```

### 3. 避免重复诊断

```javascript
// 记录已诊断的科室
const diagnosedDepartments = new Set();
state.diagnosisHistory.forEach(d => {
  diagnosedDepartments.add(d.department);
});

// 选择时提醒
if (diagnosedDepartments.has(selectedDepartment)) {
  console.log("⚠️ 该科室已诊断过");
  const retry = await question("是否继续？(y/n): ");
}
```

---

## 🎯 Graph 结构变化

### 原来的 Graph

```
医生诊断 → 治疗方案 → 最终报告
```

### 现在的 Graph

```
医生诊断 → 人工确认 → [条件路由]
                     ├─ 确认 → 治疗方案 → 最终报告
                     └─ 重新诊断 → 医生诊断 → 人工确认（循环）
```

---

## 💡 扩展思路

### 可以继续添加的功能

1. **诊断评分**
   - 让用户对每个科室的诊断打分
   - 优先推荐评分高的科室意见

2. **智能推荐**
   - 根据症状自动推荐应该看哪些科室
   - 避免用户手动选择

3. **诊断对比**
   - 并列显示不同科室的诊断意见
   - 标注相同点和不同点

4. **最终建议**
   - 整合所有科室意见
   - 给出综合建议

### 示例代码：智能推荐

```javascript
async function recommendDepartments(state) {
  const symptoms = state.symptoms;
  let recommendations = [];

  // 根据症状推荐科室
  if (symptoms.includes("发烧")) {
    recommendations.push("内科");
  }
  if (symptoms.includes("皮疹")) {
    recommendations.push("皮肤科");
  }
  // ...

  // 去重
  recommendations = [...new Set(recommendations)];

  console.log("💡 推荐科室：", recommendations.join(", "));

  return { recommendations };
}
```

---

## 🚀 运行

```bash
# 确保已安装依赖
npm install

# 设置环境变量
export OPENAI_API_KEY='your-key'

# 运行
node run_medical_system_with_tools.js
```

---

## 📝 总结

### 核心改变

1. **新增节点** - `humanConfirmation` 处理用户交互
2. **条件路由** - 根据用户选择决定下一步
3. **状态管理** - 记录诊断历史和确认结果
4. **循环机制** - 支持多次重新诊断

### 学到的概念

- ✅ 人机协同在 Agent 中的实现
- ✅ 条件路由实现循环
- ✅ 状态累积（诊断历史）
- ✅ 用户输入处理

### 适用场景

这种人机协同模式可以应用到：

- **客户服务** - 机器人回答不满意，转人工
- **代码审查** - 建议2-3个方案，人工选择
- **内容生成** - 生成多个版本，人工挑选
- **数据分析** - 多个分析角度，人工决策

**记住：人机协同 = AI 的高效 + 人的判断力** 🤖👨‍💼
