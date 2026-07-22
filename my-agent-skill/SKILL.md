---
name: system-team-agent
description: 分层多智能体系统开发规范 - 基于 LangGraph + MCP 协议的公司组织架构模拟
version: 2.0.0
author: SystemTeam
tags:
  - langgraph
  - multi-agent
  - mcp-protocol
  - team-architecture
  - componentized
---

# 分层多智能体系统开发规范

## 系统架构概述

本系统模拟公司组织架构，采用三层智能体设计：
- **CEO层**：任务分析与拆解
- **团队主管层**：专业技术方案制定
- **团队成员层**：具体执行与实现

### 核心组件

1. **LangGraph 工作流引擎**：管理智能体间的状态流转
2. **MCP (Model Context Protocol) 工具集**：提供文件系统、搜索等外部能力
3. **智谱 AI (ZhipuAI)**：底层大语言模型支持

## 智能体角色定义

### 1. CEO 节点 (ceo_node)

**职责**：
- 分析用户需求
- 任务拆解与分配
- 最终报告汇总

**工具使用策略**：
- 最小化原则：仅在需要查看代码结构时使用 `search_codebase` 或 `list_directory`
- 禁止修改文件

**输出格式**：
```json
{
  "project_overview": "项目概述",
  "tasks": {
    "tech_team": "技术团队任务",
    "dev_team": "开发团队任务",
    "business_team": "商业团队任务",
    "content_team": "内容团队任务"
  },
  "priority": "高/中/低",
  "notes": "注意事项"
}
```

### 2. 技术团队节点 (tech_team_node)

**职责**：
- 技术选型与架构设计
- 可行性评估
- 技术方案文档

**工具使用策略**：
- 只读访问：可读取 `requirements.txt`、`.env` 了解技术栈
- 禁止修改文件

**输出要求**：
- 技术选型及理由
- 系统架构设计
- 关键技术点
- 潜在挑战和解决方案
- 开发周期估算

### 3. 开发团队节点 (dev_team_node)

**职责**：
- 代码实现
- 功能开发
- 文件创建

**工具使用策略**：
- 完全访问权限
- 主要使用 `write_file` 创建代码文件
- 创建前先用 `read_file` 检查文件是否存在

**最佳实践**：
1. 创建新文件前先 `list_directory` 确认目录结构
2. 修改现有文件前先 `read_file` 获取当前内容
3. 批量创建文件时按依赖顺序进行
4. 代码必须完整、可直接运行
5. 包含必要的注释和使用说明

### 4. 商业团队节点 (business_team_node)

**职责**：
- 市场分析
- 竞品研究
- 商业模式设计

**工具使用策略**：
- 通常不需要调用工具
- 专注于分析和策略制定

**输出要求**：
- 市场规模和趋势
- 目标用户画像
- 竞品分析
- SWOT 分析
- 推广策略

### 5. 内容团队节点 (content_team_node)

**职责**：
- 文案创作
- 品牌故事设计
- 内容营销规划

**工具使用策略**：
- 只读访问：可读取项目文件了解产品特性
- 用于编写准确的文档和营销材料

**输出要求**：
- 产品定位和价值主张
- 核心卖点提炼
- 营销文案示例
- 内容营销计划

### 6. 协调器节点 (coordinator_node)

**职责**：
- 汇总各团队成果
- 生成最终报告
- 根据用户需求智能调整报告重点

**工具使用策略**：
- 不调用任何工具
- 纯文本整合与优化

**智能判断逻辑**：
- 检测代码关键词（"代码"、"实现"、"怎么写"等）
- 代码请求：以代码为核心，占80%篇幅
- 综合请求：平衡各团队内容，结构清晰

## MCP 工具使用规范

### 可用工具列表

#### 1. read_file
- **描述**：读取指定文件的内容
- **参数**：`file_path` (字符串)
- **返回**：`{success, file_path, content, size}` 或 `{success, error}`
- **适用场景**：查看现有代码、配置文件、文档

#### 2. write_file
- **描述**：写入内容到指定文件
- **参数**：`file_path` (字符串), `content` (字符串)
- **返回**：`{success, file_path, message, size}` 或 `{success, error}`
- **适用场景**：创建新文件、更新现有文件
- **注意**：自动创建不存在的目录

#### 3. list_directory
- **描述**：列出目录中的所有文件和子目录
- **参数**：`dir_path` (字符串)
- **返回**：`{success, directory, items, count}` 或 `{success, error}`
- **适用场景**：探索项目结构、确认文件位置

#### 4. search_codebase
- **描述**：在代码库中搜索包含特定内容的文件
- **参数**：`query` (字符串), `directory` (可选，默认".")
- **返回**：`{success, query, results, count}` 或 `{success, error}`
- **适用场景**：查找相关代码实现、了解功能位置

#### 5. analyze_text
- **描述**：分析文本的统计信息
- **参数**：`text` (字符串)
- **返回**：`{success, statistics: {characters, words, lines, avg_word_length}}`
- **适用场景**：文本质量评估、内容分析

### 工具调用精度策略

#### 1. 明确工具选择逻辑
在调用任何 MCP 工具前，必须明确说明：
1. 为什么选择这个工具
2. 预期得到什么结果
3. 如何使用返回的数据

**示例**：
```
我需要读取 main.py 文件来了解 CEO 节点的实现细节，
将使用 read_file 工具获取完整代码。
```

#### 2. 参数验证和标准化
调用工具前验证所有必需参数：
- [ ] 文件路径是否存在且格式正确
- [ ] 必填参数是否都已提供
- [ ] 参数类型是否符合要求
- [ ] 使用绝对路径或相对于项目根目录的路径

#### 3. 上下文感知的智能工具选择
根据当前任务阶段选择工具组合：

| 任务类型 | 推荐工具组合 |
|---------|------------|
| 代码生成 | `write_file`, `read_file` |
| 代码分析 | `read_file`, `search_codebase` |
| 项目探索 | `list_directory`, `read_file`, `search_codebase` |

#### 4. 顺序化工具调用
复杂任务分解为多个步骤：

**标准流程**：
```
探索 (list_directory) 
  → 定位 (search_codebase) 
  → 读取 (read_file) 
  → 修改 (write_file)
```

### 错误处理策略

#### 工具调用失败
- **重试策略**：最多重试2次，每次调整参数
- **降级方案**：
  - `write_file` 失败 → 检查目录是否存在并尝试创建
  - `read_file` 失败 → 使用 `list_directory` 确认文件路径
  - `search_codebase` 无结果 → 扩大搜索范围或调整关键词

#### 意图不明确
当用户意图不明确时，主动询问而非猜测：
- "您是想查看现有代码还是创建新文件？"
- "需要我搜索整个项目还是特定目录？"

## 状态管理规范

### AgentState 结构

```python
class AgentState(TypedDict):
    user_input: str                    # 用户原始输入
    task_breakdown: Dict[str, Any]     # CEO 分析结果
    tech_team_result: str              # 技术团队结果
    business_team_result: str          # 商业团队结果
    content_team_result: str           # 内容团队结果
    dev_team_result: str               # 开发团队结果
    final_report: str                  # 最终汇总报告
    messages: Annotated[List, operator.add]  # 对话历史
    current_stage: str                 # 当前执行阶段
```

### 状态流转规则

1. **入口**：`user_input` 初始化
2. **CEO 节点**：填充 `task_breakdown`
3. **并行团队节点**：各自填充对应结果字段
4. **协调器节点**：整合所有结果生成 `final_report`
5. **退出**：返回完整状态

### 消息累积机制

使用 `operator.add` 注解实现消息列表的自动累积：
```python
messages: Annotated[List, operator.add]
```

每个节点返回时追加自己的消息：
```python
return {
    "messages": [AIMessage(content="节点完成信息")]
}
```

## 工作流设计规范

### 图结构定义

```python
workflow = StateGraph(AgentState)

# 添加节点
workflow.add_node("ceo", ceo_node)
workflow.add_node("tech_team", tech_team_node)
workflow.add_node("dev_team", dev_team_node)
workflow.add_node("business_team", business_team_node)
workflow.add_node("content_team", content_team_node)
workflow.add_node("coordinator", coordinator_node)

# 设置入口
workflow.set_entry_point("ceo")

# 并行执行
workflow.add_edge("ceo", "tech_team")
workflow.add_edge("ceo", "dev_team")
workflow.add_edge("ceo", "business_team")
workflow.add_edge("ceo", "content_team")

# 汇聚到协调器
workflow.add_edge("tech_team", "coordinator")
workflow.add_edge("dev_team", "coordinator")
workflow.add_edge("business_team", "coordinator")
workflow.add_edge("content_team", "coordinator")

# 结束
workflow.add_edge("coordinator", END)
```

### 并行执行优势

- 四个团队节点同时执行，提高效率
- 各团队独立工作，互不干扰
- 协调器等待所有团队完成后统一汇总

## Prompt 优化指南

### 工具描述格式

使用详细模板提高 LLM 选择准确性：

```
- {tool_name}: {description}
  适用场景: {use_cases}
  参数: {parameters}
  返回值示例: {return_example}
```

### Few-Shot 示例

#### 场景1：用户要求创建 Flask 应用

**正确做法**：
1. `list_directory` 检查项目结构
2. `write_file` 创建 app.py
3. `write_file` 创建 requirements.txt
4. 返回创建的文件列表和使用说明

**错误做法**：
直接输出代码文本而不调用 `write_file` 工具

#### 场景2：用户询问某功能如何实现

**正确做法**：
1. `search_codebase` 搜索相关代码
2. `read_file` 读取关键文件
3. 基于实际代码给出建议

**错误做法**：
凭空生成可能与现有代码冲突的建议

## 性能优化建议

### 1. 减少冗余调用
- 避免重复读取同一文件
- 在状态中缓存已读取内容
- 如果已有足够信息回答问题，不必调用所有可能的工具

### 2. 批量操作
- 连续创建多个文件时，一次性规划好所有文件内容和路径
- 减少多次 I/O 操作的开销

### 3. 早期终止
- 检测到任务已完成时立即返回
- 避免不必要的后续节点执行

## 代码质量标准

### 文件组织

```
SystemTeam/
├── main.py              # 入口文件：交互系统
├── app.py               # Flask Web 服务
├── config.py            # LLM 配置和常量
├── state.py             # AgentState TypedDict 定义
├── workflow.py          # 工作流定义
├── mcp_tools.py         # MCP 工具集实现（面向对象注册模式）
├── nodes/               # 团队节点目录
│   ├── ceo_node.py      # CEO 任务分解
│   ├── tech_team_node.py   # 技术团队
│   ├── dev_team_node.py    # 开发团队
│   ├── business_team_node.py # 商业团队
│   ├── content_team_node.py  # 内容团队
│   └── coordinator_node.py   # CEO 汇总报告
├── my-agent-skill/      # Skill 配置
│   ├── SKILL.md         # 技能文档
│   ├── skill.json       # Skill 配置文件
│   └── scripts/         # 任务执行脚本
├── requirements.txt     # Python 依赖
└── .env                 # 环境变量配置
```

### 命名规范

- **节点函数**：`{team}_node` (如 `ceo_node`, `tech_team_node`)
- **路由函数**：`route_from_{source}` / `route_to_{target}`
- **状态字段**：snake_case (如 `task_breakdown`, `final_report`)
- **工具函数**：`{action}_{target}_tool` (如 `read_file_tool`)

### 注释要求

- 每个节点必须有清晰的 docstring 说明职责
- 关键逻辑添加行内注释
- Prompt 模板保持结构化，便于维护

## 交互式系统设计

### 对话循环

```python
async def chat_loop(self):
    while True:
        user_input = input("您: ").strip()
        
        if user_input.lower() in ['quit', 'exit', '退出']:
            break
        
        result = await self.process_request(user_input)
        self.display_report(result)
```

### 会话状态保持

- `conversation_history` 保存历史对话
- 每轮对话包含用户输入和完整结果
- 支持多轮连续对话和上下文管理

## 环境配置

### 必需环境变量

```bash
ZHIPUAI_API_KEY=your_api_key_here
LLM_MODEL=glm-4-flash
LLM_TEMPERATURE=0.5
```

### 依赖安装

```bash
pip install -r requirements.txt
```

### 运行方式

```bash
python main.py
```

## 扩展指南

### 添加新团队节点

1. 在 `nodes/` 目录创建新文件 `new_team_node.py`：
   ```python
   from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
   from langsmith import traceable

   from config import create_llm, emit_progress
   from state import AgentState

   llm = create_llm()

   def _llm_call(messages):
       for i in range(3):
           try:
               return llm.invoke(messages).content
           except Exception as e:
               if i == 2:
                   raise e
               import time
               time.sleep(4 * (i + 1))

   @traceable(name="新团队-任务")
   def new_team_node(state: AgentState) -> AgentState:
       user_input = state["user_input"]
       task_breakdown = state.get("task_breakdown", {})
       task = task_breakdown.get("tasks", {}).get("new_team", "任务描述")
       
       prompt = "角色定义和任务描述..."
       result = _llm_call([SystemMessage(content=prompt), HumanMessage(content=task)])
       
       emit_progress("team_done", "新团队完成", team="new_team")
       return {"new_team_result": result, "messages": [AIMessage(content="新团队完成")]}
   ```

2. 在 `state.py` 的 `AgentState` 中添加对应字段

3. 在 `workflow.py` 中导入并注册节点：
   ```python
   from nodes.new_team_node import new_team_node
   
   workflow.add_node("new_team", new_team_node)
   workflow.add_edge("ceo", "new_team")
   workflow.add_edge("new_team", "coordinator")
   ```

4. 更新 CEO 的 task_breakdown 格式

### 添加新 MCP 工具

1. 实现工具函数：
   ```python
   @traceable(name="MCP-新工具", run_type="tool")
   def new_tool_tool(param1: str, param2: int) -> Dict[str, Any]:
       try:
           # 实现逻辑
           return {"success": True, "result": ...}
       except Exception as e:
           return {"success": False, "error": str(e)}
   ```

2. 在 `mcp_tools.py` 末尾注册：
   ```python
   registry.register(
       "new_tool", 
       "工具描述", 
       {"param1": "参数说明", "param2": "参数说明"}, 
       new_tool_tool
   )
   ```

3. `get_mcp_tools_description()` 会自动包含新工具

## 常见问题

### Q1: JSON 解析失败怎么办？

A: 系统已内置容错机制：
1. 尝试从响应中提取 JSON 部分（正则匹配）
2. 如果仍失败，使用默认任务分解
3. 优化 Prompt，强调"只返回JSON，不要有其他文字"

### Q2: 如何调试某个节点？

A: 
1. 在节点函数中添加 `print` 语句
2. 检查返回的状态字段是否正确
3. 验证 `messages` 是否正确累积

### Q3: 并行执行会导致冲突吗？

A: 不会。LangGraph 的状态管理机制确保：
- 各节点接收相同的初始状态
- 节点返回值自动合并到状态中
- 使用 `operator.add` 安全累积消息列表

### Q4: 如何限制工具调用次数？

A: 在每个节点的 Prompt 中明确说明：
- 工具使用的场景和频率
- 优先使用已有信息
- 避免不必要的工具调用

## 最佳实践总结

1. **明确职责边界**：每个节点只做自己擅长的事
2. **工具调用精准**：先思考再调用，避免盲目使用
3. **状态管理清晰**：合理设计状态字段，避免冗余
4. **错误处理健壮**：每个工具调用都有容错机制
5. **Prompt 持续优化**：根据实际效果调整提示词
6. **代码可读性优先**：清晰的命名和注释胜过聪明但晦涩的代码
7. **测试驱动开发**：为关键节点编写单元测试
8. **文档同步更新**：代码变更时同步更新相关文档

## 参考资料

- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [Model Context Protocol 规范](https://modelcontextprotocol.io/)
- [智谱 AI API 文档](https://open.bigmodel.cn/dev/api)
- [LangChain Community 工具集](https://python.langchain.com/docs/integrations/tools/)

---

**版本**: 2.0.0  
**最后更新**: 2026-07-07  
**维护者**: SystemTeam

## 组件化重构说明

### 重构内容

1. **配置分离**: `config.py` 提取 LLM 配置、常量和进度队列管理
2. **状态定义**: `state.py` 独立定义 `AgentState` TypedDict
3. **节点模块化**: 每个团队节点独立为 `nodes/` 目录下的单个文件，便于维护和扩展
4. **工作流独立**: `workflow.py` 专门管理 LangGraph 工作流定义
5. **工具集面向对象**: `mcp_tools.py` 使用 `MCPTool` 和 `MCPToolRegistry` 类进行工具注册和管理
6. **入口精简**: `main.py` 仅保留交互系统和程序入口

### 优势

- **单一职责**: 每个文件只负责一个功能模块
- **易于维护**: 修改某个团队逻辑只需编辑对应文件
- **便于测试**: 可单独测试每个节点功能
- **扩展性强**: 添加新团队节点只需创建新文件并注册
- **代码清晰**: 文件结构一目了然，便于新开发者理解
