import os
import operator
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage, ToolMessage
from langchain_groq import ChatGroq

class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]

from langchain_tavily import TavilySearch

class LangGraphAgent:
    def __init__(self, system_prompt, groq_key, tavily_key):
        self.system = system_prompt
        
        # Change TavilySearchResults to TavilySearch
        tool = TavilySearch(max_results=3, tavily_api_key=tavily_key)
        self.tools = {tool.name: tool}
        
        # Initialize Model
        model = ChatGroq(model="llama-3.3-70b-versatile", temperature=0, groq_api_key=groq_key)
        self.model = model.bind_tools([tool])

        builder = StateGraph(AgentState)
        builder.add_node("llm", self.call_groq)
        builder.add_node("action", self.take_action)
        builder.add_conditional_edges("llm", self.exists_action, {True: "action", False: END})
        builder.add_edge("action", "llm")
        builder.set_entry_point("llm")
        self.graph = builder.compile()

    def exists_action(self, state: AgentState):
        return len(state['messages'][-1].tool_calls) > 0

    def call_groq(self, state: AgentState):
        messages = state['messages']
        if self.system:
            messages = [SystemMessage(content=self.system)] + messages
        return {'messages': [self.model.invoke(messages)]}

    def take_action(self, state: AgentState):
        tool_calls = state['messages'][-1].tool_calls
        results = []
        for t in tool_calls:
            result = self.tools[t['name']].invoke(t['args'])
            results.append(ToolMessage(tool_call_id=t['id'], name=t['name'], content=str(result)))
        return {'messages': results}