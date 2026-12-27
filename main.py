import os

from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver

from agent import build_agent, last_turn, show_steps


def main():
    load_dotenv()
    agent = build_agent(os.getenv("MODEL"), InMemorySaver())
    thread = 1
    print("Ask about a trip. Type new for a new conversation, or quit to stop.")
    while True:
        question = input(f"You (thread {thread}): ").strip()
        if question in ("", "quit"):
            break
        if question == "new":
            thread += 1
            continue
        config = {"configurable": {"thread_id": str(thread)}}
        result = agent.invoke(
            {"messages": [{"role": "user", "content": question}]}, config
        )
        messages = result["messages"]
        show_steps(last_turn(messages))
        tokens = messages[-1].usage_metadata["input_tokens"]
        print(f"Thread {thread}: {len(messages)} messages, {tokens} input tokens")


if __name__ == "__main__":
    main()
