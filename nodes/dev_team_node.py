import os
from langchain_core.messages import AIMessage, HumanMessage
from langsmith import traceable
from langgraph.prebuilt import create_react_agent

from config import emit_progress, create_llm
from state import AgentState
from mcp_tools import get_langchain_tools

llm = create_llm()


@traceable(name="开发团队-代码实现(ReAct)")
def dev_team_node(state: AgentState) -> AgentState:
    print("\n开发团队 (ReAct模式)...\n")
    emit_progress("action", "开发团队正在进行代码实现和功能开发...")
    user_input = state["user_input"]
    tech_result = state.get("tech_team_result", "")
    task_breakdown = state.get("task_breakdown", {})
    task = task_breakdown.get("tasks", {}).get("dev_team", "编写代码")
    project_path = state.get("project_path", "")

    system_prompt = f"""你是一位资深全栈工程师。你的任务是根据需求和技术方案生成完整可运行的代码。

工作流程：
1. 使用 write_file 工具创建文件
2. 文件路径必须使用完整路径

必须创建文件：{project_path}/index.html

需求：{user_input}
项目目录：{project_path}"""

    tools = get_langchain_tools()
    llm_with_tools = llm.bind_tools(tools)
    agent = create_react_agent(llm_with_tools, tools, prompt=system_prompt)

    try:
        input_data = {"messages": [HumanMessage(content=f"使用write_file工具创建文件 {project_path}/index.html，内容是一个简单的网页")]}
        result = agent.invoke(input_data, config={'recursion_limit': 20})

        messages = result.get("messages", [])
        generated_files = []
        
        for i, msg in enumerate(messages):
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                for tool_call in msg.tool_calls:
                    if isinstance(tool_call, dict):
                        action = tool_call.get('name', '')
                        action_args = tool_call.get('args', {})
                    else:
                        action = getattr(tool_call, 'name', '')
                        action_args = getattr(tool_call, 'args', {})
                    
                    if action == "write_file":
                        file_path = action_args.get("file_path", "")
                        content = action_args.get("content", "")
                        if file_path and content:
                            generated_files.append({
                                "path": file_path,
                                "ok": True,
                                "size": len(content)
                            })

        final_message = messages[-1] if messages else None
        final_result = final_message.content if final_message and hasattr(final_message, 'content') else ""

        print(f"  ✓ ReAct循环 {len(messages)} 轮")
        print(f"  ✓ 生成 {len(generated_files)} 个文件")

        extra = f"{len(generated_files)}个文件" if generated_files else None
        emit_progress("team_done", f"代码实现完成（{len(final_result)}字）", team="dev", extra=extra)

        return {
            "dev_team_result": final_result,
            "generated_files": generated_files,
            "react_history": [],
            "messages": [AIMessage(content=f"开发团队完成，生成{len(generated_files)}个文件")]
        }

    except Exception as e:
        print(f"  ⚠ ReAct执行失败: {str(e)[:60]}")
        result = f"代码生成失败，请检查LLM服务状态。\n需求：{user_input[:200]}"
        emit_progress("error", f"开发团队失败: {str(e)[:50]}", team="dev")

        return {
            "dev_team_result": result,
            "generated_files": [],
            "react_history": [],
            "messages": [AIMessage(content="开发团队执行失败")]
        }
