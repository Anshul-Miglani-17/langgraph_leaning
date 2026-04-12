
from dotenv import load_dotenv


load_dotenv()
from typing_extensions import Literal,TypedDict
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph,START,END
from langgraph.graph.message import add_messages
from IPython.display import display
from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import StructuredTool
from langgraph.types import Command,interrupt


class State(TypedDict):
    messages : Annotated[list,add_messages]

def stock_price(symbol : str) -> dict:
    return {
        "price" :{
            "AMZN" : 100.1,
            "APPL" : 10.1
        }.get(symbol,0)
    }

stock_price_tool = StructuredTool.from_function(
    func=stock_price,
    name="stock_price",
    description="Get stock price for a given symbol"
)

def buy_stock(symbol : str, quantity : int, total_price : float) -> str:
    decision = interrupt(f"approve buying {symbol}, quantity {quantity}, total {total_price}")
    if decision == "yes":
        return f"stocks purchased {symbol}, quantity {quantity}, total {total_price}"
    else:
        return f"declined"

buy_stock_tool = StructuredTool.from_function(
    func=buy_stock,
    name="buy_stock",
    description=" buy stock for quantity mentioned for a given symbol"
)

stock_price_tool = StructuredTool.from_function(
    func=stock_price,
    name="stock_price",
    description="Get stock price for a given symbol"
)



tools = [stock_price_tool,buy_stock_tool]

llm = init_chat_model("google_genai:gemini-2.5-flash")
llm_with_tools = llm.bind_tools(tools)

from langgraph.prebuilt import ToolNode,tools_condition
from langgraph.checkpoint.memory import MemorySaver
memory  = MemorySaver()
def chatbot(state: State) -> dict[str, list]:
    return {"messages": [llm_with_tools.invoke(state["messages"])]}


builder = StateGraph(State)
builder.add_node("chatbot", chatbot)
builder.add_node("tools",ToolNode(tools))

builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot",tools_condition)
builder.add_edge("tools","chatbot")

graph = builder.compile(checkpointer=memory)

display(graph)

config = {'configurable' : {'thread_id' : 1 }}
state = graph.invoke({"messages": [{"role": "user", "content": "i want to purchase AMZN Stock. what will be the price for 100 stocks?"}]},config=config)
print(state["messages"][-1].content)

state = graph.invoke({"messages": [{"role": "user", "content": "please go ahead with purchase of stocks"}]},config=config)
print(state["messages"][-1].content)

decision = input("approve buying 100 stocks?")
state = graph.invoke(Command(resume=decision),config=config)
print(state["messages"][-1].content)
