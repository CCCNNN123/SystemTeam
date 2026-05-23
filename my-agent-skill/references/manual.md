# 分层多智能体系统 - 完整使用手册

## 目录

1. [系统介绍](#系统介绍)
2. [快速开始](#快速开始)
3. [架构详解](#架构详解)
4. [核心组件](#核心组件)
5. [高级用法](#高级用法)
6. [故障排查](#故障排查)
7. [性能优化](#性能优化)
8. [扩展开发](#扩展开发)

---

## 系统介绍

### 什么是分层多智能体系统？

这是一个基于 LangGraph 和 MCP (Model Context Protocol) 构建的多智能体协作系统，模拟真实公司的组织架构：

```
┌─────────────────────────────────────┐
│           CEO (顶层主管)              │
│   负责任务分析、拆解和最终汇总         │
└──────────────┬──────────────────────┘
               │
       ┌───────┴────────┐
       │                │
┌──────▼──────┐  ┌─────▼────────┐
│ 技术团队     │  │ 开发团队      │
│ (架构设计)   │  │ (代码实现)    │
└─────────────┘  └──────────────┘
       │                │
┌──────▼──────┐  ┌─────▼────────┐
│ 商业团队     │  │ 内容团队      │
│ (市场分析)   │  │ (文案创作)    │
└─────────────┘  └──────────────┘
       │                │
       └───────┬────────┘
               │
┌──────────────▼──────────────┐
│     Coordinator (协调器)     │
│   汇总所有团队成果生成报告     │
└─────────────────────────────┘
```

### 核心特性

- **分层架构**：清晰的职责划分，模拟真实团队协作
- **并行执行**：四个专业团队同时工作，提高效率
- **MCP 工具集成**：支持文件系统操作、代码搜索等外部能力
- **智能路由**：根据用户需求自动调整报告重点
- **会话保持**：支持多轮对话和上下文管理
- **容错机制**：完善的错误处理和降级策略

### 适用场景

- 项目方案设计与评估
- 技术架构咨询
- 产品需求分析
- 商业模式策划
- 代码生成与实现
- 内容营销规划

---

## 快速开始

### 环境要求

- Python 3.9+
- 智谱 AI API Key

### 安装步骤

#### 1. 克隆或下载项目

```bash
cd E:\AI学习\SystemTeam
```

#### 2. 安装依赖

```bash
pip install -r requirements.txt
```

#### 3. 配置环境变量

创建 `.env` 文件（如果不存在）：

```bash
ZHIPUAI_API_KEY=your_api_key_here
LLM_MODEL=glm-4-flash
LLM_TEMPERATURE=0.5
```

获取 API Key：访问 [智谱 AI 开放平台](https://open.bigmodel.cn/)

#### 4. 运行系统

**交互式模式**：
```bash
python main.py
```

**编程方式**：
```python
import asyncio
from main import InteractiveAgentSystem

async def main():
    system = InteractiveAgentSystem()
    result = await system.process_request("创建一个待办事项应用")
    print(result["final_report"])

asyncio.run(main())
```

**使用执行脚本**：
```bash
# 单任务
python .lingma/scripts/execute_task.py "设计一个电商网站" --output report.md

# 批量任务
python .lingma/scripts/execute_task.py --batch "任务1" "任务2" --output-dir results
```

### 第一个示例

启动系统后，输入：

```
您: 创建一个简单的博客系统
```

系统将自动：
1. CEO 分析需求并拆解任务
2. 四个团队并行工作
3. 协调器汇总生成完整方案
4. 输出包含技术方案、代码实现、商业分析的综合报告

---

## 架构详解

### 状态管理 (AgentState)

系统的核心是 `AgentState`，它在整个工作流中传递和累积信息：

```python
class AgentState(TypedDict):
    user_input: str                    # 用户原始输入
    task_breakdown: Dict[str, Any]     # CEO 的任务分解结果
    tech_team_result: str              # 技术团队的方案
    dev_team_result: str               # 开发团队的代码
    business_team_result: str          # 商业团队的分析
    content_team_result: str           # 内容团队的文案
    final_report: str                  # 最终的汇总报告
    messages: Annotated[List, operator.add]  # 对话历史（自动累积）
    current_stage: str                 # 当前执行阶段
```

**关键设计**：
- `messages` 使用 `operator.add` 注解，实现自动累积
- 每个节点只需返回新增的消息，系统会自动合并
- 状态是不可变的，每次更新创建新副本

### 工作流图 (Workflow Graph)

LangGraph 使用有向图来定义智能体的执行流程：

```python
workflow = StateGraph(AgentState)

# 1. 添加节点（每个节点是一个函数）
workflow.add_node("ceo", ceo_node)
workflow.add_node("tech_team", tech_team_node)
workflow.add_node("dev_team", dev_team_node)
workflow.add_node("business_team", business_team_node)
workflow.add_node("content_team", content_team_node)
workflow.add_node("coordinator", coordinator_node)

# 2. 设置入口点
workflow.set_entry_point("ceo")

# 3. 定义边（控制流转）
workflow.add_edge("ceo", "tech_team")        # CEO → 技术团队
workflow.add_edge("ceo", "dev_team")         # CEO → 开发团队
workflow.add_edge("ceo", "business_team")    # CEO → 商业团队
workflow.add_edge("ceo", "content_team")     # CEO → 内容团队

workflow.add_edge("tech_team", "coordinator")      # 技术团队 → 协调器
workflow.add_edge("dev_team", "coordinator")       # 开发团队 → 协调器
workflow.add_edge("business_team", "coordinator")  # 商业团队 → 协调器
workflow.add_edge("content_team", "coordinator")   # 内容团队 → 协调器

workflow.add_edge("coordinator", END)        # 协调器 → 结束

# 4. 编译
app = workflow.compile()
```

**并行执行原理**：
- CEO 完成后，同时触发四个团队节点
- 每个团队独立执行，互不阻塞
- 协调器等待所有团队完成后才执行
- LangGraph 自动处理状态的合并

### 节点执行流程

每个节点遵循统一的模式：

```python
def team_node(state: AgentState) -> AgentState:
    # 1. 从状态中获取输入
    user_input = state["user_input"]
    task = state["task_breakdown"]["tasks"]["team_name"]
    
    # 2. 构建 Prompt
    system_prompt = "你是XXX，负责..."
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"任务: {task}")
    ]
    
    # 3. 调用 LLM
    response = llm.invoke(messages)
    result = response.content
    
    # 4. 返回更新的状态
    return {
        "team_result": result,
        "messages": [AIMessage(content=f"团队完成")]
    }
```

---

## 核心组件

### 1. CEO 节点 (ceo_node)

**位置**: `main.py` 第 55-147 行

**职责**:
- 理解用户需求
- 将大任务拆解为子任务
- 分配给四个专业团队
- 最终汇总报告

**工作流程**:
```
用户输入 
  ↓
分析需求类型（代码请求 vs 综合方案）
  ↓
生成任务分解 JSON
  ↓
分配给各团队
```

**JSON 输出格式**:
```json
{
  "project_overview": "项目概述",
  "tasks": {
    "tech_team": "技术团队的具体任务",
    "dev_team": "开发团队的具体任务",
    "business_team": "商业团队的具体任务",
    "content_team": "内容团队的具体任务"
  },
  "priority": "高/中/低",
  "notes": "注意事项"
}
```

**容错机制**:
1. 尝试直接解析 JSON
2. 失败则用正则提取 JSON 部分
3. 仍失败则使用默认任务分解

### 2. 技术团队节点 (tech_team_node)

**位置**: `main.py` 第 151-198 行

**职责**:
- 技术选型（框架、语言、数据库）
- 系统架构设计
- 可行性评估
- 风险识别

**输出结构**:
```
技术方案
├── 技术选型及理由
├── 系统架构设计
├── 关键技术点
├── 潜在挑战和解决方案
└── 开发周期估算
```

**工具使用**:
- 只读访问 `requirements.txt`、`.env`
- 不调用写操作工具

### 3. 开发团队节点 (dev_team_node)

**位置**: `main.py` 第 305-365 行

**职责**:
- 编写完整可运行的代码
- 实现核心功能
- 创建必要的文件
- 提供使用说明

**输出结构**:
```
代码实现
├── 后端代码（完整）
├── 前端代码（完整）
├── 数据库设计
├── 配置文件
├── 依赖说明
└── 运行指南
```

**工具使用策略**:
```python
# 1. 检查目录结构
list_directory_tool(".")

# 2. 读取现有文件（避免覆盖）
read_file_tool("existing_file.py")

# 3. 创建新文件
write_file_tool("new_file.py", code_content)
```

**最佳实践**:
- 代码必须完整，不要省略关键部分
- 多个文件时清晰标注文件名
- 包含必要的注释
- 确保可直接复制使用

### 4. 商业团队节点 (business_team_node)

**位置**: `main.py` 第 202-250 行

**职责**:
- 市场规模分析
- 目标用户画像
- 竞品研究
- 商业模式设计
- SWOT 分析
- 推广策略

**输出结构**:
```
商业分析报告
├── 市场规模和趋势
├── 目标用户画像
├── 竞品分析
├── 商业模式建议
├── SWOT 分析
└── 推广策略
```

**特点**:
- 通常不需要调用 MCP 工具
- 专注于分析和策略制定
- 基于市场常识和商业逻辑

### 5. 内容团队节点 (content_team_node)

**位置**: `main.py` 第 254-301 行

**职责**:
- 产品定位和价值主张
- 核心卖点提炼
- 营销文案创作
- 品牌故事设计
- 内容营销计划

**输出结构**:
```
内容方案
├── 产品定位和价值主张
├── 核心卖点提炼
├── 营销文案示例
├── 内容营销计划
└── 品牌故事框架
```

**工具使用**:
- 可读取项目文件了解产品特性
- 用于编写准确的文档和营销材料

### 6. 协调器节点 (coordinator_node)

**位置**: `main.py` 第 369-454 行

**职责**:
- 整合四个团队的成果
- 智能判断用户需求类型
- 生成最终报告

**智能判断逻辑**:
```python
code_keywords = ["代码", "实现", "怎么写", "如何写", "program", "code", "开发"]
is_code_request = any(keyword in user_input.lower() for keyword in code_keywords)

if is_code_request:
    # 以代码为核心，占80%篇幅
    prompt = "生成以代码为核心的技术方案报告..."
else:
    # 平衡各团队内容
    prompt = "生成综合项目方案报告..."
```

**报告类型**:

1. **代码导向报告**（检测到代码关键词）
   - 简要项目概述（1-2句话）
   - 核心技术方案（简洁）
   - 完整代码实现（重点，80%篇幅）
   - 运行和测试步骤
   - 其他说明（仅在有疑问时）

2. **综合方案报告**（默认）
   - 项目概述
   - 技术方案总结
   - 代码实现总结
   - 商业分析总结
   - 内容策略总结
   - 综合建议和行动计划

### 7. MCP 工具集 (mcp_tools.py)

**位置**: `mcp_tools.py`

**工具注册表**:
```python
MCP_TOOLS = {
    "read_file": {...},
    "write_file": {...},
    "list_directory": {...},
    "search_codebase": {...},
    "analyze_text": {...}
}
```

**调用方式**:
```python
# 在智能体中调用
result = call_mcp_tool("read_file", file_path="main.py")

if result["success"]:
    content = result["content"]
else:
    error = result["error"]
```

**工具详情**:

#### read_file
```python
result = call_mcp_tool("read_file", file_path="path/to/file.py")
# 返回: {"success": True, "file_path": "...", "content": "...", "size": 1234}
```

#### write_file
```python
result = call_mcp_tool("write_file", file_path="path/to/file.py", content="code...")
# 返回: {"success": True, "file_path": "...", "message": "文件写入成功", "size": 1234}
# 自动创建不存在的目录
```

#### list_directory
```python
result = call_mcp_tool("list_directory", dir_path=".")
# 返回: {"success": True, "directory": ".", "items": [...], "count": 10}
```

#### search_codebase
```python
result = call_mcp_tool("search_codebase", query="authentication", directory=".")
# 返回: {"success": True, "query": "...", "results": [...], "count": 5}
```

#### analyze_text
```python
result = call_mcp_tool("analyze_text", text="some text...")
# 返回: {"success": True, "statistics": {"characters": 100, "words": 20, ...}}
```

---

## 高级用法

### 1. 自定义智能体角色

添加新的团队节点：

```python
# 1. 定义新节点
def marketing_team_node(state: AgentState) -> AgentState:
    """市场营销团队"""
    user_input = state["user_input"]
    task = state["task_breakdown"]["tasks"].get("marketing_team", "")
    
    system_prompt = "你是市场营销总监..."
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"任务: {task}")
    ]
    
    response = llm.invoke(messages)
    result = response.content
    
    return {
        "marketing_team_result": result,
        "messages": [AIMessage(content="营销团队完成")]
    }

# 2. 在 AgentState 中添加字段
class AgentState(TypedDict):
    # ... 现有字段 ...
    marketing_team_result: str  # 新增

# 3. 注册到工作流
workflow.add_node("marketing_team", marketing_team_node)
workflow.add_edge("ceo", "marketing_team")
workflow.add_edge("marketing_team", "coordinator")

# 4. 更新 CEO 的 Prompt，包含新团队
```

### 2. 条件路由

根据任务类型动态选择团队：

```python
def route_from_ceo(state: AgentState) -> str:
    """智能路由"""
    tasks = state["task_breakdown"].get("tasks", {})
    
    if "tech_team" in tasks:
        return "tech_team"
    elif "dev_team" in tasks:
        return "dev_team"
    else:
        return "coordinator"

# 使用条件边
workflow.add_conditional_edges("ceo", route_from_ceo)
```

### 3. 循环工作流

支持迭代优化：

```python
def should_continue(state: AgentState) -> str:
    """判断是否需要继续优化"""
    quality_score = evaluate_quality(state["final_report"])
    
    if quality_score < 0.8:
        return "revise"
    else:
        return "end"

workflow.add_conditional_edges("coordinator", should_continue, {
    "revise": "ceo",  # 返回 CEO 重新优化
    "end": END
})
```

### 4. 流式输出

实时显示进度：

```python
async def process_with_stream(user_input: str):
    """流式处理"""
    initial_state = {...}
    
    async for event in app.astream(initial_state):
        for node_name, node_output in event.items():
            print(f"\n[{node_name}] 完成")
            
            if "messages" in node_output:
                for msg in node_output["messages"]:
                    print(f"  {msg.content[:100]}...")
```

### 5. 持久化检查点

保存和恢复状态：

```python
from langgraph.checkpoint.memory import MemorySaver

# 创建检查点保存器
checkpointer = MemorySaver()

# 编译时传入
app = workflow.compile(checkpointer=checkpointer)

# 使用线程 ID 保存状态
config = {"configurable": {"thread_id": "conversation_123"}}
result = await app.ainvoke(initial_state, config=config)

# 后续可以恢复
result = await app.ainvoke(None, config=config)
```

### 6. 批量处理

处理多个任务：

```python
async def batch_process(tasks: list):
    """批量处理"""
    system = InteractiveAgentSystem()
    results = []
    
    for task in tasks:
        result = await system.process_request(task)
        results.append({
            "task": task,
            "report": result["final_report"]
        })
        
        # 保存到文件
        save_report(task, result["final_report"])
    
    return results
```

---

## 故障排查

### 常见问题

#### 1. JSON 解析失败

**症状**:
```
JSON解析失败，尝试修复... 错误: Expecting value: line 1 column 1
```

**原因**:
- LLM 返回了非纯 JSON 内容
- 包含了额外的解释文字

**解决方案**:
1. 优化 Prompt，强调"只返回JSON，不要有其他文字"
2. 使用正则提取 JSON 部分（已内置）
3. 增加 few-shot 示例

**改进后的 Prompt**:
```python
system_prompt = """
请严格以JSON格式返回，注意：
- 所有字符串值必须用双引号包裹
- 不要包含换行符或特殊字符
- 确保 JSON 格式完全正确
- 只返回JSON，不要有其他文字

示例：
{"project_overview": "...", "tasks": {...}}
"""
```

#### 2. API 调用超时

**症状**:
```
TimeoutError: Request timed out
```

**原因**:
- 网络问题
- API 限流
- 响应过长

**解决方案**:
```python
# 增加超时时间
llm = ChatZhipuAI(
    api_key=os.getenv("ZHIPUAI_API_KEY"),
    model="glm-4-flash",
    temperature=0.5,
    request_timeout=60  # 增加到60秒
)

# 添加重试机制
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def invoke_llm(messages):
    return llm.invoke(messages)
```

#### 3. 文件写入权限错误

**症状**:
```
PermissionError: [Errno 13] Permission denied
```

**原因**:
- 目录不存在
- 权限不足

**解决方案**:
```python
# write_file_tool 已自动处理目录创建
def write_file_tool(file_path: str, content: str):
    directory = os.path.dirname(file_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)  # 自动创建目录
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
```

#### 4. 状态丢失

**症状**:
- 某个团队的结果为空
- 消息列表不完整

**原因**:
- 节点返回值格式错误
- 未正确使用 `operator.add`

**解决方案**:
```python
# 确保返回正确的格式
return {
    "team_result": result,  # 更新对应字段
    "messages": [AIMessage(content="...")]  # 消息必须是列表
}

# 检查 AgentState 定义
messages: Annotated[List, operator.add]  # 必须有这个注解
```

#### 5. 并行执行冲突

**症状**:
- 状态不一致
- 数据覆盖

**原因**:
- LangGraph 的状态管理机制确保不会冲突
- 但如果手动修改可能导致问题

**解决方案**:
- 不要手动修改状态
- 让 LangGraph 自动合并
- 使用不可变数据结构

### 调试技巧

#### 1. 添加日志

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def team_node(state: AgentState):
    logger.debug(f"Input state: {state.keys()}")
    
    # ... 处理逻辑 ...
    
    logger.debug(f"Output: {result[:100]}")
    return {"result": result}
```

#### 2. 可视化工作流

```python
# 生成工作流图
from langchain_core.runnables.graph import MermaidDrawMethod

graph = app.get_graph()
print(graph.draw_mermaid_png(draw_method=MermaidDrawMethod.API))
```

#### 3. 单步执行

```python
# 单独测试某个节点
test_state = {
    "user_input": "测试输入",
    "task_breakdown": {...},
    # ... 其他字段 ...
}

result = tech_team_node(test_state)
print(result)
```

#### 4. 检查点调试

```python
# 查看历史状态
checkpoints = checkpointer.list({"configurable": {"thread_id": "xxx"}})
for checkpoint in checkpoints:
    print(checkpoint)
```

---

## 性能优化

### 1. 减少 LLM 调用次数

**策略**:
- 缓存常见问题的答案
- 复用已有的分析结果
- 避免重复读取同一文件

**实现**:
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_llm_call(prompt: str):
    return llm.invoke([HumanMessage(content=prompt)])
```

### 2. 并行化 I/O 操作

**策略**:
- 同时读取多个文件
- 异步写入文件

**实现**:
```python
import asyncio

async def read_multiple_files(file_paths: list):
    tasks = [read_file_async(path) for path in file_paths]
    results = await asyncio.gather(*tasks)
    return results
```

### 3. 优化 Prompt 长度

**策略**:
- 移除冗余信息
- 使用缩写和模板
- 截断过长的上下文

**实现**:
```python
# 截断技术方案摘要
tech_summary = tech_result[:500] if len(tech_result) > 500 else tech_result

messages = [
    SystemMessage(content=system_prompt),
    HumanMessage(content=f"技术方案: {tech_summary}\n任务: {dev_task}")
]
```

### 4. 模型选择

**策略**:
- 简单任务使用轻量模型
- 复杂任务使用强大模型

**实现**:
```python
# 根据任务复杂度选择模型
if is_simple_task(user_input):
    model = "glm-4-flash"  # 快速、便宜
else:
    model = "glm-4-plus"   # 强大、准确

llm = ChatZhipuAI(model=model, ...)
```

### 5. 批处理

**策略**:
- 合并多个小请求
- 一次性处理批量任务

**实现**:
```python
# 批量创建文件
files_to_create = [
    ("file1.py", content1),
    ("file2.py", content2),
    ("file3.py", content3),
]

for file_path, content in files_to_create:
    write_file_tool(file_path, content)
```

### 6. 资源监控

**策略**:
- 监控 API 调用次数
- 跟踪响应时间
- 记录错误率

**实现**:
```python
import time
from collections import defaultdict

stats = defaultdict(list)

def track_performance(node_name: str):
    def decorator(func):
        def wrapper(*args, **kwargs):
            start = time.time()
            result = func(*args, **kwargs)
            duration = time.time() - start
            
            stats[node_name].append(duration)
            print(f"[{node_name}] 耗时: {duration:.2f}s")
            
            return result
        return wrapper
    return decorator

@track_performance("ceo_node")
def ceo_node(state: AgentState):
    # ...
```

---

## 扩展开发

### 1. 添加新的 MCP 工具

**步骤**:

1. 实现工具函数
```python
def send_email_tool(to: str, subject: str, body: str) -> Dict[str, Any]:
    """发送邮件"""
    try:
        # 邮件发送逻辑
        import smtplib
        # ...
        
        return {
            "success": True,
            "message": "邮件发送成功"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
```

2. 注册到 MCP_TOOLS
```python
MCP_TOOLS["send_email"] = {
    "name": "send_email",
    "description": "发送邮件通知",
    "parameters": {
        "to": "收件人邮箱",
        "subject": "邮件主题",
        "body": "邮件正文"
    },
    "function": send_email_tool
}
```

3. 更新描述函数
```python
def get_mcp_tools_description() -> str:
    # 自动包含新工具
    descriptions = []
    for name, tool in MCP_TOOLS.items():
        desc = f"- {name}: {tool['description']}\n"
        desc += f"  参数: {', '.join(tool['parameters'].keys())}\n"
        descriptions.append(desc)
    return "\n".join(descriptions)
```

4. 在 Prompt 中使用
```python
system_prompt = f"""
你可以使用以下工具：
{get_mcp_tools_description()}

当需要发送邮件通知时，使用 send_email 工具。
"""
```

### 2. 集成外部 API

**示例：集成天气 API**

```python
import requests

def get_weather_tool(city: str) -> Dict[str, Any]:
    """获取天气信息"""
    try:
        api_key = os.getenv("WEATHER_API_KEY")
        url = f"https://api.weather.com/v1/current?city={city}&key={api_key}"
        
        response = requests.get(url)
        data = response.json()
        
        return {
            "success": True,
            "city": city,
            "temperature": data["temp"],
            "condition": data["condition"]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# 注册
MCP_TOOLS["get_weather"] = {
    "name": "get_weather",
    "description": "查询指定城市的天气",
    "parameters": {"city": "城市名称"},
    "function": get_weather_tool
}
```

### 3. 自定义评估器

**评估生成质量**：

```python
def evaluate_report_quality(report: str) -> float:
    """评估报告质量（0-1）"""
    score = 0.0
    
    # 检查长度
    if len(report) > 1000:
        score += 0.3
    
    # 检查结构
    if "项目概述" in report and "技术方案" in report:
        score += 0.3
    
    # 检查代码块
    if "```" in report:
        score += 0.2
    
    # 检查可读性
    if report.count("\n\n") > 5:
        score += 0.2
    
    return min(score, 1.0)

# 在协调器中使用
quality = evaluate_report_quality(final_report)
if quality < 0.7:
    print("警告：报告质量较低，建议重新生成")
```

### 4. 插件系统

**设计插件接口**：

```python
from abc import ABC, abstractmethod

class AgentPlugin(ABC):
    """智能体插件基类"""
    
    @abstractmethod
    def name(self) -> str:
        pass
    
    @abstractmethod
    def process(self, state: AgentState) -> AgentState:
        pass

# 实现插件
class CodeFormatterPlugin(AgentPlugin):
    def name(self) -> str:
        return "code_formatter"
    
    def process(self, state: AgentState) -> AgentState:
        # 格式化代码
        dev_result = state.get("dev_team_result", "")
        formatted = format_code(dev_result)
        
        return {
            "dev_team_result": formatted
        }

# 插件管理器
class PluginManager:
    def __init__(self):
        self.plugins = []
    
    def register(self, plugin: AgentPlugin):
        self.plugins.append(plugin)
    
    def execute_all(self, state: AgentState) -> AgentState:
        for plugin in self.plugins:
            state = plugin.process(state)
        return state

# 使用
plugin_manager = PluginManager()
plugin_manager.register(CodeFormatterPlugin())

# 在协调器中应用插件
state = plugin_manager.execute_all(state)
```

### 5. Web 界面集成

**使用 Streamlit**：

```python
import streamlit as st
import asyncio

st.title("分层多智能体系统")

user_input = st.text_area("输入您的需求：")

if st.button("生成方案"):
    with st.spinner("正在分析..."):
        system = InteractiveAgentSystem()
        result = asyncio.run(system.process_request(user_input))
        
        st.markdown("## 最终报告")
        st.markdown(result["final_report"])
        
        # 下载按钮
        st.download_button(
            label="下载报告",
            data=result["final_report"],
            file_name="report.md",
            mime="text/markdown"
        )
```

运行：
```bash
pip install streamlit
streamlit run web_app.py
```

### 6. Docker 部署

**Dockerfile**：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]
```

构建和运行：
```bash
docker build -t system-team .
docker run -it --env-file .env system-team
```

---

## 附录

### A. 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| ZHIPUAI_API_KEY | 智谱 AI API Key | 必需 |
| LLM_MODEL | 使用的模型 | glm-4-flash |
| LLM_TEMPERATURE | 温度参数（0-1） | 0.5 |

### B. 依赖说明

| 包名 | 版本 | 用途 |
|------|------|------|
| langgraph | >=0.2.0 | 工作流引擎 |
| langchain | >=0.3.0 | LLM 抽象层 |
| langchain-community | >=0.3.0 | 社区工具集 |
| dashscope | >=1.20.0 | 智谱 AI SDK |
| pydantic | >=2.0.0 | 数据验证 |

### C. 文件结构

```
SystemTeam/
├── main.py                 # 主程序
├── mcp_tools.py            # MCP 工具集
├── requirements.txt        # 依赖列表
├── .env                    # 环境变量
├── .gitignore             # Git 忽略规则
├── .lingma/
│   ├── SKILL.md           # Skill 规范文档
│   ├── skill.json         # Skill 配置
│   ├── scripts/
│   │   └── execute_task.py  # 任务执行脚本
│   └── references/
│       └── manual.md      # 使用手册（本文件）
└── README.md              # 项目说明
```

### D. 常用命令

```bash
# 安装依赖
pip install -r requirements.txt

# 运行交互模式
python main.py

# 执行单个任务
python .lingma/scripts/execute_task.py "任务描述" --output report.md

# 批量执行
python .lingma/scripts/execute_task.py --batch "任务1" "任务2" --output-dir results

# 查看帮助
python .lingma/scripts/execute_task.py --help
```

### E. 参考资料

- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [LangChain 文档](https://python.langchain.com/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [智谱 AI API](https://open.bigmodel.cn/dev/api)
- [Python Asyncio](https://docs.python.org/3/library/asyncio.html)

---

**版本**: 1.0.0  
**最后更新**: 2026-05-13  
**维护者**: SystemTeam  
**许可证**: MIT
