# import streamlit as st
# import os
# from dotenv import load_dotenv, find_dotenv
# from agent import Agent  # Assuming you put your agent logic in agent.py

# # 1. Load the .env from the parent directory
# load_dotenv(find_dotenv())
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# # 2. Page Configuration
# st.set_page_config(page_title="AI Agent Chat", page_icon="🤖", layout="centered")
# st.title("ReAct Agent")
# st.markdown("---")

# # 3. Initialize Agent & History
# if "agent" not in st.session_state:
#     st.session_state.agent = Agent(api_key=GROQ_API_KEY)

# if "messages" not in st.session_state:
#     st.session_state.messages = []

# # 4. Display Chat History
# for message in st.session_state.messages:
#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])

# # 5. User Input
# if prompt := st.chat_input("What would you like to ask?"):
#     # Add user message to UI
#     st.session_state.messages.append({"role": "user", "content": prompt})
#     with st.chat_message("user"):
#         st.markdown(prompt)

#     # 6. Generate Assistant Response
#     with st.chat_message("assistant"):
#         # You can add a spinner for better UX while the agent "thinks"
#         with st.spinner("Thinking..."):
#             response = st.session_state.agent.query(prompt)
#             st.markdown(response)
            
#     # Save assistant response to history
#     st.session_state.messages.append({"role": "assistant", "content": response})









import streamlit as st
import os
import re
from dotenv import load_dotenv, find_dotenv
from agent import Agent, known_actions 

# 1. Load Environment
load_dotenv(find_dotenv())
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# 2. Page Configuration & UI Styling
st.set_page_config(page_title="AI Agent Chat", page_icon="🤖", layout="centered")

st.markdown("""
    <style>
    .main-title { text-align: center; font-size: 3rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0px; }
    .sub-title { text-align: center; font-size: 1.2rem; color: #A0A0A0; margin-bottom: 30px; }
    .stChatMessage { border-radius: 15px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="main-title">ReAct Agent</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Intelligent Reasoning • Tools • Answers</p>', unsafe_allow_html=True)
st.markdown("---")

# 3. Initialize Session State
if "agent" not in st.session_state:
    from agent import prompt as react_system_prompt
    st.session_state.agent = Agent(system=react_system_prompt)

if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        # If the message contains thinking logic, we split it for historical display
        if message["role"] == "assistant" and "--- Reasoning ---" in message["content"]:
            parts = message["content"].split("--- Final Answer ---")
            with st.expander("View Reasoning Steps"):
                st.markdown(parts[0].replace("--- Reasoning ---", ""))
            st.markdown(parts[1])
        else:
            st.markdown(message["content"])

# 5. Chat Input & Processing
if user_query := st.chat_input("What would you like to ask?"):
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        # We use these to store steps for the history
        reasoning_steps = ""
        final_answer = ""
        
        # Create an expander that is CLOSED by default
        with st.expander("View Reasoning Steps", expanded=False):
            reasoning_container = st.container()
            
            max_turns = 5
            current_prompt = user_query
            
            for i in range(max_turns):
                if not current_prompt or not current_prompt.strip():
                    break
                
                result = st.session_state.agent(current_prompt)
                
                # Check for actions
                action_re = re.compile(r'^Action: (\w+): (.*)$')
                lines = result.split('\n')
                actions = [action_re.match(l) for l in lines if action_re.match(l)]
                
                # If there's an Answer in the result, extract it
                if "Answer:" in result:
                    # Everything before "Answer:" is reasoning
                    parts = result.split("Answer:")
                    reasoning_steps += parts[0]
                    reasoning_container.markdown(parts[0])
                    final_answer = parts[1].strip()
                    break
                else:
                    reasoning_steps += result + "\n\n"
                    reasoning_container.markdown(result)
                
                if actions:
                    action, action_input = actions[0].groups()
                    if action in known_actions:
                        observation = known_actions[action](action_input)
                        obs_text = f"Observation: {observation}"
                        reasoning_steps += f"\n**{obs_text}**\n\n"
                        reasoning_container.info(obs_text)
                        current_prompt = obs_text
                    else:
                        break
                else:
                    final_answer = result.replace("Answer:", "").strip()
                    break

        # Display ONLY the final answer in the main chat bubble
        st.markdown(final_answer)
        
        # Save a structured message to history so we can parse it later
        history_entry = f"--- Reasoning ---\n{reasoning_steps}\n--- Final Answer ---\n{final_answer}"
        st.session_state.messages.append({"role": "assistant", "content": history_entry})