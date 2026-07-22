from langgraph.graph import StateGraph, END

from state import AgentState
from nodes.ceo_node import ceo_node
from nodes.tech_team_node import tech_team_node
from nodes.dev_team_node import dev_team_node
from nodes.business_team_node import business_team_node
from nodes.content_team_node import content_team_node
from nodes.coordinator_node import coordinator_node


def create_workflow():
    workflow = StateGraph(AgentState)
    for node_name in ["ceo", "tech_team", "dev_team", "business_team", "content_team", "coordinator"]:
        node_func = globals()[f"{node_name}_node"]
        workflow.add_node(node_name, node_func)
    workflow.set_entry_point("ceo")
    for team in ["tech_team", "dev_team", "business_team", "content_team"]:
        workflow.add_edge("ceo", team)
        workflow.add_edge(team, "coordinator")
    workflow.add_edge("coordinator", END)
    return workflow.compile()