import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv(Path(__file__).parent.parent / ".env")

SYSTEM_PROMPT = """You are a planning agent. Break the user's goal into 2-3 concrete steps.

Each step must be doable by a worker agent that has exactly these tools:
- get_weather(city) — gets live weather for a city
- search_github(query, language) — searches GitHub repos
- get_top_hn_stories(count) — gets top Hacker News stories

Return only valid JSON in this format:
{"steps": [{"step": 1, "task": "...concise task description..."}]}

Keep each task short and specific. No steps that require tools you don't have."""


async def plan(goal: str) -> list[dict]:
    """Ask the Planner agent to break a goal into executable steps."""
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    response = await client.chat.completions.create(
        model="gpt-4o",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": goal},
        ],
    )

    data = json.loads(response.choices[0].message.content)
    return data["steps"]
