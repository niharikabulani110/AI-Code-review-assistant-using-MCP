import asyncio
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

load_dotenv(Path(__file__).parent.parent / ".env")

SERVER_PATH = Path(__file__).parent.parent / "mcp-server" / "server.py"


def build_openai_tools(mcp_tools) -> list[dict]:
    """Convert MCP tool definitions into OpenAI's tool format."""
    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.inputSchema,
            },
        }
        for tool in mcp_tools
    ]


async def run_agent(user_message: str) -> None:
    """Run the agent loop for a single user message."""
    server_params = StdioServerParameters(
        command="python",
        args=[str(SERVER_PATH)],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Fetch tools from the MCP server
            tools_result = await session.list_tools()
            tools = build_openai_tools(tools_result.tools)

            print(f"\nLoaded {len(tools)} tools: {[t['function']['name'] for t in tools]}\n")
            print(f"You: {user_message}\n")

            client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are an expert code reviewer. When asked to review a merge request, "
                        "always: 1) fetch project details, 2) fetch MR details, 3) read the diff, "
                        "4) check existing comments, 5) post a thorough review covering correctness, "
                        "security, performance, and code style. Be specific and actionable."
                    ),
                },
                {"role": "user", "content": user_message},
            ]

            # Agent loop — runs until the model stops calling tools
            while True:
                response = await client.chat.completions.create(
                    model="gpt-4o",
                    tools=tools,
                    messages=messages,
                )

                message = response.choices[0].message
                messages.append(message)

                if message.tool_calls:
                    for tool_call in message.tool_calls:
                        name = tool_call.function.name
                        args = json.loads(tool_call.function.arguments)

                        print(f"→ Calling: {name}({args})")
                        result = await session.call_tool(name, args)

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result.content[0].text,
                        })
                else:
                    # Model is done — print the final answer
                    print(f"\nAssistant: {message.content}\n")
                    break


if __name__ == "__main__":
    question = input("Ask something: ")
    asyncio.run(run_agent(question))
