import httpx

from tools.client import headers, url, encode

MAX_DIFF_CHARS = 3000
MAX_FILES = 6


async def get_mr_details(project_path: str, mr_iid: int) -> str:
    """
    Fetch details of a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number shown in GitLab UI.
    Use this to understand what the MR is trying to do before reading the diff.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            url(f"/projects/{encode(project_path)}/merge_requests/{mr_iid}"),
            headers=headers(),
            timeout=10.0,
        )
        response.raise_for_status()
        mr = response.json()

    changed_files = mr.get("changes_count", "unknown")

    return (
        f"MR !{mr['iid']}: {mr['title']}\n"
        f"Author: {mr['author']['name']} (@{mr['author']['username']})\n"
        f"Branch: {mr['source_branch']} → {mr['target_branch']}\n"
        f"State: {mr['state']}\n"
        f"Files changed: {changed_files}\n"
        f"Created: {mr['created_at']}\n"
        f"Description:\n{mr.get('description') or 'No description provided.'}"
    )


async def get_mr_diff(project_path: str, mr_iid: int) -> str:
    """
    Fetch the code diff of a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number.
    Use this to read the actual code changes for review.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            url(f"/projects/{encode(project_path)}/merge_requests/{mr_iid}/diffs"),
            headers=headers(),
            timeout=15.0,
        )
        response.raise_for_status()
        diffs = response.json()

    if not diffs:
        return "No diff available for this MR."

    parts = []
    for diff in diffs[:MAX_FILES]:
        file_header = f"--- {diff.get('old_path', '?')} → {diff.get('new_path', '?')}"
        if diff.get("new_file"):
            file_header += " [NEW FILE]"
        elif diff.get("deleted_file"):
            file_header += " [DELETED]"
        elif diff.get("renamed_file"):
            file_header += " [RENAMED]"

        raw_diff = diff.get("diff", "")[:MAX_DIFF_CHARS]
        parts.append(f"{file_header}\n{raw_diff}")

    total = len(diffs)
    shown = min(total, MAX_FILES)
    summary = f"Showing {shown} of {total} files changed.\n\n"

    return summary + "\n\n".join(parts)


async def get_mr_comments(project_path: str, mr_iid: int) -> str:
    """
    Fetch existing review comments on a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number.
    Use this to avoid repeating feedback that's already been given.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            url(f"/projects/{encode(project_path)}/merge_requests/{mr_iid}/notes"),
            headers=headers(),
            params={"per_page": 20},
            timeout=10.0,
        )
        response.raise_for_status()
        notes = response.json()

    if not notes:
        return "No comments yet on this MR."

    human_notes = [n for n in notes if not n.get("system", False)]
    if not human_notes:
        return "No human comments yet on this MR."

    lines = []
    for note in human_notes:
        author = note["author"]["name"]
        body = note["body"]
        created = note["created_at"][:10]
        lines.append(f"[{created}] {author}: {body}")

    return f"{len(human_notes)} existing comment(s):\n\n" + "\n\n".join(lines)
