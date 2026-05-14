from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv(Path(__file__).parent.parent / ".env")

from tools.project import get_project_details as _get_project_details
from tools.mr import get_mr_details as _get_mr_details
from tools.mr import get_mr_diff as _get_mr_diff
from tools.mr import get_mr_comments as _get_mr_comments
from tools.review import post_mr_review as _post_mr_review

mcp = FastMCP("code-review-assistant")


@mcp.tool()
async def get_project_details(project_path: str) -> str:
    """
    Fetch details about a GitLab project.

    project_path should be in the format 'namespace/repo' (e.g. 'myteam/backend-api').
    Use this first to understand the project before reviewing a merge request.
    """
    return await _get_project_details(project_path)


@mcp.tool()
async def get_mr_details(project_path: str, mr_iid: int) -> str:
    """
    Fetch details of a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number shown in GitLab UI.
    Use this to understand what the MR is trying to do before reading the diff.
    """
    return await _get_mr_details(project_path, mr_iid)


@mcp.tool()
async def get_mr_diff(project_path: str, mr_iid: int) -> str:
    """
    Fetch the code diff of a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number.
    Use this to read the actual code changes for review.
    """
    return await _get_mr_diff(project_path, mr_iid)


@mcp.tool()
async def get_mr_comments(project_path: str, mr_iid: int) -> str:
    """
    Fetch existing review comments on a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number.
    Use this to avoid repeating feedback that's already been given.
    """
    return await _get_mr_comments(project_path, mr_iid)


@mcp.tool()
async def post_mr_review(project_path: str, mr_iid: int, body: str) -> str:
    """
    Post a code review comment on a GitLab merge request.

    project_path: 'namespace/repo', mr_iid: the MR number, body: the review text.
    Use this after reading the diff and existing comments to post your review.
    """
    return await _post_mr_review(project_path, mr_iid, body)


if __name__ == "__main__":
    mcp.run()
