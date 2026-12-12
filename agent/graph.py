"""LangGraph agent: START -> llm -> (tools -> llm)* -> END"""
from typing import Annotated, TypedDict
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from agent.tools import ALL_TOOLS

SYSTEM_PROMPT = SystemMessage(content=(
    "You are a precise research and data-analysis assistant. "
    "Use wikipedia_search for factual lookup, calculator for arithmetic, "
    "plot_maker for charts, citation_generator for APA 7 references, "
    "text_summarizer for concise summaries, and csv_analyzer for data in CSV files. "
    "Use tools only when needed, chain tools for multi-step requests, and report "
    "intermediate calculations and chart file paths clearly."))

class State(TypedDict):
    messages: Annotated[list, add_messages]   # state with add_messages reducer

def build_graph(llm):
    llm_with_tools = llm.bind_tools(ALL_TOOLS)          # tools bound to the LLM

    def llm_node(state: State):
        return {"messages": [llm_with_tools.invoke([SYSTEM_PROMPT] + state["messages"])]}

    g = StateGraph(State)
    g.add_node("llm", llm_node)
    g.add_node("tools", ToolNode(ALL_TOOLS))             # executes requested tools
    g.add_edge(START, "llm")
    g.add_conditional_edges("llm", tools_condition)      # tool call? -> "tools", else END
    g.add_edge("tools", "llm")                           # loop back for multi-step reasoning
    return g.compile()
