# Trip Planner Agent

An AI agent that plans short trips to US cities in a Streamlit chat page. It finds attractions, splits a budget into a daily amount and reads the live weather forecast from Open-Meteo, with LangChain's `create_agent`, Python tools and conversation memory, on a local Ollama model or on Gemini's free tier.

![The Trip Planner Agent's chat page](screenshot.png)

## Run it

1. Install [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com), then pull the model named in `.env.example`.
2. Copy `.env.example` to `.env`. For Gemini, add a key from Google AI Studio.
3. Run `uv run streamlit run app.py`.

The attractions and their prices in `attractions.json` are sample data for practice.
