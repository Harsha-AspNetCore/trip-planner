import os
import uuid

import streamlit as st
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver

from agent import build_agent, last_turn


def show_message(message: dict) -> None:
    """Shows one chat message, with the tools that the agent used for it."""
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message["tools"]:
            with st.expander("Tools used"):
                st.write(", ".join(message["tools"]))


load_dotenv()
st.set_page_config(page_title="Trip Planner Agent", page_icon=":material/luggage:")
st.title("Trip Planner Agent")
st.caption("Find places to see, a daily budget and the weather, for a US city.")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.messages = []
    st.session_state.memory = InMemorySaver()

provider = st.sidebar.selectbox("Model", ["Local, with Ollama", "Cloud, with Gemini"])
if st.sidebar.button("New chat"):
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.messages = []

for message in st.session_state.messages:
    show_message(message)

question = st.chat_input("Ask about a trip to a US city")
if question:
    asked = {"role": "user", "content": question, "tools": []}
    st.session_state.messages.append(asked)
    show_message(asked)
    if provider == "Local, with Ollama":
        model_name = os.getenv("MODEL")
    else:
        model_name = os.getenv("CLOUD_MODEL")
    agent = build_agent(model_name, st.session_state.memory)
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    request = {"messages": [{"role": "user", "content": question}]}
    with st.spinner("Thinking..."):
        result = agent.invoke(request, config)
    turn = last_turn(result["messages"])
    tools = [message.name for message in turn if message.type == "tool"]
    reply = result["messages"][-1].text
    answer = {"role": "assistant", "content": reply, "tools": tools}
    st.session_state.messages.append(answer)
    show_message(answer)
