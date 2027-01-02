import os
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from IPython.display import Image, display
import gradio as gr
from langgraph.graph import StateGraph
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from pydantic import BaseModel
import random

# Our favorite first step! Crew was doing this for us, by the way.
load_dotenv(override=True)

### Step 1: Define the State object

#Define the State object | You can use any python object; but it's most common to use a TypedDict or a Pydantic BaseModel.

# Step 1: Define the State object
class State(BaseModel):
    messages: Annotated[list, add_messages]


# Step 2: Start the Graph Builder with this State class
graph_builder = StateGraph(State)


### Step 3: Create a Node | A node can be any python function. The reducer that we set before gets automatically called to combine this response with previous responses


OPENAI_MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME") or "gpt-4o-mini"
llm = ChatOpenAI(model=OPENAI_MODEL)

def chatbot_node(old_state: State) -> State:
    response = llm.invoke(old_state.messages)
    new_state = State(messages=[response])
    return new_state

graph_builder.add_node("chatbot", chatbot_node)

### Step 4: Create Edges

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

### Step 5: Compile the Graph

graph = graph_builder.compile()

def chat(user_input: str, history):
    initial_state = State(messages=[{"role": "user", "content": user_input}])
    result = graph.invoke(initial_state)
    print(result)
    return result['messages'][-1].content


# Gradio 6: no type="messages" (removed — causes TypeError)
gr.ChatInterface(fn=chat).launch()

