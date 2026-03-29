from typing import TypedDict,NotRequired,Any
from langgraph.graph import StateGraph, START, END
from IPython.display import display,Image

class BasicState(TypedDict,total=False):
    amount_usd: float
    total_inr : float
    total_usd : float

def calc_total(state: BasicState ) -> dict[str, Any]:
    return {'total_usd' : state['amount_usd'] * 1.08}

def convert_to_inr(state: BasicState ):
    return {"total_inr": state["total_usd"] * 94.0}


builder = StateGraph(BasicState)

builder.add_node("node1", calc_total)
builder.add_node("node2", convert_to_inr)

builder.add_edge(START, "node1")
builder.add_edge("node1", "node2")
builder.add_edge("node2", END)

graph = builder.compile()
display(Image(graph.get_graph().draw_mermaid_png()))

print(graph.invoke({"amount_usd": 100}))