# 外部工具集成指南

## 🎯 新增功能

已为智能诊疗助手集成两个强大的外部工具：

### 1. Tavily Search 🔍
- **功能**：搜索最新的医疗信息和治疗指南
- **特点**：专为 AI 应用优化，返回结构化的搜索结果
- **API**: https://tavily.com/

### 2. Wikipedia 📚
- **功能**：查询权威的医疗百科知识
- **特点**：免费的开放知识库，中文支持良好
- **API**: 通过 LangChain 集成，无需 API Key

---

## 🚀 快速开始

### 步骤 1：安装依赖

```bash
pip install langchain-community tavily-python
```

### 步骤 2：设置 API Keys

```bash
# OpenAI API Key（必需）
export OPENAI_API_KEY="your-openai-key"

# Tavily API Key（可选，但强烈推荐）
export TAVILY_API_KEY="your-tavily-key"
```

**获取 Tavily API Key**：
1. 访问 https://tavily.com/
2. 注册账号（免费额度：1000次搜索/月）
3. 在 Dashboard 获取 API Key
4. 设置环境变量

### 步骤 3：运行增强版系统

```bash
cd /Users/dfl/Documents/learn/Muti-Agent

python run_medical_system_with_tools.py
```

---

## 📊 工作流程对比

### 原版（无工具）

```
症状 → 分诊护士 → 医生（仅凭症状）→ 诊断
```

### 增强版（集成工具）

```
症状 → 分诊护士 → 并行搜索 → 医生（基于搜索结果）→ 诊断
                     ↓
            ┌────────┴────────┐
            ↓                 ↓
      Tavily Search    Wikipedia
      (最新信息)        (权威知识)
```

---

## 💡 代码详解

### 1. 状态定义（新增字段）

```python
class MedicalConsultationState(TypedDict):
    # ... 原有字段 ...

    # 新增：搜索结果
    web_search_results: Annotated[list, add]      # Tavily 搜索结果
    wikipedia_results: Annotated[list, add]       # Wikipedia 结果
```

**关键点**：
- 使用 `Annotated[list, add]` 实现结果的累加
- 多个节点可以向同一个字段添加结果

### 2. 工具初始化

```python
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.document_loaders import WikipediaLoader

# Tavily 搜索工具
tavily_search = TavilySearchResults(
    max_results=3,              # 最多返回3条结果
    search_depth="advanced",    # 深度搜索
    include_answer=True         # 包含答案摘要
)

# Wikipedia 加载器
wikipedia_loader = WikipediaLoader(
    query="",
    load_max_docs=2,            # 最多加载2篇文档
    lang="zh"                   # 中文内容
)
```

### 3. 搜索节点函数

```python
def search_web_medical(state: MedicalConsultationState) -> dict:
    """使用 Tavily 搜索最新医疗信息"""

    # 构建搜索查询
    symptoms = state["symptoms"]
    search_query = f"医学 症状 {symptoms} 诊断 治疗"

    # 执行搜索
    search_results = tavily_search.invoke(search_query)

    # 格式化结果
    formatted_results = []
    for result in search_results:
        title = result.get("title", "")
        url = result.get("url", "")
        content = result.get("content", "")

        formatted = f"""
[网页] {title}
URL: {url}
内容: {content[:300]}...
"""
        formatted_results.append(formatted)

    return {"web_search_results": formatted_results}
```

### 4. 医生节点使用搜索结果

```python
def internal_medicine_doctor(state: MedicalConsultationState) -> dict:
    """内科医生 - 基于搜索结果进行诊断"""

    # 整合搜索结果
    search_context = ""
    if state.get("web_search_results"):
        search_context += "\n【网络搜索结果】\n"
        search_context += "\n".join(state["web_search_results"])

    if state.get("wikipedia_results"):
        search_context += "\n【百科知识】\n"
        search_context += "\n".join(state["wikipedia_results"])

    # 构建提示词（包含搜索结果）
    system_prompt = f"""你是一位内科医生。

{search_context}

请基于以上信息进行诊断..."""

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"患者症状：{state['symptoms']}")
    ])

    return {"doctor_diagnosis": response.content}
```

---

## 📈 效果对比

### 场景：患者描述"发烧、咳嗽、头痛"

#### 原版输出

```
🩺 [内科医生] 正在分析...
根据症状"发烧、咳嗽、头痛"，可能是：
- 上呼吸道感染
- 流行性感冒
建议：休息、多喝水...
```

#### 增强版输出

```
🔍 [Tavily搜索] 正在搜索最新医疗信息...
   ✓ 找到 3 条相关信息

📚 [Wikipedia] 正在查询医疗百科...
   ✓ 查询到 2 条百科信息

🩺 [内科医生] 正在分析...
根据症状"发烧、咳嗽、头痛"，参考最新医疗指南：

【网络搜索结果】
- 2024年流感诊疗指南更新...
- 发热的分级处理建议...
- 咳嗽的鉴别诊断...

【百科知识】
- 发热（Fever）的医学定义...
- 上呼吸道感染的分类...

综合分析：
1. 可能是病毒性上呼吸道感染
2. 体温38.5度属于中度发热
3. 建议血常规检查确认病因
...
```

---

## 🛠️ 配置选项

### Tavily 搜索配置

```python
tavily_search = TavilySearchResults(
    max_results=3,              # 返回结果数量（1-10）
    search_depth="basic",        # "basic" 或 "advanced"
    include_answer=True,         # 是否包含AI生成的答案摘要
    include_raw_content=False,   # 是否包含原始HTML内容
    include_images=False,        # 是否包含图片
    include_image_descriptions=False
)
```

### Wikipedia 配置

```python
wikipedia_loader = WikipediaLoader(
    query="发热",               # 搜索关键词
    load_max_docs=2,            # 加载文档数量
    lang="zh",                  # 语言："zh"中文, "en"英文
    load_all_available_meta=False
)
```

---

## 🎓 进阶练习

### 练习 1：添加更多搜索来源

```python
def search_bing_medical(state):
    """使用 Bing 搜索作为补充"""
    from langchain_community.tools.bing_search import BingSearchResults

    bing = BingSearchResults(api_key=os.getenv("BING_API_KEY"))
    results = bing.invoke(f"医疗 {state['symptoms']}")
    return {"bing_search_results": results}
```

### 练习 2：添加医疗知识库

```python
def search_medical_database(state):
    """查询专业医疗数据库"""
    # 示例：PubMed、药物数据库等
    from langchain_community.utilities.pubmed import PubMedAPI

    pubmed = PubMedAPI()
    results = pubmed.query(state['symptoms'])
    return {"pubmed_results": results}
```

### 练习 3：添加天气数据

```python
def get_weather_data(state):
    """获取天气数据（某些症状与天气相关）"""
    from langchain_community.utilities.openweathermap import OpenWeatherMapAPIWrapper

    weather = OpenWeatherMapAPIWrapper()
    data = weather.run("Beijing")
    return {"weather_data": data}
```

---

## 🔧 故障排除

### 问题 1：Tavily 搜索失败

**错误信息**：`401 Unauthorized` 或 `API key invalid`

**解决方案**：
```bash
# 检查 API Key 是否设置
echo $TAVILY_API_KEY

# 如果为空，重新设置
export TAVILY_API_KEY="your-actual-key"

# 验证 API Key
curl -X POST https://api.tavily.com/search \
  -H "Authorization: Bearer $TAVILY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "max_results": 1}'
```

### 问题 2：Wikipedia 查询无结果

**原因**：症状描述太具体或关键词不匹配

**解决方案**：
```python
# 使用更通用的关键词
keyword_mapping = {
    "发烧": "发热",        # 使用医学术语
    "胃痛": "腹痛",
    "感冒": "上呼吸道感染"
}
```

### 问题 3：搜索结果影响诊断速度

**原因**：网络请求耗时

**解决方案**：
```python
# 使用并行搜索（当前已实现）
builder.add_edge("triage_nurse", "search_web")
builder.add_edge("triage_nurse", "search_wikipedia")
# 两个搜索同时进行
```

---

## 📊 工具对比

| 特性 | Tavily | Wikipedia | Bing | Google |
|------|--------|-----------|------|--------|
| **实时性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **权威性** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **免费额度** | 1000次/月 | 无限制 | 1000次/月 | 100次/天 |
| **医疗专业** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| **易用性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |

**推荐组合**：
- Tavily + Wikipedia（当前配置）
- 可选：添加专业医疗数据库

---

## 🎯 最佳实践

### 1. 搜索查询优化

```python
# ❌ 不好的查询
search_query = "我很难受"

# ✅ 好的查询
search_query = "医学 症状 发热 诊断 治疗"
```

### 2. 结果过滤

```python
# 只保留相关结果
relevant_results = []
for result in search_results:
    if any(keyword in result["content"] for keyword in ["医学", "医疗", "健康"]):
        relevant_results.append(result)
```

### 3. 来源标注

```python
# 在诊断中明确标注信息来源
diagnosis += f"\n\n📚 参考资料：\n"
diagnosis += f"- 网络搜索：{len(web_results)} 条\n"
diagnosis += f"- 百科知识：{len(wiki_results)} 条\n"
```

---

## 📚 相关资源

### Tavily 文档
- 官网：https://tavily.com/
- 文档：https://docs.tavily.com/
- Python SDK：https://github.com/tavily-ai/tavily-python

### Wikipedia 集成
- LangChain 文档：https://python.langchain.com/docs/integrations/tools/wikipedia/
- Wikipedia API：https://mediawiki.org/wiki/API:Main_page

### LangChain 工具
- 工具列表：https://python.langchain.com/docs/integrations/tools/
- 社区工具：https://python.langchain.com/docs/integrations/community/

---

## 🎉 总结

通过集成外部工具，智能诊疗助手现在可以：

1. ✅ 获取最新的医疗信息（Tavily）
2. ✅ 参考权威的医学知识（Wikipedia）
3. ✅ 提供更准确的诊断建议
4. ✅ 标注信息来源，增加可信度

**下一步**：
- 运行系统体验效果
- 尝试添加其他工具
- 优化搜索查询和结果过滤

---

**准备好了吗？现在就试试吧！**

```bash
cd /Users/dfl/Documents/learn/Muti-Agent
python run_medical_system_with_tools.py
```
