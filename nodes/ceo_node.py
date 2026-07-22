import json
import re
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
            wait = 4 * (i + 1)
            print(f"  LLM重试({i+1}): {str(e)[:50]}，{wait}s后...")
            time.sleep(wait)


@traceable(name="CEO-任务分解")
def ceo_node(state: AgentState) -> AgentState:
    print("\nCEO 分析任务...\n")
    emit_progress("thinking", "CEO 正在分析需求，拆解任务结构...")
    user_input = state["user_input"]

    prompt = f"""CEO。把用户需求拆解为JSON：
{{"project_overview":"概述","tasks":{{"tech_team":"技术","dev_team":"开发","business_team":"商业","content_team":"内容"}},"priority":"高/中/低"}}
只返回JSON。需求：{user_input}"""

    try:
        raw = _llm_call([SystemMessage(content=prompt), HumanMessage(content=user_input)])
        task_breakdown = json.loads(raw)
    except Exception:
        try:
            raw = _llm_call([SystemMessage(content=prompt[:200] + " 只返回JSON。"), HumanMessage(content=user_input)])
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            task_breakdown = json.loads(match.group(0)) if match else None
        except Exception:
            task_breakdown = None

    if not task_breakdown:
        task_breakdown = {
            "project_overview": user_input,
            "tasks": {
                "tech_team": "设计技术方案和架构",
                "dev_team": "编写完整代码实现",
                "business_team": "市场分析和商业评估",
                "content_team": "文案和内容策划"
            },
            "priority": "中",
            "notes": ""
        }

    print(f"  ✓ {task_breakdown.get('project_overview', '')[:60]}")
    emit_progress("team_done", f"CEO 分析完成 · {task_breakdown.get('project_overview', '')[:40]}", team="ceo")
    return {
        "task_breakdown": task_breakdown,
        "current_stage": "ceo_completed",
        "messages": [AIMessage(content="CEO 任务分解完成")]
    }