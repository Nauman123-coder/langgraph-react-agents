# import re
# from groq import Groq

# class Agent:
#     def __init__(self, api_key):
#         self.client = Groq(api_key=api_key)
#         self.system_prompt = """
#         You run in a loop of Thought, Action, PAUSE, Observation.
#         At the end of the loop you output an Answer.
#         Use Thought to describe your thoughts about the question.
#         Use Action to run one of the actions available to you - then return PAUSE.
#         Observation will be the result of running those actions.
#         """

#     def query(self, question):
#         # Insert your ReAct logic here (the loop that handles actions)
#         # For now, this returns a placeholder response
#         chat_completion = self.client.chat.completions.create(
#             messages=[{"role": "user", "content": question}],
#             model="llama-3.3-70b-versatile",
#         )
#         return chat_completion.choices[0].message.content


import os
import re
from groq import Groq

# 1. Define the Prompt
prompt = """
You run in a loop of Thought, Action, PAUSE, Observation.
At the end of the loop you output an Answer
Use Thought to describe your thoughts about the question you have been asked.
Use Action to run one of the actions available to you - then return PAUSE.
Observation will be the result of running those actions.

Your available actions are:

calculate:
e.g. calculate: 4 * 7 / 3
Runs a calculation and returns the number - uses Python syntax

average_dog_weight:
e.g. average_dog_weight: Collie
returns average weight of a dog when given the breed
""".strip()

# 2. Define Helper Functions for Tools
def calculate(what):
    try:
        return eval(what)
    except Exception as e:
        return str(e)

def average_dog_weight(name):
    name = name.lower()
    if "scottish terrier" in name:
        return "20 lbs"
    elif "border collie" in name:
        return "37 lbs"
    elif "toy poodle" in name:
        return "7 lbs"
    else:
        return "50 lbs"

known_actions = {"calculate": calculate, "average_dog_weight": average_dog_weight}

# 3. Define the Agent Class
class Agent:
    def __init__(self, system=""):
        self.system = system
        self.messages = []
        if self.system:
            self.messages.append({"role": "system", "content": system})
        
        # Initialize Groq client
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    def __call__(self, message):
        # Safety check: do not append empty messages to history
        if not message or not message.strip():
            return "Error: Received an empty prompt."
            
        self.messages.append({"role": "user", "content": message})
        result = self.execute()
        self.messages.append({"role": "assistant", "content": result})
        return result

    def execute(self):
        # llama-3.3-70b-versatile is excellent for ReAct reasoning
        completion = self.client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        temperature=0,
                        messages=self.messages)
        return completion.choices[0].message.content