from langchain_core.messages import AIMessage
from langsmith import traceable

from config import emit_progress, OUTPUT_DIR
from state import AgentState
from mcp_tools import get_langchain_tools
from react_agent import create_react_agent_instance


@traceable(name="内容团队-文案(ReAct)")
def content_team_node(state: AgentState) -> AgentState:
    print("\n内容团队 (ReAct模式)...\n")
    emit_progress("action", "内容团队正在制定内容策略和文案策划...")
    user_input = state["user_input"]
    task_breakdown = state.get("task_breakdown", {})
    task = task_breakdown.get("tasks", {}).get("content_team", "内容策略")

    system_prompt = f"""你是一位内容总监。你的任务是根据需求制定内容策略和文案策划。

工作流程：
1. 使用 list_directory 查看项目中是否有现有内容文件
2. 使用 read_file 查看现有内容了解风格和定位
3. 使用 search_codebase 搜索相关内容素材
4. 根据调研结果制定内容策略
5. 完成后输出内容策略报告

内容策略应包含：
- 品牌定位
- 核心卖点提炼
- 渠道策略
- 品牌故事
- 内容运营计划

需求：{user_input}
任务：{task}
项目目录：{OUTPUT_DIR}"""

    tools = get_langchain_tools()
    agent = create_react_agent_instance(tools, system_prompt, max_iterations=5)

    try:
        result = agent.run(user_input, team_name="content")
        final_result = result["result"]

        print(f"  ✓ ReAct循环 {len(result['react_history'])} 轮")
        emit_progress("team_done", f"内容策略完成（{len(final_result)}字）", team="content")

        return {
            "content_team_result": final_result,
            "messages": [AIMessage(content="内容团队完成")]
        }

    except Exception as e:
        print(f"  ⚠ ReAct执行失败: {str(e)[:60]}")
        result = f"内容方案：\n{user_input[:100]}\n产品定位明确，核心卖点突出。渠道：社交媒体+内容平台。"
        emit_progress("error", f"内容团队失败: {str(e)[:50]}", team="content")

        return {
            "content_team_result": result,
            "messages": [AIMessage(content="内容团队完成（降级模式）")]
        }
