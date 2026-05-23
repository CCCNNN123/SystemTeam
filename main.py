"""
分层多智能体系统 - 基于 LangGraph + MCP 协议
模拟公司组织架构：CEO -> 团队主管 -> 团队成员
"""

from typing import TypedDict, List, Dict, Any, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_community.chat_models import ChatZhipuAI
from langsmith import traceable
import operator
import json
import asyncio
import os
from dotenv import load_dotenv
from mcp_tools import call_mcp_tool, get_mcp_tools_description

# 加载环境变量
load_dotenv()


# LLM 配置
llm = ChatZhipuAI(
    api_key=os.getenv("ZHIPUAI_API_KEY"),
    model=os.getenv("LLM_MODEL", "glm-4-flash"),
    temperature=float(os.getenv("LLM_TEMPERATURE", "0.5")),
    request_timeout=120  # 增加超时时间到 120 秒
)


# 状态定义
class AgentState(TypedDict):
    """系统状态"""
    # 用户原始输入
    user_input: str
    
    # CEO 分析结果
    task_breakdown: Dict[str, Any]
    
    # 各团队的工作结果
    tech_team_result: str
    business_team_result: str
    content_team_result: str
    dev_team_result: str
    
    # 最终汇总报告
    final_report: str
    
    # 对话历史（用于流式交互）
    messages: Annotated[List, operator.add]
    
    # 当前执行阶段
    current_stage: Annotated[str, lambda x, y: y]


# CEO 节点（顶层主管）
@traceable(name="CEO-任务分析与分解", run_type="chain")
def ceo_node(state: AgentState) -> AgentState:
    """
    CEO 负责任务分析和拆解
    将用户需求分解为多个子任务，分配给不同团队
    """
    print("\n")
    print("CEO 正在分析任务...")
    print("\n")
    
    user_input = state["user_input"]
    
    system_prompt = f"""你是一个经验丰富的公司CEO，擅长战略规划和任务分解。
你的职责是：
1. 分析用户的需求和项目目标
2. 将大任务拆解成具体的子任务
3. 识别需要哪些专业团队参与
4. 为每个团队分配明确的任务

你可以使用以下 MCP 工具来辅助决策：
{get_mcp_tools_description()}

请严格以JSON格式返回任务分解结果，注意：
- 所有字符串值必须用双引号包裹
- 不要包含换行符或特殊字符
- 确保 JSON 格式完全正确

格式如下：
{{
    "project_overview": "项目概述",
    "tasks": {{
        "tech_team": "技术团队的具体任务描述（架构设计、技术选型）",
        "dev_team": "开发团队的具体任务描述（代码实现、功能开发）",
        "business_team": "商业团队的具体任务描述",
        "content_team": "内容团队的具体任务描述"
    }},
    "priority": "高/中/低",
    "notes": "其他注意事项"
}}

只返回JSON，不要有其他文字。"""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"用户需求：{user_input}")
    ]
    
    response = llm.invoke(messages)
    
    try:
        # 解析 JSON 响应
        task_breakdown = json.loads(response.content)
    except Exception as e:
        # 如果解析失败，尝试提取 JSON 部分
        import re
        print(f"JSON解析失败，尝试修复... 错误: {str(e)[:100]}")
        
        # 尝试从响应中提取 JSON
        json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
        if json_match:
            try:
                json_str = json_match.group(0)  # 使用 group(0) 获取完整匹配
                task_breakdown = json.loads(json_str)
            except Exception as e2:
                print(f"JSON提取后仍然解析失败: {str(e2)[:100]}")
                task_breakdown = None
        else:
            task_breakdown = None
        
        # 如果仍然失败，使用默认值
        if not task_breakdown:
            task_breakdown = {
                "project_overview": user_input,
                "tasks": {
                    "tech_team": "分析技术需求并提供技术方案",
                    "dev_team": "实现前端和后端代码",
                    "business_team": "进行市场分析和商业评估",
                    "content_team": "创建相关内容和文档"
                },
                "priority": "中",
                "notes": ""
            }
    
    print(f"\n项目概述: {task_breakdown.get('project_overview', 'N/A')}")
    print(f"优先级: {task_breakdown.get('priority', 'N/A')}")
    print(f"\n任务分配:")
    for team, task in task_breakdown.get('tasks', {}).items():
        print(f"   • {team}: {task[:50]}...")
    
    return {
        "task_breakdown": task_breakdown,
        "current_stage": "ceo_completed",
        "messages": [AIMessage(content=f"CEO已完成任务分解：{json.dumps(task_breakdown, ensure_ascii=False)}")]
    }


# 技术团队节点
@traceable(name="技术团队-技术方案设计", run_type="chain")
def tech_team_node(state: AgentState) -> AgentState:
    """
    技术团队主管负责技术研究和技术方案设计
    """
    print("\n")
    print("技术团队正在工作...")
    print("\n")
    
    task_breakdown = state.get("task_breakdown", {})
    tech_task = task_breakdown.get("tasks", {}).get("tech_team", "提供技术方案")
    user_input = state["user_input"]
    
    system_prompt = """你是一个资深技术总监，领导着一个专业技术团队。
你的职责是：
1. 分析项目的技术需求
2. 推荐合适的技术栈和框架
3. 设计系统架构
4. 评估技术可行性和风险
5. 提供实施建议

请提供详细的技术方案，包括：
- 技术选型及理由
- 系统架构设计
- 关键技术点
- 潜在挑战和解决方案
- 开发周期估算"""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
项目背景：{user_input}

你的任务：{tech_task}

请提供详细的技术方案。
""")
    ]
    
    response = llm.invoke(messages)
    result = response.content
    
    print(f"\n技术方案已生成（{len(result)} 字符）")
    print(f"摘要: {result[:200]}...")
    
    return {
        "tech_team_result": result,
        "messages": [AIMessage(content=f"技术团队完成：{result[:100]}...")]
    }


# 商业团队节点
@traceable(name="商业团队-市场与商业分析", run_type="chain")
def business_team_node(state: AgentState) -> AgentState:
    """
    商业团队主管负责市场分析和商业策略
    """
    print("\n")
    print("商业团队正在工作...")
    print("\n")
    
    task_breakdown = state.get("task_breakdown", {})
    business_task = task_breakdown.get("tasks", {}).get("business_team", "进行市场分析")
    user_input = state["user_input"]
    
    system_prompt = """你是一个资深商业分析师，领导着商业策略团队。
你的职责是：
1. 分析目标市场和用户群体
2. 研究竞争对手和竞品
3. 评估商业模式和盈利潜力
4. 制定市场推广策略
5. 进行SWOT分析

请提供详细的商业分析报告，包括：
- 市场规模和趋势
- 目标用户画像
- 竞品分析
- 商业模式建议
- SWOT分析
- 推广策略"""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
项目背景：{user_input}

你的任务：{business_task}

请提供详细的商业分析报告。
""")
    ]
    
    response = llm.invoke(messages)
    result = response.content
    
    print(f"\n商业分析已生成（{len(result)} 字符）")
    print(f"摘要: {result[:200]}...")
    
    return {
        "business_team_result": result,
        "messages": [AIMessage(content=f"商业团队完成：{result[:100]}...")]
    }


# 内容团队节点
@traceable(name="内容团队-内容策略与文案", run_type="chain")
def content_team_node(state: AgentState) -> AgentState:
    """
    内容团队主管负责文案创作和内容策划
    """
    print("\n")
    print("内容团队正在工作...")
    print("\n")
    
    task_breakdown = state.get("task_breakdown", {})
    content_task = task_breakdown.get("tasks", {}).get("content_team", "创建相关内容")
    user_input = state["user_input"]
    
    system_prompt = """你是一个创意内容总监，领导着内容创作团队。
你的职责是：
1. 撰写产品介绍和营销文案
2. 设计品牌故事和价值主张
3. 创建用户手册和文档大纲
4. 规划内容营销策略
5. 优化内容的可读性和吸引力

请提供完整的内容方案，包括：
- 产品定位和价值主张
- 核心卖点提炼
- 营销文案示例
- 内容营销计划
- 品牌故事框架"""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
项目背景：{user_input}

你的任务：{content_task}

请提供完整的内容方案。
""")
    ]
    
    response = llm.invoke(messages)
    result = response.content
    
    print(f"\n内容方案已生成（{len(result)} 字符）")
    print(f"摘要: {result[:200]}...")
    
    return {
        "content_team_result": result,
        "messages": [AIMessage(content=f"内容团队完成：{result[:100]}...")]
    }


# 开发团队节点
@traceable(name="开发团队-代码实现", run_type="chain")
def dev_team_node(state: AgentState) -> AgentState:
    """
    开发团队负责代码实现和功能开发
    """
    print("\n")
    print("开发团队正在工作...")
    print("\n")
    
    task_breakdown = state.get("task_breakdown", {})
    dev_task = task_breakdown.get("tasks", {}).get("dev_team", "编写代码实现功能")
    user_input = state["user_input"]
    tech_result = state.get("tech_team_result", "")
    
    system_prompt = f"""你是一个资深全栈开发工程师，领导着开发团队。
你的职责是：
1. 根据技术方案编写高质量、完整的代码
2. 实现核心功能和业务逻辑
3. 遵循最佳实践和设计模式
4. 提供可直接运行的代码示例
5. 可以使用 MCP 工具直接创建文件

可用工具：
{get_mcp_tools_description()}

请提供：
- 完整的代码实现（包含必要的注释）
- 每个文件的用途说明
- 如何安装依赖
- 如何运行项目
- 关键功能解释

重要：
- 代码必须完整，不要省略关键部分
- 如果有多个文件，清晰标注文件名
- 确保代码可以直接复制使用
- 如果需要创建文件，请使用 write_file 工具"""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
项目背景：{user_input}

技术方案参考：
{tech_result[:500] if tech_result else '暂无'}

你的任务：{dev_task}

请提供完整的代码实现，如果适合创建文件，请直接使用 write_file 工具。
""")
    ]
    
    response = llm.invoke(messages)
    result = response.content
    
    print(f"\n开发方案已生成（{len(result)} 字符）")
    print(f"摘要: {result[:200]}...")
    
    return {
        "dev_team_result": result,
        "messages": [AIMessage(content=f"开发团队完成：{result[:100]}...")]
    }


# 汇总节点（CEO 最终审核）
@traceable(name="CEO-报告汇总与生成", run_type="chain")
def coordinator_node(state: AgentState) -> AgentState:
    """
    CEO 汇总所有团队的成果，生成最终报告
    根据用户需求智能调整报告重点
    """
    print("\n")
    print("CEO 正在汇总报告...")
    print("\n")
    
    user_input = state["user_input"]
    tech_result = state.get("tech_team_result", "暂无")
    dev_result = state.get("dev_team_result", "暂无")
    business_result = state.get("business_team_result", "暂无")
    content_result = state.get("content_team_result", "暂无")
    
    # 智能判断用户需求类型
    code_keywords = ["代码", "实现", "怎么写", "如何写", "program", "code", "开发"]
    is_code_request = any(keyword in user_input.lower() for keyword in code_keywords)
    
    if is_code_request:
        system_prompt = """你是公司CEO，用户明确要求代码实现。

请生成一份以代码为核心的技术方案报告：
1. 简要项目概述（1-2句话）
2. 核心技术方案（简洁明了）
3. 完整的代码实现（重点，占80%篇幅）
   - 后端代码（完整可运行）
   - 前端代码（完整可运行）
   - 数据库设计
   - 配置文件
4. 如何运行和测试（简明步骤）
5. 其他说明（仅在有疑问时提供）

要求：
- 代码必须完整、可直接复制使用
- 包含必要的注释
- 避免过多的理论分析和商业内容
- 保持简洁实用"""
    else:
        system_prompt = """你是公司CEO，现在需要汇总各个团队的成果，形成一份完整的项目方案报告。

请将以下内容整合成一份专业、结构清晰的报告：
1. 项目概述
2. 技术方案总结
3. 代码实现总结（如果有）
4. 商业分析总结
5. 内容策略总结
6. 综合建议和下一步行动计划

报告要求：
- 结构清晰，层次分明
- 重点突出，逻辑严谨
- 具有可执行性
- 使用专业的商务语言
- 不要使用过多的分隔线或特殊符号"""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
原始需求：{user_input}

【技术方案】（摘要）
{tech_result[:800] if tech_result else '暂无'}

【代码实现】（摘要）
{dev_result[:800] if dev_result else '暂无'}

【商业分析】（摘要）
{business_result[:800] if business_result else '暂无'}

【内容方案】（摘要）
{content_result[:800] if content_result else '暂无'}

请根据用户需求生成合适的报告。""")
    ]
    
    # 尝试生成报告，如果失败则使用简化模式
    try:
        response = llm.invoke(messages)
        final_report = response.content
        print(f"\n最终报告已生成（{len(final_report)} 字符）")
    except Exception as e:
        print(f"\n汇总超时，尝试简化模式... (错误: {str(e)[:50]})")
        
        # 使用更简化的 prompt
        simple_prompt = f"""你是CEO，请根据以下信息生成简短的项目总结（300字以内）：

用户需求：{user_input[:200]}

技术方案要点：{tech_result[:300] if tech_result else '暂无'}

商业分析要点：{business_result[:300] if business_result else '暂无'}

请直接输出总结，不要有其他文字。"""
        
        simple_messages = [
            SystemMessage(content=simple_prompt),
            HumanMessage(content="请生成总结")
        ]
        
        response = llm.invoke(simple_messages)
        final_report = response.content
        print(f"\n简化报告已生成（{len(final_report)} 字符）")
    
    return {
        "final_report": final_report,
        "current_stage": "completed",
        "messages": [AIMessage(content=final_report)]
    }


# 路由函数
def route_from_ceo(state: AgentState) -> str:
    """从 CEO 节点路由到各个团队"""
    return "parallel_teams"


def route_to_coordinator(state: AgentState) -> str:
    """从团队节点路由到协调器"""
    return "coordinator"


# 构建工作流
@traceable(name="SystemTeam-完整工作流程", run_type="chain")
def create_workflow():
    """创建 LangGraph 工作流"""
    
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("ceo", ceo_node)
    workflow.add_node("tech_team", tech_team_node)
    workflow.add_node("dev_team", dev_team_node)
    workflow.add_node("business_team", business_team_node)
    workflow.add_node("content_team", content_team_node)
    workflow.add_node("coordinator", coordinator_node)
    
    # 设置入口点
    workflow.set_entry_point("ceo")
    
    # CEO 完成后并行执行四个团队
    workflow.add_edge("ceo", "tech_team")
    workflow.add_edge("ceo", "dev_team")
    workflow.add_edge("ceo", "business_team")
    workflow.add_edge("ceo", "content_team")
    
    # 所有团队完成后进入协调器
    workflow.add_edge("tech_team", "coordinator")
    workflow.add_edge("dev_team", "coordinator")
    workflow.add_edge("business_team", "coordinator")
    workflow.add_edge("content_team", "coordinator")
    
    # 协调器完成后结束
    workflow.add_edge("coordinator", END)
    
    # 编译工作流
    app = workflow.compile()
    
    return app


# 交互式对话系统
class InteractiveAgentSystem:
    """交互式多智能体系统"""
    
    def __init__(self):
        self.app = create_workflow()
        self.conversation_history = []
        
    async def process_request(self, user_input: str):
        """
        处理用户请求（支持流式输出）
        """
        print("\n")
        print(f"用户输入: {user_input}")
        
        initial_state = {
            "user_input": user_input,
            "task_breakdown": {},
            "tech_team_result": "",
            "dev_team_result": "",
            "business_team_result": "",
            "content_team_result": "",
            "final_report": "",
            "messages": [HumanMessage(content=user_input)],
            "current_stage": "start"
        }
        
        # 执行工作流（LangSmith 会自动追踪每个节点）
        result = await self.app.ainvoke(initial_state)
        
        # 保存对话历史
        self.conversation_history.append({
            "user": user_input,
            "result": result
        })
        
        return result
    
    def display_report(self, result: Dict[str, Any]):
        """展示最终报告"""
        print("\n\n" + "="*60)
        print("最终项目方案报告")
        print("="*60)
        print(result.get("final_report", "报告生成失败"))
        print("\n" + "="*60)
    
    async def chat_loop(self):
        """
        交互式对话循环
        """
        print("\n" + "="*60)
        print("分层多智能体系统已启动")
        print("输入您的问题或项目需求")
        print("输入 'quit' 或 'exit' 退出")
        print("="*60 + "\n")
        
        while True:
            try:
                user_input = input("您: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', '退出']:
                    print("\n感谢使用，再见！")
                    break
                
                # 处理请求
                result = await self.process_request(user_input)
                
                # 展示报告
                self.display_report(result)
                
                print("\n" + "="*60)
                print("本轮对话完成，您可以继续提问")
                print("="*60 + "\n")
                
            except KeyboardInterrupt:
                print("\n\n程序被中断，再见！")
                break
            except Exception as e:
                print(f"\n发生错误: {str(e)}")
                print("请重试或联系技术支持\n")


# 主程序
async def main():
    """主函数"""
    
    # 创建交互式系统
    system = InteractiveAgentSystem()
    
    # 启动对话循环
    await system.chat_loop()


if __name__ == "__main__":
    # 运行主程序
    asyncio.run(main())
