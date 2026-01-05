# 智能诊疗助手 - JavaScript 版本

完整的 JavaScript (Node.js) 实现医疗诊断多智能体系统。

## 📦 安装依赖

### 1. 安装 Node.js 依赖

```bash
# 使用 npm
npm install

# 或使用 yarn
yarn install

# 或使用 pnpm
pnpm install
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# 必需：OpenAI API Key
OPENAI_API_KEY=your-openai-api-key

# 可选：Tavily API Key (用于网络搜索)
TAVILY_API_KEY=your-tavily-api-key
```

## 🚀 运行程序

### 方式一：使用 npm script

```bash
npm start
```

### 方式二：直接运行

```bash
node run_medical_system_with_tools.js
```

## 🎯 功能特性

### 核心功能

- ✅ **分诊护士** - 自动评估病情紧急程度和科室分类
- ✅ **并行搜索** - 同时使用 Tavily 和 Wikipedia 查询医疗信息
- ✅ **专科医生** - 内科、外科、皮肤科、全科四个专科
- ✅ **智能诊断** - 基于搜索结果的 AI 诊断
- ✅ **治疗方案** - 生成个性化治疗建议
- ✅ **完整报告** - 格式化的医疗咨询报告

### 两种模式

1. **交互式问诊** - 自由输入患者信息和症状
2. **演示模式** - 使用预设案例快速体验

## 📁 文件说明

| 文件 | 说明 |
|------|------|
| `run_medical_system_with_tools.js` | 主程序文件 |
| `package-medical-tools.json` | npm 依赖配置 |
| `.env` | 环境变量配置（需自行创建） |

## 🔧 技术栈

- **@langchain/langgraph** - 多智能体工作流编排
- **@langchain/openai** - OpenAI 模型集成
- **@langchain/community** - 社区工具（Tavily、Wikipedia）
- **Node.js** - 运行时环境（需要 >= 18.0.0）

## 🏥 Graph 工作流

```
START → 分诊护士 → [并行搜索] → 路由分发 → 专科医生 → 治疗方案 → 最终报告 → END
                    ↓          ↓
                Tavily    Wikipedia
```

## ⚠️ 重要声明

本系统仅供**教学演示**和**健康咨询参考**，不能替代专业医生的诊断和治疗。

如有不适，请务必到正规医院就诊！

## 📝 Python vs JavaScript 对照

| Python | JavaScript |
|--------|------------|
| `run_medical_system_with_tools.py` | `run_medical_system_with_tools.js` |
| `requirements-medical-tools.txt` | `package-medical-tools.json` |
| `python xxx.py` | `node xxx.js` |
| `pip install -r requirements.txt` | `npm install` |

## 🐛 常见问题

### Q: 提示找不到模块

```bash
# 重新安装依赖
rm -rf node_modules package-lock.json
npm install
```

### Q: OPENAI_API_KEY 未设置

确保在 `.env` 文件中配置了 API Key，或者在运行时设置：

```bash
OPENAI_API_KEY=your-key node run_medical_system_with_tools.js
```

### Q: Wikipedia 搜索失败

Wikipedia 中文资料可能有限，这是正常现象。系统会自动降级使用基础医学知识。

## 📚 扩展开发

### 添加新的专科医生

1. 在 `buildGraphWithTools` 中注册节点
2. 添加路由逻辑到 `routeToDoctor` 函数
3. 实现医生诊断函数

### 添加新的搜索工具

参考 `searchWebMedical` 和 `searchWikipediaMedical` 的实现模式。

## 📄 License

MIT
