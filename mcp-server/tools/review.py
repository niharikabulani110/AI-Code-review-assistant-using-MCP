import httpx

from tools.client import headers, url, encode


async def post_mr_review(project_path: str, mr_iid: int, body: str) -> str:
    """
    Post a code review comment on a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number, body: the review text.
    Use this after reading the diff and existing comments to post your review.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            url(f"/projects/{encode(project_path)}/merge_requests/{mr_iid}/notes"),
            headers=headers(),
            json={"body": body},
            timeout=10.0,
        )
        response.raise_for_status()
        note = response.json()

    return f"Review posted successfully. Note ID: {note['id']} at {note['created_at']}"
