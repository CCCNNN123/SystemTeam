from langchain_core.messages import AIMessage
from langsmith import traceable

from config import emit_progress, OUTPUT_DIR
from state import AgentState
from mcp_tools import get_langchain_tools
from react_agent import create_react_agent_instance


@traceable(name="商业团队-分析(ReAct)")
def business_team_node(state: AgentState) -> AgentState:
    print("\n商业团队 (ReAct模式)...\n")
    emit_progress("action", "商业团队正在进行市场分析和商业策略研究...")
    user_input = state["user_input"]
    task_breakdown = state.get("task_breakdown", {})
    task = task_breakdown.get("tasks", {}).get("business_team", "商业分析")

    system_prompt = f"""你是一位商业分析师。你的任务是根据需求进行市场分析和商业策略研究。

工作流程：
1. 使用 search_codebase 搜索相关商业文档和竞品分析
2. 使用 list_directory 查看项目中是否有商业相关文件
3. 根据调研结果进行商业分析
4. 完成后输出商业分析报告

商业分析应包含：
- 市场分析
- 用户画像
- 竞品分析
- SWOT分析
- 商业模式建议

需求：{user_input}
任务：{task}
项目目录：{OUTPUT_DIR}"""

    tools = get_langchain_tools()
    agent = create_react_agent_instance(tools, system_prompt, max_iterations=5)

    try:
        result = agent.run(user_input, team_name="business")
        final_result = result["result"]

        print(f"  ✓ ReAct循环 {len(result['react_history'])} 轮")
        emit_progress("team_done", f"商业分析完成（{len(final_result)}字）", team="business")

        return {
            "business_team_result": final_result,
            "messages": [AIMessage(content="商业团队完成")]
        }

    except Exception as e:
        print(f"  ⚠ ReAct执行失败: {str(e)[:60]}")
        result = f"商业分析：\n{user_input[:100]}\n市场机会存在，建议深入调研。竞品分析需差异化。建议订阅制。"
        emit_progress("error", f"商业团队失败: {str(e)[:50]}", team="business")

        return {
            "business_team_result": result,
            "messages": [AIMessage(content="商业团队完成（降级模式）")]
        }
