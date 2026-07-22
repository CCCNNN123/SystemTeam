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


@traceable(name="CEO-汇总报告")
def coordinator_node(state: AgentState) -> AgentState:
    print("\nCEO 汇总...\n")
    emit_progress("action", "CEO 正在汇总各团队成果，生成最终报告...")
    user_input = state["user_input"]
    tech_result = state.get("tech_team_result", "") or ""
    dev_result = state.get("dev_team_result", "") or ""
    business_result = state.get("business_team_result", "") or ""
    content_result = state.get("content_team_result", "") or ""
    generated_files = state.get("generated_files", []) or []

    is_code_request = any(kw in user_input for kw in [
        "开发", "写", "代码", "系统", "小程序", "实现",
        "program", "code", "app", "App"
    ])

    if is_code_request and generated_files:
        file_list = "\n".join(f"- {f['path']} ({f['size']}B)" for f in generated_files)
        prompt = f"CEO。整合为开发报告：1概述 2技术栈 3文件清单\n{file_list}\n4运行方式 5注意事项。500字以内。"
    elif is_code_request:
        prompt = f"CEO。以代码为核心：1概述 2技术方案 3代码实现(重点) 4运行步骤。800字以内。"
    else:
        prompt = "CEO。整合各团队成果为专业报告：1概述 2技术方案 3商业分析 4内容策略 5建议。500字以内。"

    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content=f"需求：{user_input}\n技术：{tech_result[:500]}\n代码：{dev_result[:500]}\n商业：{business_result[:300]}\n内容：{content_result[:300]}")
    ]

    try:
        report = _llm_call(messages)
    except Exception:
        try:
            report = _llm_call([SystemMessage(content="CEO简短总结200字"), HumanMessage(content=user_input)])
        except Exception:
            report = f"项目方案报告\n\n需求：{user_input}\n\n各团队已完成评估。"

    if generated_files:
        report += f"\n\n📁 生成文件（{len(generated_files)}个）：\n" + \
                  "\n".join(f"- {f['path']} ({f['size']}B)" for f in generated_files)

    print(f"  ✓ 报告 {len(report)}字符")
    emit_progress("completed", "全部任务完成！")
    return {
        "final_report": report,
        "current_stage": "completed",
        "messages": [AIMessage(content=report)]
    }