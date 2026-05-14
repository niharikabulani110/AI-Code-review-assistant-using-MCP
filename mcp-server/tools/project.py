import httpx

from tools.client import headers, url, encode


async def get_project_details(project_path: str) -> str:
    """
    Fetch details about a GitLab project.

    project_path should be in the format 'namespace/repo' (e.g. 'myteam/backend-api').
    Use this first to understand the project before reviewing a merge request.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            url(f"/projects/{encode(project_path)}"),
            headers=headers(),
            timeout=10.0,
        )
        response.raise_for_status()
        p = response.json()

    return (
        f"Project: {p['name_with_namespace']}\n"
        f"Description: {p.get('description') or 'None'}\n"
        f"Default branch: {p.get('default_branch', 'main')}\n"
        f"Visibility: {p.get('visibility', 'unknown')}\n"
        f"Stars: {p.get('star_count', 0)}\n"
        f"Open issues: {p.get('open_issues_count', 0)}\n"
        f"Last activity: {p.get('last_activity_at', 'unknown')}\n"
        f"URL: {p.get('web_url', '')}"
    )
