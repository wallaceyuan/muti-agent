# 外部工具集成 - 完整指南

## 🎯 已完成集成

已成功为智能诊疗助手集成 **2 个外部工具**：

1. ✅ **Tavily Search** - 搜索最新医疗信息
2. ✅ **Wikipedia** - 获取权威医疗知识

---

## 📁 新增文件

| 文件 | 说明 | 用途 |
|------|------|------|
| **run_medical_system_with_tools.py** | 增强版系统 | 集成外部工具的医疗系统 |
| **TOOLS_INTEGRATION_GUIDE.md** | 工具集成指南 | 详细的配置和使用说明 |
| **requirements-medical-tools.txt** | 依赖列表 | 所需的 Python 包 |
| **.env.example** | 配置示例 | 环境变量模板 |
| **setup_and_run.sh** | 启动脚本 | 一键配置和运行 |

---

## 🚀 快速开始（3 步）

### 方式 1：使用启动脚本（推荐）

```bash
cd /Users/dfl/Documents/learn/Muti-Agent

# 运行启动脚本
./setup_and_run.sh
```

脚本会自动：
- ✅ 检查 Python 版本
- ✅ 创建虚拟环境
- ✅ 安装依赖
- ✅ 检查环境变量
- ✅ 启动系统

### 方式 2：手动配置

#### 步骤 1：安装依赖

```bash
pip install -r requirements-medical-tools.txt
```

#### 步骤 2：配置 API Keys

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env 文件
nano .env  # 或 vim .env
```

填入您的 API Keys：

```bash
# 必需
OPENAI_API_KEY=sk-your-key-here

# 推荐（免费 1000 次/月）
TAVILY_API_KEY=tvly-your-key-here
```

#### 步骤 3：运行系统

```bash
python run_medical_system_with_tools.py
```

---

## 🔑 获取 API Keys

### OpenAI API Key（必需）

1. 访问：https://platform.openai.com/api-keys
2. 登录或注册
3. 点击 "Create new secret key"
4. 复制 Key 并保存到 `.env` 文件

### Tavily API Key（推荐）

1. 访问：https://tavily.com/
2. 注册账号（免费）
3. 在 Dashboard 获取 API Key
4. 免费额度：1000 次搜索/月

---

## 📊 功能对比

| 特性 | 原版 | 增强版 |
|------|------|--------|
| **基础诊断** | ✅ | ✅ |
| **Tavily 搜索** | ❌ | ✅ |
| **Wikipedia** | ❌ | ✅ |
| **最新医疗信息** | ❌ | ✅ |
| **权威知识库** | ❌ | ✅ |
| **信息来源标注** | ❌ | ✅ |
| **诊断准确性** | ⭐⭐⭐ | ⭐⭐⭐⭐ |

---

## 💡 使用示例

### 交互式模式

```bash
python run_medical_system_with_tools.py

# 选择 1 (交互式)

# 输入信息
姓名: 张三
症状: 发烧、咳嗽、头痛，体温38.5度

# 观察输出
🏥 [分诊护士] 正在评估病情...
🔍 [Tavily搜索] 正在搜索最新医疗信息...
📚 [Wikipedia] 正在查询医疗百科...
🩺 [内科医生] 正在分析...
📋 [治疗方案] 正在制定...

# 查看诊断报告（包含搜索结果引用）
```

### 演示模式

```bash
python run_medical_system_with_tools.py

# 选择 2 (演示模式)

# 自动运行 3 个预设案例
# 观察 Tavily 和 Wikipedia 如何增强诊断
```

---

## 🔍 工具详解

### Tavily Search

**用途**：搜索最新的医疗信息

**搜索内容**：
- 最新的诊疗指南
- 药物使用建议
- 症状鉴别诊断
- 治疗方案进展

**优势**：
- ✅ 专为 AI 应用优化
- ✅ 返回结构化数据
- ✅ 包含答案摘要
- ✅ 实时信息

**代码示例**：
```python
from langchain_community.tools.tavily_search import TavilySearchResults

search = TavilySearchResults(max_results=3)
results = search.invoke("医学 症状 发热 诊断")
```

### Wikipedia

**用途**：查询权威医疗百科

**查询内容**：
- 疾病的权威定义
- 医学术语解释
- 标准治疗方法
- 病理生理知识

**优势**：
- ✅ 免费使用
- ✅ 无需 API Key
- ✅ 中文支持良好
- ✅ 权威可靠

**代码示例**：
```python
from langchain_community.document_loaders import WikipediaLoader

loader = WikipediaLoader(query="发热", load_max_docs=2, lang="zh")
docs = loader.load()
```

---

## 🎓 学习要点

### 1. 状态管理

```python
class State(TypedDict):
    # 使用 Annotated[list, add] 实现结果累加
    web_search_results: Annotated[list, add]
    wikipedia_results: Annotated[list, add]
```

### 2. 并行搜索

```python
# 两个搜索同时进行
builder.add_edge("triage_nurse", "search_web")
builder.add_edge("triage_nurse", "search_wikipedia")
```

### 3. 结果整合

```python
# 在医生节点中整合搜索结果
search_context = ""
if state.get("web_search_results"):
    search_context += "\n".join(state["web_search_results"])

# 传递给 LLM
response = llm.invoke([
    SystemMessage(content=search_context),
    HumanMessage(content=state["symptoms"])
])
```

---

## 🛠️ 故障排除

### 问题 1：Tavily 搜索失败

**错误**：`401 Unauthorized`

**原因**：API Key 无效或未设置

**解决**：
```bash
# 检查环境变量
echo $TAVILY_API_KEY

# 重新设置
export TAVILY_API_KEY="your-actual-key"
```

### 问题 2：Wikipedia 查询无结果

**原因**：关键词不匹配

**解决**：
```python
# 使用医学术语
keyword_mapping = {
    "发烧": "发热",
    "感冒": "上呼吸道感染"
}
```

### 问题 3：依赖安装失败

**解决**：
```bash
# 使用虚拟环境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-medical-tools.txt
```

---

## 📚 扩展建议

### 可添加的工具

1. **Bing Search** - 备用搜索引擎
2. **PubMed** - 医学文献数据库
3. **OpenWeatherMap** - 天气数据
4. **药物数据库 API** - 药物相互作用

### 实现示例

```python
from langchain_community.tools.bing_search import BingSearchResults

def search_bing(state):
    bing = BingSearchResults(api_key=os.getenv("BING_API_KEY"))
    results = bing.invoke(f"医疗 {state['symptoms']}")
    return {"bing_results": results}
```

---

## 🎯 下一步

### 基础练习
- [ ] 运行增强版系统
- [ ] 尝试不同的症状描述
- [ ] 对比原版和增强版的差异

### 进阶练习
- [ ] 添加新的搜索工具（如 Bing）
- [ ] 优化搜索查询构建
- [ ] 添加结果相关性过滤

### 高级练习
- [ ] 实现搜索结果缓存
- [ ] 添加搜索结果评分
- [ ] 实现多个工具的结果融合

---

## 📞 需要帮助？

**查看文档**：
- `TOOLS_INTEGRATION_GUIDE.md` - 详细的工具集成指南
- `MEDICAL_SYSTEM_GUIDE.md` - 医疗系统使用指南
- `README.md` - 项目总览

**运行测试**：
```bash
# 演示模式最安全
python run_medical_system_with_tools.py
# 选择 2
```

---

## 🎉 总结

通过本次集成，您学会了：

1. ✅ 如何集成外部工具到 LangGraph 系统
2. ✅ 如何使用 Tavily Search 搜索最新信息
3. ✅ 如何使用 Wikipedia 获取权威知识
4. ✅ 如何在多智能体系统中使用搜索结果
5. ✅ 如何配置和管理 API Keys

**核心要点**：
- 工具集成增强了智能体的能力
- 搜索结果需要整合到提示词中
- 并行搜索可以提高效率
- 始终标注信息来源

---

**立即开始体验！** 🚀

```bash
cd /Users/dfl/Documents/learn/Muti-Agent
./setup_and_run.sh
```

或手动运行：

```bash
python run_medical_system_with_tools.py
```
