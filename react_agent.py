from typing import List, Dict, Any
from langchain_core.tools import BaseTool
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langgraph.prebuilt import create_react_agent
from langsmith import traceable

from config import create_llm, emit_progress

llm = create_llm()


class ReActAgent:
    def __init__(self, tools: List[BaseTool], system_prompt: str, max_iterations: int = 8):
        self.tools = tools
        self.system_prompt = system_prompt
        self.max_iterations = max_iterations
        self.react_history: List[Dict[str, Any]] = []

    @traceable(name="ReAct-执行")
    def run(self, user_input: str, context: str = "", team_name: str = "agent") -> Dict[str, Any]:
        self.react_history = []

        llm_with_tools = llm.bind_tools(self.tools)
        agent = create_react_agent(llm_with_tools, self.tools, prompt=self.system_prompt)

        input_data = {"messages": [HumanMessage(content=user_input)]}
        if context:
            input_data["messages"].append(HumanMessage(content=f"上下文：{context}"))

        try:
            result = agent.invoke(input_data, config={'recursion_limit': self.max_iterations * 3 + 10})

            messages = result.get("messages", [])
            for i, msg in enumerate(messages):
                if isinstance(msg, AIMessage) and hasattr(msg, 'tool_calls') and msg.tool_calls:
                    thought = msg.content or ""
                    for tool_call in msg.tool_calls:
                        if isinstance(tool_call, dict):
                            action = tool_call.get('name', '')
                            action_args = tool_call.get('args', {})
                        else:
                            action = getattr(tool_call, 'name', '')
                            action_args = getattr(tool_call, 'args', {})

                        observation = ""
                        if i + 1 < len(messages) and isinstance(messages[i + 1], ToolMessage):
                            observation = messages[i + 1].content

                        self.react_history.append({
                            "thought": thought,
                            "action": action,
                            "action_args": action_args,
                            "observation": observation
                        })

                        emit_progress("thinking", f"ReAct 思考: {thought[:50]} → 行动: {action}", team=team_name)
                        emit_progress("action", f"ReAct 执行工具: {action}", team=team_name)

            final_message = messages[-1] if messages else None
            final_result = final_message.content if final_message and hasattr(final_message, 'content') else user_input

            return {
                "result": final_result,
                "react_history": self.react_history,
                "iterations": len(self.react_history),
                "mode": "react"
            }

        except Exception as e:
            emit_progress("error", f"ReAct执行失败: {str(e)[:50]}", team=team_name)
            fallback_result = self._fallback_response(user_input, context)
            self.react_history.append({
                "thought": f"执行失败，切换到直接响应模式: {fallback_result[:50]}",
                "action": "回退",
                "observation": "无"
            })

            return {
                "result": fallback_result,
                "react_history": self.react_history,
                "iterations": len(self.react_history),
                "mode": "fallback"
            }

    def _fallback_response(self, user_input: str, context: str = "") -> str:
        try:
            response = llm.invoke([HumanMessage(content=f"{user_input}\n\n{context}")])
            return response.content
        except Exception as e:
            return f"处理失败: {str(e)[:100]}"


@traceable(name="创建ReAct智能体")
def create_react_agent_instance(tools: List[BaseTool], system_prompt: str, max_iterations: int = 8) -> ReActAgent:
    return ReActAgent(tools, system_prompt, max_iterations)
