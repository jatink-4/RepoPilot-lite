"""
Handles cloning GitHub repositories and reading their relevant files
into memory so they can be indexed by LlamaIndex.
"""

import os
import shutil
import stat
from pathlib import Path
from git import Repo

REPOS_DIR = Path(__file__).parent / "repos"
REPOS_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".jsx", ".md", ".json"}
IGNORED_DIRS = {"node_modules", ".git", "venv", ".venv", "build", "dist", "__pycache__", ".next"}
MAX_FILE_SIZE_BYTES = 300_000  # skip huge generated/minified files


def _repo_name_from_url(url: str) -> str:
    name = url.rstrip("/").split("/")[-1]
    return name.replace(".git", "")


def _on_rm_error(func, path, exc_info):
    # Handles read-only files (common in .git internals) during cleanup
    os.chmod(path, stat.S_IWRITE)
    func(path)


def clone_repository(url: str) -> str:
    """
    Clones the given GitHub URL into repos/<repo_name>.
    Re-clones fresh if it already exists locally.
    Returns the local path to the cloned repo.
    """
    repo_name = _repo_name_from_url(url)
    local_path = REPOS_DIR / repo_name

    if local_path.exists():
        shutil.rmtree(local_path, onerror=_on_rm_error)

    Repo.clone_from(url, local_path, depth=1)  # shallow clone = faster
    return str(local_path)


def read_repository_files(local_path: str) -> list[dict]:
    """
    Walks the cloned repo and returns a list of {"path": ..., "content": ...}
    for every file worth indexing.
    """
    documents = []
    base = Path(local_path)

    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        for filename in files:
            file_path = Path(root) / filename

            if file_path.suffix not in ALLOWED_EXTENSIONS:
                continue
            try:
                if file_path.stat().st_size > MAX_FILE_SIZE_BYTES:
                    continue
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except (OSError, UnicodeDecodeError):
                continue

            relative_path = str(file_path.relative_to(base))
            documents.append({"path": relative_path, "content": content})

    return documents