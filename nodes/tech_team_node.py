from langchain_core.messages import AIMessage
from langsmith import traceable

from config import emit_progress, OUTPUT_DIR
from state import AgentState
from mcp_tools import get_langchain_tools
from react_agent import create_react_agent_instance


@traceable(name="技术团队-方案(ReAct)")
def tech_team_node(state: AgentState) -> AgentState:
    print("\n技术团队 (ReAct模式)...\n")
    emit_progress("action", "技术团队正在进行技术选型和架构设计...")
    user_input = state["user_input"]
    task_breakdown = state.get("task_breakdown", {})
    task = task_breakdown.get("tasks", {}).get("tech_team", "技术方案")

    system_prompt = f"""你是一位技术总监。你的任务是根据需求进行技术选型和架构设计。

工作流程：
1. 使用 list_directory 查看项目目录结构了解现有技术栈
2. 使用 search_codebase 搜索相关技术实现参考
3. 根据调研结果制定技术方案
4. 完成后输出完整技术方案文档

技术方案应包含：
- 技术栈选择（前端、后端、数据库）
- 架构设计（文字描述）
- 关键技术点
- 潜在挑战和解决方案

需求：{user_input}
任务：{task}
项目目录：{OUTPUT_DIR}"""

    tools = get_langchain_tools()
    agent = create_react_agent_instance(tools, system_prompt, max_iterations=6)

    try:
        result = agent.run(user_input, team_name="tech")
        final_result = result["result"]

        print(f"  ✓ ReAct循环 {len(result['react_history'])} 轮")
        emit_progress("team_done", f"技术方案完成（{len(final_result)}字）", team="tech")

        return {
            "tech_team_result": final_result,
            "messages": [AIMessage(content="技术团队完成")]
        }

    except Exception as e:
        print(f"  ⚠ ReAct执行失败: {str(e)[:60]}")
        result = f"技术方案：\n{user_input[:100]}\n前端Vue/React，后端Flask/Node，数据库MySQL/Mongo。架构前后端分离RESTful API。"
        emit_progress("error", f"技术团队失败: {str(e)[:50]}", team="tech")

        return {
            "tech_team_result": result,
            "messages": [AIMessage(content="技术团队完成（降级模式）")]
        }
