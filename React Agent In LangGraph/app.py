import streamlit as st
import os
from langchain_core.messages import HumanMessage
from graph_agent import LangGraphAgent

# Use os.getenv which now has the keys we injected
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
TAVILY_API_KEY = os.getenv('TAVILY_API_KEY')

if not GROQ_API_KEY or not TAVILY_API_KEY:
    st.error("Still missing keys! Try restarting the Colab runtime and running the injection cell.")
    st.stop()

st.set_page_config(page_title="LangGraph Agent", page_icon="🤖")
st.title("🌐 LangGraph Research Agent")

if "graph_agent" not in st.session_state:
    st.session_state.graph_agent = LangGraphAgent(
        "You are a helpful research assistant.", 
        GROQ_API_KEY, 
        TAVILY_API_KEY
    )
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        final_text = ""
        # We use st.status to hide the "Thinking" by default but allow unhiding
        with st.status("Agent is working...", expanded=False) as status:
            for event in st.session_state.graph_agent.graph.stream({"messages": [HumanMessage(content=prompt)]}):
                for node, value in event.items():
                    if node == "action":
                        st.write("🔍 Searching for information...")
                    elif node == "llm":
                        st.write("🧠 Reasoning...")
                        res = value['messages'][-1].content
                        if res: final_text = res
            status.update(label="Research Complete!", state="complete")
        
        st.markdown(final_text)
        st.session_state.messages.append({"role": "assistant", "content": final_text})