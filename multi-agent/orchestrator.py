import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

from planner import plan
from worker import execute

load_dotenv(Path(__file__).parent.parent / ".env")

SERVER_PATH = Path(__file__).parent.parent / "mcp-server" / "server.py"


async def summarize(goal: str, results: list[dict]) -> str:
    """Ask GPT to write a final summary combining all worker results."""
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    combined = "\n\n".join(
        f"Step {r['step']}: {r['task']}\nResult: {r['result']}" for r in results
    )

    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are a summarizer. Given a goal and research results, write a clear, concise summary.",
            },
            {
                "role": "user",
                "content": f"Goal: {goal}\n\nResearch collected:\n{combined}",
            },
        ],
    )

    return response.choices[0].message.content


async def run(goal: str) -> None:
    print(f"\nGoal: {goal}\n")
    print("=" * 60)

    # Step 1 — Planner breaks the goal into steps
    print("\nPlanner thinking...\n")
    steps = await plan(goal)

    for s in steps:
        print(f"  Step {s['step']}: {s['task']}")

    print("\n" + "=" * 60)

    # Step 2 — Worker executes each step using MCP tools
    server_params = StdioServerParameters(
        command="python",
        args=[str(SERVER_PATH)],
    )

    results = []
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            for s in steps:
                print(f"\nWorker executing step {s['step']}: {s['task']}")
                result = await execute(s["task"], session)
                results.append({"step": s["step"], "task": s["task"], "result": result})
                print(f"  Done.\n")

    # Step 3 — Summarize all results
    print("=" * 60)
    print("\nSummarizing...\n")
    summary = await summarize(goal, results)

    print("FINAL SUMMARY")
    print("=" * 60)
    print(summary)
    print()


if __name__ == "__main__":
    goal = input("Enter your goal: ")
    asyncio.run(run(goal))
