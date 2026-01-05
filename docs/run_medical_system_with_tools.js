#!/usr/bin/env node
/**
 * 智能诊疗助手 - 集成外部工具版本 (JavaScript)
 * ========================================
 *
 * 新增功能：
 * ✅ Tavily Search - 搜索最新医疗信息
 * ✅ Wikipedia - 获取权威医疗知识
 * ✅ 人机协同 - 诊断前需人工确认
 * ✅ 多科室会诊 - 支持重新诊断
 *
 * 工作流程：
 * 患者症状 → 分诊护士 → 并行搜索 → 医生诊断 → [人工确认]
 *   ├─ 确认 → 治疗方案 → 最终报告
 *   └─ 不满意 → 选择其他科室 → 重新诊断 → [再次人工确认]
 */

import { ChatOpenAI } from "@langchain/openai";
import { StateGraph, START, END } from "@langchain/langgraph";
import { MemorySaver } from "@langchain/langgraph";
import { HumanMessage, SystemMessage } from "@langchain/core/messages";
import { TavilySearchResults } from "@langchain/community/tools/tavily_search";
import { WikipediaLoader } from "@langchain/community/document_loaders/web/wikipedia";
import dotenv from "dotenv";
import readline from "readline";

// 加载环境变量
dotenv.config();

// 创建 readline 接口用于用户输入
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

// 搜索工具配置
const TAVILY_API_KEY = process.env.TAVILY_API_KEY || "";

// 辅助函数：用户输入
function question(prompt) {
  return new Promise((resolve) => {
    rl.question(prompt, (answer) => {
      resolve(answer.trim());
    });
  });
}

// ========================================
// 初始化模型和工具
// ========================================

const llm = new ChatOpenAI({
  model: "gpt-4o-mini",
  temperature: 0
});

// 初始化搜索工具
const tavilySearch = new TavilySearchResults({
  maxResults: 3,
  searchDepth: "advanced",
  includeAnswer: true,
  includeRawContent: false
});

// ========================================
// 工具节点函数
// ========================================

/**
 * 使用 Tavily 搜索最新医疗信息
 */
async function searchWebMedical(state) {
  console.log("\n🔍 [Tavily搜索] 正在搜索最新医疗信息...");

  try {
    const symptoms = state.symptoms;
    const searchQuery = `医学 症状 ${symptoms} 诊断 治疗`;

    const searchResults = await tavilySearch.invoke(searchQuery);

    const formattedResults = [];
    for (let i = 0; i < searchResults.length; i++) {
      const result = searchResults[i];
      const title = result.title || "未知标题";
      const url = result.url || "";
      const content = result.content || "";

      const formatted = `
[网页 ${i + 1}] ${title}
URL: ${url}
内容: ${content.substring(0, 300)}...
`;
      formattedResults.push(formatted);
    }

    console.log(`   ✓ 找到 ${formattedResults.length} 条相关信息`);

    return {
      webSearchResults: [...(state.webSearchResults || []), ...formattedResults]
    };

  } catch (error) {
    console.log(`   ⚠️ 搜索失败: ${error.message}`);
    console.log(`   💡 使用 Tavily 需要设置 TAVILY_API_KEY`);
    return {
      webSearchResults: state.webSearchResults || []
    };
  }
}

/**
 * 使用 Wikipedia 查询权威医疗知识
 */
async function searchWikipediaMedical(state) {
  console.log("\n📚 [Wikipedia] 正在查询医疗百科...");

  try {
    const symptoms = state.symptoms;

    const keywordMapping = {
      "发烧": "发热",
      "咳嗽": "咳嗽",
      "头痛": "头痛",
      "胃痛": "胃痛",
      "皮疹": "皮疹",
      "骨折": "骨折",
      "过敏": "过敏",
      "外伤": "创伤"
    };

    const keywords = [];
    for (const [key, value] of Object.entries(keywordMapping)) {
      if (symptoms.includes(key)) {
        keywords.push(value);
      }
    }

    const searchKeywords = keywords.length > 0 ? keywords : [symptoms.substring(0, 5)];

    const allResults = [];
    for (let i = 0; i < Math.min(searchKeywords.length, 2); i++) {
      try {
        const keyword = searchKeywords[i];
        const loader = new WikipediaLoader({
          query: keyword,
          loadMaxDocs: 1,
          lang: "zh"
        });

        const docs = await loader.load();

        for (const doc of docs) {
          const source = doc.metadata.source || "Wikipedia";
          const content = doc.pageContent;

          const formatted = `
[百科] ${source}
${content.substring(0, 500)}...
`;
          allResults.push(formatted);
        }

      } catch (err) {
        continue;
      }
    }

    console.log(`   ✓ 查询到 ${allResults.length} 条百科信息`);

    return {
      wikipediaResults: [...(state.wikipediaResults || []), ...allResults]
    };

  } catch (error) {
    console.log(`   ⚠️ 百科查询失败: ${error.message}`);
    return {
      wikipediaResults: state.wikipediaResults || []
    };
  }
}

// ========================================
// 智能体节点函数
// ========================================

/**
 * 分诊护士 - 评估病情紧急程度和科室
 */
async function triageNurse(state) {
  console.log("\n🏥 [分诊护士] 正在评估病情...");

  await new Promise(resolve => setTimeout(resolve, 300));

  const symptoms = state.symptoms.toLowerCase();

  let urgencyLevel;
  if (["胸痛", "呼吸困难", "昏迷", "大出血", "严重过敏", "剧烈疼痛"].some(word => symptoms.includes(word))) {
    urgencyLevel = "🔴 高 - 建议立即就医";
  } else if (["发烧", "呕吐", "腹泻", "持续疼痛", "红肿"].some(word => symptoms.includes(word))) {
    urgencyLevel = "🟡 中 - 建议尽快就医";
  } else {
    urgencyLevel = "🟢 低 - 可预约就诊";
  }

  // 如果不是重新诊断，使用原逻辑
  let department;
  if (state.department && state.department !== "") {
    department = state.department;
  } else {
    if (["骨折", "外伤", "割伤", "扭伤", "脱臼"].some(word => symptoms.includes(word))) {
      department = "surgery";
    } else if (["皮疹", "湿疹", "过敏", "瘙痒", "痘痘", "皮炎"].some(word => symptoms.includes(word))) {
      department = "dermatology";
    } else if (["感冒", "咳嗽", "发烧", "头痛", "胃痛", "恶心", "腹泻"].some(word => symptoms.includes(word))) {
      department = "internal";
    } else {
      department = "general";
    }
  }

  console.log(`   ✓ 紧急程度: ${urgencyLevel}`);
  console.log(`   ✓ 科室分类: ${department}`);

  return {
    urgencyLevel,
    department
  };
}

/**
 * 内科医生 - 基于搜索结果进行诊断
 */
async function internalMedicineDoctor(state) {
  console.log("\n🩺 [内科医生] 正在分析...");

  let searchContext = "";
  if (state.webSearchResults && state.webSearchResults.length > 0) {
    searchContext += "\n【网络搜索结果】\n" + state.webSearchResults.join("\n");
  }

  if (state.wikipediaResults && state.wikipediaResults.length > 0) {
    searchContext += "\n【百科知识】\n" + state.wikipediaResults.join("\n");
  }

  let systemPrompt = `你是一位经验丰富的内科医生。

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

请用专业但易懂的语言回复，保持医者的关怀和严谨。`;

  if (searchContext) {
    systemPrompt += `\n\n${searchContext}\n\n请参考以上信息进行诊断。`;
  } else {
    systemPrompt += "\n\n（未获取到外部信息，基于一般医学知识分析）";
  }

  const response = await llm.invoke([
    new SystemMessage(systemPrompt),
    new HumanMessage(`患者症状：${state.symptoms}`)
  ]);

  // 记录诊断历史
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

/**
 * 外科医生 - 基于搜索结果评估外伤
 */
async function surgeryDoctor(state) {
  console.log("\n🔧 [外科医生] 正在评估...");

  let searchContext = "";
  if (state.webSearchResults && state.webSearchResults.length > 0) {
    searchContext += state.webSearchResults.join("\n");
  }
  if (state.wikipediaResults && state.wikipediaResults.length > 0) {
    searchContext += state.wikipediaResults.join("\n");
  }

  const systemPrompt = `你是一位专业的外科医生。

请评估外伤或外科问题：

评估要点：
1. 判断伤情严重程度
2. 提供紧急处理建议
3. 判断是否需要立即就医
4. 参考搜索结果中的专业信息

⚠️ 重要提醒：
- 对于严重外伤，强烈建议立即就医
- 提供实用的急救指导
- 强调专业医疗的重要性${searchContext ? `\n\n参考信息：${searchContext}` : ""}`;

  const response = await llm.invoke([
    new SystemMessage(systemPrompt),
    new HumanMessage(`患者症状：${state.symptoms}`)
  ]);

  const diagnosisHistory = state.diagnosisHistory || [];
  diagnosisHistory.push({
    department: "外科",
    diagnosis: response.content,
    timestamp: new Date().toISOString()
  });

  return {
    doctorDiagnosis: response.content,
    diagnosisHistory,
    currentDepartment: "外科"
  };
}

/**
 * 皮肤科医生 - 基于搜索结果分析皮肤问题
 */
async function dermatologyDoctor(state) {
  console.log("\n🧴 [皮肤科医生] 正在观察...");

  let searchContext = "";
  if (state.webSearchResults && state.webSearchResults.length > 0) {
    searchContext += state.webSearchResults.join("\n");
  }
  if (state.wikipediaResults && state.wikipediaResults.length > 0) {
    searchContext += state.wikipediaResults.join("\n");
  }

  const systemPrompt = `你是一位专业的皮肤科医生。

请分析皮肤问题：

分析要点：
1. 判断可能的皮肤问题类型
2. 分析可能的原因（过敏、感染等）
3. 建议合适的护理方法
4. 参考搜索结果中的皮肤科知识

⚠️ 重要提醒：
- 建议不要自行使用激素类药物
- 强调避免抓挠和刺激
- 提醒可能的传染性${searchContext ? `\n\n参考信息：${searchContext}` : ""}`;

  const response = await llm.invoke([
    new SystemMessage(systemPrompt),
    new HumanMessage(`患者症状：${state.symptoms}`)
  ]);

  const diagnosisHistory = state.diagnosisHistory || [];
  diagnosisHistory.push({
    department: "皮肤科",
    diagnosis: response.content,
    timestamp: new Date().toISOString()
  });

  return {
    doctorDiagnosis: response.content,
    diagnosisHistory,
    currentDepartment: "皮肤科"
  };
}

/**
 * 全科医生 - 基于搜索结果进行综合评估
 */
async function generalPractitioner(state) {
  console.log("\n👨‍⚕️ [全科医生] 进行综合评估...");

  let searchContext = "";
  if (state.webSearchResults && state.webSearchResults.length > 0) {
    searchContext += state.webSearchResults.join("\n");
  }
  if (state.wikipediaResults && state.wikipediaResults.length > 0) {
    searchContext += state.wikipediaResults.join("\n");
  }

  const systemPrompt = `你是一位经验丰富的全科医生。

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
- 建议系统性的检查${searchContext ? `\n\n参考信息：${searchContext}` : ""}`;

  const response = await llm.invoke([
    new SystemMessage(systemPrompt),
    new HumanMessage(`患者症状：${state.symptoms}`)
  ]);

  const diagnosisHistory = state.diagnosisHistory || [];
  diagnosisHistory.push({
    department: "全科",
    diagnosis: response.content,
    timestamp: new Date().toISOString()
  });

  return {
    doctorDiagnosis: response.content,
    diagnosisHistory,
    currentDepartment: "全科"
  };
}

// ========================================
// 人机协同节点
// ========================================

/**
 * 人工确认诊断结果
 */
async function humanConfirmation(state) {
  console.log("\n" + "=".repeat(70));
  console.log("🤝 [人机协同] 请确认诊断结果");
  console.log("=".repeat(70));

  console.log(`\n📋 患者：${state.patientName}`);
  console.log(`🏥 诊断科室：${state.currentDepartment}`);
  console.log(`\n📊 诊断意见：`);
  console.log("-".repeat(70));
  console.log(state.doctorDiagnosis);
  console.log("-".repeat(70));

  // 显示诊断历史
  if (state.diagnosisHistory && state.diagnosisHistory.length > 1) {
    console.log(`\n📜 诊断历史（共 ${state.diagnosisHistory.length} 次诊断）：`);
    state.diagnosisHistory.forEach((d, i) => {
      console.log(`   ${i + 1}. ${d.department} - ${new Date(d.timestamp).toLocaleTimeString()}`);
    });
  }

  console.log("\n" + "=".repeat(70));
  console.log("请选择：");
  console.log("  1. ✅ 确认诊断，继续生成治疗方案");
  console.log("  2. 🔄 不满意，选择其他科室重新诊断");
  console.log("  3. 📝 查看诊断历史");
  console.log("=".repeat(70));

  let choice = await question("\n请输入选项 (1/2/3): ");

  // 处理查看诊断历史
  while (choice === "3") {
    if (state.diagnosisHistory && state.diagnosisHistory.length > 0) {
      console.log("\n📜 详细诊断历史：\n");
      state.diagnosisHistory.forEach((d, i) => {
        console.log(`${"=".repeat(70)}`);
        console.log(`第 ${i + 1} 次诊断 - ${d.department}`);
        console.log(`时间: ${new Date(d.timestamp).toLocaleString()}`);
        console.log(`\n${d.diagnosis}`);
      });
      console.log(`${"=".repeat(70)}\n`);
    } else {
      console.log("\n暂无诊断历史\n");
    }

    console.log("请选择：");
    console.log("  1. ✅ 确认诊断，继续生成治疗方案");
    console.log("  2. 🔄 不满意，选择其他科室重新诊断");
    console.log("  3. 📝 查看诊断历史");

    choice = await question("\n请输入选项 (1/2/3): ");
  }

  if (choice === "1") {
    console.log("\n✅ 您已确认诊断，继续生成治疗方案...");
    return {
      confirmation: "confirmed"
    };
  } else if (choice === "2") {
    return await selectOtherDepartment(state);
  } else {
    console.log("\n⚠️  无效选项，默认确认诊断");
    return {
      confirmation: "confirmed"
    };
  }
}

/**
 * 选择其他科室重新诊断
 */
async function selectOtherDepartment(state) {
  const departmentMap = {
    "surgery": "外科",
    "dermatology": "皮肤科",
    "internal": "内科",
    "general": "全科"
  };

  // 获取已诊断过的科室
  const diagnosedDepartments = new Set();
  if (state.diagnosisHistory) {
    state.diagnosisHistory.forEach(d => {
      const deptCode = Object.keys(departmentMap).find(key => departmentMap[key] === d.department);
      if (deptCode) diagnosedDepartments.add(deptCode);
    });
  }

  console.log("\n" + "=".repeat(70));
  console.log("🔄 请选择其他科室进行诊断");
  console.log("=".repeat(70));

  console.log("\n可用科室：");
  console.log("  1. 内科");
  console.log("  2. 外科");
  console.log("  3. 皮肤科");
  console.log("  4. 全科");

  // 标记已诊断的科室
  if (diagnosedDepartments.size > 0) {
    console.log("\n已诊断过的科室：");
    diagnosedDepartments.forEach(dept => {
      console.log(`   ✓ ${departmentMap[dept]}`);
    });
  }

  console.log("=".repeat(70));

  const deptChoice = await question("\n请输入科室编号 (1/2/3/4): ");

  const newDepartmentMap = {
    "1": "internal",
    "2": "surgery",
    "3": "dermatology",
    "4": "general"
  };

  const selectedDepartment = newDepartmentMap[deptChoice];

  if (!selectedDepartment) {
    console.log("\n⚠️  无效选项，保持当前诊断");
    return {
      confirmation: "confirmed"
    };
  }

  if (diagnosedDepartments.has(selectedDepartment)) {
    console.log(`\n⚠️  ${departmentMap[selectedDepartment]} 已经诊断过了`);
    const retry = await question("是否仍要继续？(y/n): ");

    if (retry.toLowerCase() !== 'y') {
      return await selectOtherDepartment(state);
    }
  }

  console.log(`\n🔄 已选择 ${departmentMap[selectedDepartment]}，正在重新诊断...\n`);

  return {
    confirmation: "re_diagnose",
    department: selectedDepartment
  };
}

/**
 * 治疗方案 - 基于诊断结果制定方案
 */
async function generateTreatmentPlan(state) {
  console.log("\n📋 [治疗方案] 正在制定...");

  const hasSearchResults =
    (state.webSearchResults && state.webSearchResults.length > 0) ||
    (state.wikipediaResults && state.wikipediaResults.length > 0);

  const departmentMap = {
    "surgery": "外科",
    "dermatology": "皮肤科",
    "internal": "内科",
    "general": "全科"
  };

  let plan = `基于 ${departmentMap[state.department] || state.department} 科室的诊断：

${state.doctorDiagnosis}

建议：
1. 根据医生建议进行相应的检查
2. 按时用药，注意观察病情变化
3. 休息充足，保持良好的作息
4. 如症状加重，请及时复诊
`;

  // 如果有多次诊断，整合所有意见
  if (state.diagnosisHistory && state.diagnosisHistory.length > 1) {
    plan += `\n【多科室会诊意见】\n`;
    plan += `本次诊断经过了 ${state.diagnosisHistory.length} 个科室的专业评估：\n\n`;

    state.diagnosisHistory.forEach((d, i) => {
      plan += `${i + 1}. ${d.department}：已提供专业意见\n`;
    });

    plan += `\n综合以上科室的专业意见，建议您重点关注共性问题，`;
    plan += `并根据实际情况选择合适的就诊科室。\n`;
  }

  if (hasSearchResults) {
    plan += "\n💡 本诊断参考了最新的医疗信息和权威百科知识。";
  }

  plan += "\n\n⚠️ 以上建议仅供参考，请务必到正规医院进行专业诊疗！";

  return {
    treatmentPlan: plan
  };
}

/**
 * 最终建议 - 格式化输出完整报告
 */
async function formatMedicalAdvice(state) {
  const advice = `
${"=".repeat(70)}
🏥 智能诊疗报告 (增强版 - 人机协同)
${"=".repeat(70)}

👤 患者：${state.patientName}
📋 症状：${state.symptoms}

⚠️  紧急程度：${state.urgencyLevel}
🏥 建议科室：${state.currentDepartment}

🔍 信息来源：
${state.webSearchResults && state.webSearchResults.length > 0 ? `   ✓ Tavily 搜索: ${state.webSearchResults.length} 条` : "   ⚠️ Tavily 搜索失败（需设置 TAVILY_API_KEY）"}
${state.wikipediaResults && state.wikipediaResults.length > 0 ? `   ✓ Wikipedia: ${state.wikipediaResults.length} 条` : "   ⚠️ Wikipedia 查询无结果"}

${"=".repeat(70)}
📊 最终诊断意见
${"=".repeat(70)}
${state.doctorDiagnosis}

${"=".repeat(70)}
💊 治疗建议
${"=".repeat(70)}
${state.treatmentPlan}

${state.diagnosisHistory && state.diagnosisHistory.length > 1 ? `
${"=".repeat(70)}
📜 诊断历程
${"=".repeat(70)}
本次诊疗经过了 ${state.diagnosisHistory.length} 个科室的专业评估：

${state.diagnosisHistory.map((d, i) => `${i + 1}. ${d.department} (${new Date(d.timestamp).toLocaleTimeString()})`).join("\n")}

这种多科室会诊模式可以为您提供更全面的医疗建议。
` : ""}

${"=".repeat(70)}
⚠️ 重要声明
${"=".repeat(70)}

本系统仅供健康咨询参考，不能替代专业医生的诊断和治疗。
如有不适，请务必到正规医院就诊！

本次诊断使用了外部工具增强：
• Tavily Search - 搜索最新医疗信息
• Wikipedia - 获取权威医疗知识
• 人机协同 - 诊断过程由您确认

祝您早日康复！💪
${"=".repeat(70)}
`;

  return {
    medicalAdvice: advice
  };
}

// ========================================
// 路由函数
// ========================================

/**
 * 根据科室分类，路由到相应的专科医生
 */
function routeToDoctor(state) {
  const department = state.department;
  console.log(`🔀 [路由器] 将患者转诊到 ${department} 科`);

  const routeMap = {
    "internal": "internalMedicineDoctor",
    "surgery": "surgeryDoctor",
    "dermatology": "dermatologyDoctor",
    "general": "generalPractitioner"
  };

  return routeMap[department] || "generalPractitioner";
}

/**
 * 根据人工确认结果决定下一步
 */
function routeAfterConfirmation(state) {
  if (state.confirmation === "re_diagnose") {
    // 重新诊断，回到医生节点
    console.log(`🔄 [路由器] 重新诊断，转诊到 ${state.department} 科`);
    return routeToDoctor(state);
  } else {
    // 确认诊断，继续生成治疗方案
    console.log(`✅ [路由器] 诊断已确认，生成治疗方案`);
    return "generateTreatmentPlan";
  }
}

// ========================================
// 图构建
// ========================================

/**
 * 构建集成外部工具和人机协同的医疗咨询图
 */
function buildGraphWithTools() {
  const builder = new StateGraph({
    channels: {
      patientName: { value: null, default: () => "" },
      symptoms: { value: null, default: () => "" },
      urgencyLevel: { value: null, default: () => "" },
      department: { value: null, default: () => "" },
      currentDepartment: { value: null, default: () => "" },
      webSearchResults: {
        value: (x, y) => [...(x || []), ...(y || [])],
        default: () => []
      },
      wikipediaResults: {
        value: (x, y) => [...(x || []), ...(y || [])],
        default: () => []
      },
      doctorDiagnosis: { value: null, default: () => "" },
      diagnosisHistory: { value: null, default: () => [] },
      confirmation: { value: null, default: () => "" },
      treatmentPlan: { value: null, default: () => "" },
      medicalAdvice: { value: null, default: () => "" },
      medicalHistory: { value: null, default: () => [] }
    }
  });

  // 添加节点
  builder.addNode("triageNurse", triageNurse);
  builder.addNode("searchWeb", searchWebMedical);
  builder.addNode("searchWikipedia", searchWikipediaMedical);
  builder.addNode("internalMedicineDoctor", internalMedicineDoctor);
  builder.addNode("surgeryDoctor", surgeryDoctor);
  builder.addNode("dermatologyDoctor", dermatologyDoctor);
  builder.addNode("generalPractitioner", generalPractitioner);
  builder.addNode("humanConfirmation", humanConfirmation);
  builder.addNode("generateTreatmentPlan", generateTreatmentPlan);
  builder.addNode("formatMedicalAdvice", formatMedicalAdvice);

  // 构建工作流
  builder.addEdge(START, "triageNurse");

  // 并行搜索
  builder.addEdge("triageNurse", "searchWeb");
  builder.addEdge("triageNurse", "searchWikipedia");

  // 搜索后路由到医生
  builder.addConditionalEdges(
    "searchWeb",
    routeToDoctor,
    ["internalMedicineDoctor", "surgeryDoctor", "dermatologyDoctor", "generalPractitioner"]
  );

  builder.addConditionalEdges(
    "searchWikipedia",
    routeToDoctor,
    ["internalMedicineDoctor", "surgeryDoctor", "dermatologyDoctor", "generalPractitioner"]
  );

  // 医生诊断后，进入人工确认
  builder.addEdge("internalMedicineDoctor", "humanConfirmation");
  builder.addEdge("surgeryDoctor", "humanConfirmation");
  builder.addEdge("dermatologyDoctor", "humanConfirmation");
  builder.addEdge("generalPractitioner", "humanConfirmation");

  // 人工确认后的条件路由
  builder.addConditionalEdges(
    "humanConfirmation",
    routeAfterConfirmation,
    ["internalMedicineDoctor", "surgeryDoctor", "dermatologyDoctor", "generalPractitioner", "generateTreatmentPlan"]
  );

  // 治疗方案和最终报告
  builder.addEdge("generateTreatmentPlan", "formatMedicalAdvice");
  builder.addEdge("formatMedicalAdvice", END);

  // 编译图
  const memory = new MemorySaver();
  return builder.compile({ checkpointer: memory });
}

// ========================================
// 主程序入口
// ========================================

async function main() {
  // 检查 OpenAI API Key
  if (!process.env.OPENAI_API_KEY) {
    console.log("\n❌ 未找到 OPENAI_API_KEY 环境变量");
    console.log("\n请先设置 API Key:");
    console.log("  export OPENAI_API_KEY='your-api-key-here'");
    console.log("\n或者在 .env 文件中配置:");
    console.log("  OPENAI_API_KEY=your-key-here");
    process.exit(1);
  }

  console.log("\n" + "=".repeat(70));
  console.log("🏥 智能诊疗助手 - 增强版（人机协同）");
  console.log("=".repeat(70));
  console.log("\n🔧 集成工具：");
  console.log("   • Tavily Search - 最新医疗信息搜索");
  console.log("   • Wikipedia - 权威医疗百科");
  console.log("   • 人机协同 - 诊断前需您确认");
  console.log("\n⚠️  重要声明：这是教学演示，不能替代真实医生！");
  console.log("=".repeat(70));

  // 检查 Tavily API Key
  if (!TAVILY_API_KEY) {
    console.log("\n💡 提示：未设置 TAVILY_API_KEY，网络搜索功能将受限\n");
  }

  const graph = buildGraphWithTools();

  console.log("\n请输入患者信息：");

  const patientName = await question("姓名: ");
  const symptoms = await question("症状: ");

  if (!patientName || !symptoms) {
    console.log("\n❌ 姓名和症状不能为空");
    process.exit(1);
  }

  const initialState = {
    patientName,
    symptoms,
    urgencyLevel: "",
    department: "",
    currentDepartment: "",
    webSearchResults: [],
    wikipediaResults: [],
    doctorDiagnosis: "",
    diagnosisHistory: [],
    confirmation: "",
    treatmentPlan: "",
    medicalAdvice: "",
    medicalHistory: []
  };

  try {
    const config = { configurable: { threadId: `patient_${patientName}` } };
    const result = await graph.invoke(initialState, config);

    console.log("\n" + result.medicalAdvice);

  } catch (error) {
    console.log(`\n❌ 发生错误: ${error.message}`);
    console.error(error);
  } finally {
    rl.close();
  }
}

// 运行主程序
main().catch((error) => {
  console.error("Fatal error:", error);
  rl.close();
  process.exit(1);
});
