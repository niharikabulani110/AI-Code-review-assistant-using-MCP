import os
from urllib.parse import quote


def headers() -> dict:
    return {"Private-Token": os.getenv("GITLAB_TOKEN", "")}


def url(path: str) -> str:
    base = os.getenv("GITLAB_URL", "https://gitlab.com").rstrip("/")
    return f"{base}/api/v4{path}"


def encode(project_path: str) -> str:
    """URL-encode a project path like 'owner/repo' → 'owner%2Frepo'."""
    return quote(project_path, safe="")
