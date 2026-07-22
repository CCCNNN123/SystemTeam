import os
import json
import time
from typing import Dict, List, Any
from langchain_core.messages import HumanMessage
from langsmith import traceable

from config import OUTPUT_DIR, create_llm, emit_progress

llm = create_llm()


class ProjectManager:
    def __init__(self, projects_dir: str = None):
        self.projects_dir = projects_dir or OUTPUT_DIR
        os.makedirs(self.projects_dir, exist_ok=True)

    def _generate_project_id(self, user_input: str) -> str:
        timestamp = int(time.time())
        hash_val = hash(user_input[:100]) % 10000
        return f"project-{timestamp}-{hash_val:04d}"

    def _get_project_path(self, project_id: str) -> str:
        return os.path.join(self.projects_dir, project_id)

    def _read_project_meta(self, project_id: str) -> Dict[str, Any]:
        meta_path = os.path.join(self._get_project_path(project_id), "project.json")
        if os.path.exists(meta_path):
            with open(meta_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _write_project_meta(self, project_id: str, meta: Dict[str, Any]):
        meta_path = os.path.join(self._get_project_path(project_id), "project.json")
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

    @traceable(name="创建项目")
    def create_project(self, user_input: str) -> Dict[str, Any]:
        project_id = self._generate_project_id(user_input)
        project_path = self._get_project_path(project_id)
        os.makedirs(project_path, exist_ok=True)

        meta = {
            "project_id": project_id,
            "user_input": user_input,
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "feedbacks": [],
            "generated_files": [],
            "team_results": {}
        }
        self._write_project_meta(project_id, meta)

        emit_progress("action", f"创建项目: {project_id}", team="project")
        return {
            "project_id": project_id,
            "project_path": project_path,
            "meta": meta
        }

    @traceable(name="保存项目成果")
    def save_project_results(self, project_id: str, results: Dict[str, Any]):
        meta = self._read_project_meta(project_id)
        meta["team_results"] = {
            "tech_team": results.get("tech_team_result", ""),
            "dev_team": results.get("dev_team_result", ""),
            "business_team": results.get("business_team_result", ""),
            "content_team": results.get("content_team_result", ""),
            "final_report": results.get("final_report", "")
        }
        if results.get("generated_files"):
            meta["generated_files"] = results["generated_files"]
        meta["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        self._write_project_meta(project_id, meta)

    @traceable(name="保存用户反馈")
    def save_feedback(self, project_id: str, feedback: str):
        meta = self._read_project_meta(project_id)
        meta["feedbacks"].append({
            "feedback": feedback,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        meta["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        self._write_project_meta(project_id, meta)

        emit_progress("action", f"保存反馈到项目: {project_id}", team="project")
        return {"success": True}

    @traceable(name="列出所有项目")
    def list_projects(self) -> List[Dict[str, Any]]:
        projects = []
        if not os.path.exists(self.projects_dir):
            return projects

        for item in os.listdir(self.projects_dir):
            item_path = os.path.join(self.projects_dir, item)
            if os.path.isdir(item_path) and item.startswith("project-"):
                meta = self._read_project_meta(item)
                projects.append({
                    "project_id": item,
                    "project_path": item_path,
                    "user_input": meta.get("user_input", "")[:50] + "..." if meta.get("user_input") else "",
                    "created_at": meta.get("created_at", ""),
                    "feedback_count": len(meta.get("feedbacks", []))
                })

        return sorted(projects, key=lambda x: x.get("created_at", ""), reverse=True)

    @traceable(name="检索相关项目")
    def search_relevant_projects(self, user_input: str, limit: int = 3) -> List[Dict[str, Any]]:
        all_projects = self.list_projects()
        if not all_projects:
            return []

        project_summaries = []
        for project in all_projects:
            meta = self._read_project_meta(project["project_id"])
            summary = f"项目ID: {project['project_id']}\n用户需求: {meta.get('user_input', '')}\n技术方案: {meta.get('team_results', {}).get('tech_team', '')[:100]}\n反馈: {'; '.join(f.get('feedback', '')[:50] for f in meta.get('feedbacks', []))}"
            project_summaries.append((project, summary))

        prompt = f"""以下是历史项目列表，请找出与用户需求最相关的项目：

用户需求：{user_input}

历史项目：
{chr(10).join([f"{i+1}. {summary}" for i, (_, summary) in enumerate(project_summaries)])}

请返回最相关的项目序号，用逗号分隔（如：1,3），最多{limit}个。不要返回其他内容。"""

        try:
            response = llm.invoke([HumanMessage(content=prompt)])
            indices = [int(i.strip()) - 1 for i in response.content.strip().split(',') if i.strip().isdigit()]
            relevant = []
            for idx in indices[:limit]:
                if 0 <= idx < len(project_summaries):
                    project, _ = project_summaries[idx]
                    meta = self._read_project_meta(project["project_id"])
                    relevant.append({
                        "project_id": project["project_id"],
                        "project_path": project["project_path"],
                        "user_input": meta.get("user_input", ""),
                        "team_results": meta.get("team_results", {}),
                        "feedbacks": meta.get("feedbacks", []),
                        "generated_files": meta.get("generated_files", [])
                    })
            return relevant
        except Exception as e:
            return all_projects[:limit]

    @traceable(name="获取项目上下文")
    def get_project_context(self, user_input: str) -> str:
        relevant_projects = self.search_relevant_projects(user_input, limit=2)
        if not relevant_projects:
            return ""

        context_parts = []
        for project in relevant_projects:
            feedbacks = "\n".join([f"- {f['feedback']}" for f in project.get("feedbacks", [])])
            context = f"""【参考项目: {project['project_id']}】
用户需求: {project.get('user_input', '')}
技术方案: {project.get('team_results', {}).get('tech_team', '')[:200]}
用户反馈: {feedbacks if feedbacks else '无'}
"""
            context_parts.append(context)

        return "\n".join(context_parts)


@traceable(name="创建项目管理器")
def create_project_manager(projects_dir: str = None) -> ProjectManager:
    return ProjectManager(projects_dir)
