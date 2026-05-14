# AI Code Review Assistant

An AI-powered code reviewer that connects to GitLab via MCP (Model Context Protocol), reads merge requests, and posts structured reviews — automatically.

Built with GPT-4o, the Anthropic MCP SDK, and the GitLab API.

---

## What It Does

Point it at any GitLab merge request and it will:

1. Fetch the project context
2. Read the MR description and metadata
3. Analyse the full code diff
4. Check existing review comments
5. Post a thorough review covering correctness, security, performance, and code style

---

## Architecture

```
You
 │
 ▼
agent/agent.py          ← GPT-4o agent loop
 │
 ▼
mcp-server/server.py    ← MCP server (tool registry)
 │
 ├── get_project_details
 ├── get_mr_details
 ├── get_mr_diff
 ├── get_mr_comments
 └── post_mr_review
         │
         ▼
  GitLab API (your instance)
```

The agent and MCP server communicate over the Model Context Protocol — the emerging standard for connecting AI models to external tools and systems.

---

## Tech Stack

- **Python 3.11+**
- **OpenAI GPT-4o** — the reasoning model
- **MCP (Model Context Protocol)** — tool connectivity layer
- **httpx** — async HTTP client for GitLab API calls
- **python-dotenv** — environment management

---

## Project Structure

```
code-review-assistant/
├── .env                    ← your credentials (never committed)
├── mcp-server/
│   ├── server.py           ← MCP server entry point
│   └── tools/
│       ├── client.py       ← shared GitLab API helpers
│       ├── project.py      ← get_project_details tool
│       ├── mr.py           ← get_mr_details, get_mr_diff, get_mr_comments tools
│       └── review.py       ← post_mr_review tool
├── agent/
│   └── agent.py            ← GPT-4o agent with MCP tool use
└── multi-agent/
    ├── orchestrator.py     ← runs the planner → worker chain
    ├── planner.py          ← breaks goals into steps
    └── worker.py           ← executes each step using MCP tools
```

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/code-review-assistant.git
cd code-review-assistant
```

### 2. Install dependencies

```bash
pip install openai mcp httpx python-dotenv
```

### 3. Configure environment

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
GITLAB_TOKEN=glpat-xxxxxxxxxxxxxxxx
GITLAB_URL=https://your-gitlab-instance.com
```

- **OpenAI API key** — [platform.openai.com](https://platform.openai.com)
- **GitLab token** — Settings → Access Tokens → select `api` scope

---

## Usage

### Single Agent — Review an MR

```bash
cd agent
python agent.py
```

When prompted:
```
Ask something: Review MR !71 in myteam/backend-api
```

The agent will fetch the project, read the diff, check comments, and post the review on GitLab.

### Multi-Agent — Research + Review

```bash
cd multi-agent
python orchestrator.py
```

When prompted:
```
Enter your goal: Review all open MRs in myteam/backend-api and summarise the findings
```

A Planner agent breaks the goal into steps. A Worker agent executes each step using the MCP tools.

---

## How It Works

### MCP (Model Context Protocol)

MCP is the emerging standard (97M+ monthly downloads) for connecting AI models to external tools. Instead of hardcoding API calls, you define tools in a server — and any MCP-compatible model can discover and use them automatically.

```python
@mcp.tool()
async def get_mr_diff(project_path: str, mr_iid: int) -> str:
    """Fetch the code diff of a GitLab merge request."""
    ...
```

The model reads the function name, parameters, and docstring — and decides when to call it.

### Agent Loop

```
User message
     ↓
GPT-4o thinks: do I need a tool?
     ↓ YES
Call MCP tool → get result → think again
     ↓ NO
Return final answer
```

This loop runs until the model has enough information to write the review.

---

## Why This Matters

Only 11% of enterprises successfully run AI agents in production (Gartner, 2026). The gap between "AI demo" and "AI in production" is exactly what this project bridges — real APIs, real auth, real error handling, real output posted back to the system.

This is the pattern Forward Deployed Engineers build at AI companies every day.

---

## Author

**Niharika Bulani** — Backend Engineer building toward Forward Deployed Engineering  
[LinkedIn](https://linkedin.com/in/YOUR_PROFILE) · [GitHub](https://github.com/YOUR_USERNAME)
