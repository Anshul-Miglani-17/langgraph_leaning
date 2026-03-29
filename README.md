1. 🧠 Graph-based workflow (MOST IMPORTANT)

LangGraph is built around nodes + edges (like a flowchart)

Node = function (LLM call / logic)
Edge = how control flows

👉 Think:

User Input → Process → Decide → Output



2. 🧾 State (central concept)

LangGraph passes a shared state object between nodes.

Usually defined using TypedDict:

from typing import TypedDict

class State(TypedDict):
    input: str
    output: str

💡 Every node reads/writes this state.


3. 🔄 Nodes (your logic units)

Each node is just a function:

def process(state: State):
    return {"output": state["input"] + " processed"}

