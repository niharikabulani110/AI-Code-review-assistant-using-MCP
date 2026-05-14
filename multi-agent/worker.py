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


async def execute(task: str, session: ClientSession) -> str:
    """Execute a single task using MCP tools. Returns the result as a string."""
    tools_result = await session.list_tools()
    tools = build_openai_tools(tools_result.tools)

    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    messages = [
        {
            "role": "system",
            "content": "You are a worker agent. Complete the given task using your tools. Be concise.",
        },
        {"role": "user", "content": task},
    ]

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

                print(f"    → Worker calling: {name}({args})")
                result = await session.call_tool(name, args)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result.content[0].text,
                })
        else:
            return message.content
