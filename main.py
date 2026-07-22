import asyncio
import os
import queue
from langchain_core.messages import HumanMessage
from langsmith import traceable

from config import OUTPUT_DIR, get_progress_queue, create_llm
from workflow import create_workflow
from project_manager import create_project_manager

llm = create_llm()


class InteractiveAgentSystem:
    def __init__(self):
        self.app = create_workflow()
        self.history = []
        self.project_manager = create_project_manager()
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def _is_chat_request(self, user_input: str) -> bool:
        chat_keywords = [
            "你好", "hello", "hi", "嗨", "哈喽",
            "怎么样", "好吗", "好的", "谢谢", "再见", "拜拜",
            "今天", "天气", "吃饭", "睡觉", "休息",
            "聊聊天", "聊天", "谈谈", "说说",
            "是什么", "怎么", "为什么", "如何",
            "帮我看看", "帮我分析", "评价", "反馈",
            "你是谁", "你能", "你会", "你可以",
            "查一下", "搜索", "了解", "学习"
        ]

        project_keywords = [
            "开发", "写", "代码", "系统", "小程序", "实现",
            "program", "code", "app", "App", "网站", "网页",
            "创建", "构建", "制作", "搭建",
            "需求", "项目", "产品", "功能",
            "设计", "架构", "方案", "规划",
            "后端", "前端", "数据库", "API",
            "接口", "服务", "部署", "上线"
        ]

        input_lower = user_input.lower()

        chat_count = sum(1 for kw in chat_keywords if kw in input_lower)
        project_count = sum(1 for kw in project_keywords if kw in input_lower)

        if project_count > 0 and chat_count == 0:
            return False
        if chat_count > project_count + 1:
            return True
        if len(user_input) < 10 and chat_count > 0:
            return True

        prompt = f"""判断用户输入是日常聊天还是项目开发请求。

用户输入：{user_input}

请回答：chat 或 project
- chat: 日常聊天、问候、简单问答、闲聊
- project: 需要开发、写代码、创建项目的请求"""

        try:
            response = llm.invoke([HumanMessage(content=prompt)])
            return "chat" in response.content.lower()
        except Exception:
            return chat_count >= project_count

    @traceable(name="日常聊天响应")
    def _chat_response(self, user_input: str) -> str:
        prompt = f"""你是一个友好的助手，可以进行日常聊天。请用自然、亲切的语气回答用户。

用户：{user_input}"""

        try:
            response = llm.invoke([HumanMessage(content=prompt)])
            return response.content
        except Exception as e:
            return f"抱歉，我现在有点忙，稍后再聊吧！错误：{str(e)[:50]}"

    async def process_request(self, user_input: str):
        print(f"\n用户: {user_input}")

        if self._is_chat_request(user_input):
            print("\n日常聊天模式...")
            response = self._chat_response(user_input)
            self.history.append({"user": user_input, "result": {"final_report": response, "mode": "chat"}})
            return {"final_report": response, "mode": "chat"}

        project_info = self.project_manager.create_project(user_input)
        project_context = self.project_manager.get_project_context(user_input)

        _queue = get_progress_queue()
        while not _queue.empty():
            try:
                _queue.get_nowait()
            except queue.Empty:
                break

        if project_context:
            print(f"\n发现相关历史项目，正在参考...")
            user_input_with_context = f"{user_input}\n\n参考历史项目：\n{project_context}"
        else:
            user_input_with_context = user_input

        result = await self.app.ainvoke({
            "user_input": user_input_with_context,
            "task_breakdown": {},
            "tech_team_result": "",
            "dev_team_result": "",
            "business_team_result": "",
            "content_team_result": "",
            "generated_files": [],
            "final_report": "",
            "messages": [HumanMessage(content=user_input)],
            "current_stage": "start",
            "react_history": [],
            "project_id": project_info["project_id"],
            "project_path": project_info["project_path"]
        })

        result["project_id"] = project_info["project_id"]
        self.project_manager.save_project_results(project_info["project_id"], result)

        self.history.append({"user": user_input, "result": result, "project_id": project_info["project_id"]})
        return result

    def save_feedback(self, project_id: str, feedback: str):
        return self.project_manager.save_feedback(project_id, feedback)

    def list_projects(self):
        return self.project_manager.list_projects()

    def display_report(self, result):
        print("\n" + "=" * 60 + "\n最终报告\n" + "=" * 60)
        print(result.get("final_report", "生成失败"))
        print("=" * 60)
        if result.get("project_id"):
            print(f"\n项目ID: {result['project_id']}")

    async def chat_loop(self):
        print("\n" + "=" * 60 + "\nSystemTeam 已启动\n输入需求，quit 退出\n" + "=" * 60)
        while True:
            try:
                user_input = input("\n您: ").strip()
                if not user_input:
                    continue
                if user_input.lower() in ("quit", "exit", "退出"):
                    print("再见！")
                    break
                if user_input.lower() in ("projects", "项目列表", "查看项目"):
                    projects = self.list_projects()
                    if projects:
                        print("\n项目列表：")
                        for i, p in enumerate(projects, 1):
                            print(f"{i}. {p['project_id']} - {p['user_input']}")
                    else:
                        print("\n暂无项目")
                    continue
                result = await self.process_request(user_input)
                self.display_report(result)

                if result.get("mode") != "chat" and result.get("project_id"):
                    feedback = input("\n请输入反馈（按回车跳过）: ").strip()
                    if feedback:
                        self.save_feedback(result["project_id"], feedback)
                        print("反馈已保存！")
            except KeyboardInterrupt:
                print("\n中断，再见！")
                break
            except Exception as e:
                print(f"\n错误: {str(e)[:100]}\n请重试")


async def main():
    await InteractiveAgentSystem().chat_loop()


if __name__ == "__main__":
    asyncio.run(main())
