from typing import TypedDict, List, Dict, Any, Annotated, Optional
import operator
from langchain_core.messages import BaseMessage


class ReActStep(TypedDict):
    thought: str
    action: str
    action_args: Optional[Dict[str, Any]]
    observation: str


class AgentState(TypedDict):
    user_input: str
    task_breakdown: Dict[str, Any]
    tech_team_result: str
    business_team_result: str
    content_team_result: str
    dev_team_result: str
    generated_files: List[Dict]
    final_report: str
    messages: Annotated[List[BaseMessage], operator.add]
    current_stage: Annotated[str, lambda x, y: y]
    react_history: List[ReActStep]
    project_id: str
    project_path: str