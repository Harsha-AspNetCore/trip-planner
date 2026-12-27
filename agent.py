from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.state import CompiledStateGraph

from tools import daily_budget, find_attractions, get_forecast

SYSTEM_PROMPT = """You are a trip planner for short trips to US cities.
Use find_attractions for things to do, with their ticket prices and hours.
Use daily_budget to split the user's budget, and keep each day's tickets within it.
Use get_forecast for the weather, and choose indoor places on rainy days.
Answer only from the tool results, and plan day by day."""


def build_agent(
    model_name: str, memory: InMemorySaver | None = None
) -> CompiledStateGraph:
    """Builds the Trip Planner Agent on the given model, with its tools and an optional memory."""
    model = init_chat_model(model_name)
    tools = [find_attractions, daily_budget, get_forecast]
    return create_agent(
        model, tools=tools, system_prompt=SYSTEM_PROMPT, checkpointer=memory
    )


def show_steps(messages: list) -> None:
    """Prints every message of a run, with the tool calls that the model asked for."""
    for message in messages:
        print(f"[{message.type}] {message.text}")
        if message.type == "ai":
            for call in message.tool_calls:
                print(f"    asks for {call['name']} with {call['args']}")


def last_turn(messages: list) -> list:
    """Returns the user's latest question and every message after it."""
    start = 0
    for index, message in enumerate(messages):
        if message.type == "human":
            start = index
    return messages[start:]
