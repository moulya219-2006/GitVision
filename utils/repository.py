from pathlib import Path
from urllib.parse import urlparse
import re
import shutil
import uuid

from git import Repo, InvalidGitRepositoryError, NoSuchPathError

CLONE_ROOT = Path.home() / ".gitvision" / "repositories"


def get_repository(path):
    """Open a local Git repository from a working-tree or .git directory path."""
    candidate = Path(path).expanduser().resolve()
    try:
        return Repo(candidate, search_parent_directories=True)
    except (InvalidGitRepositoryError, NoSuchPathError, Exception) as exc:
        raise ValueError(
            f"'{path}' is not a readable Git repository. Select a folder containing a .git directory."
        ) from exc


def clone_public_repository(url):
    """Clone a public GitHub repository into a temporary folder, then cache it safely."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Enter a public GitHub repository URL.")
    raw_url = url.strip()
    parsed = urlparse(raw_url)
    valid_https = parsed.scheme == "https" and parsed.netloc.lower() in {"github.com", "www.github.com"}
    valid_ssh = raw_url.startswith("git@github.com:")
    if not (valid_https or valid_ssh):
        raise ValueError("Enter a public GitHub URL such as https://github.com/owner/repository.")

    cleaned = raw_url.removesuffix(".git").rstrip("/")
    match = re.search(r"github\.com[:/]([^/]+)/([^/]+)$", cleaned)
    if not match:
        raise ValueError("The GitHub URL must include an owner and repository name.")
    owner, name = match.groups()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", owner) or not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError("The repository URL contains an invalid owner or repository name.")

    CLONE_ROOT.mkdir(parents=True, exist_ok=True)
    destination = CLONE_ROOT / f"{owner}__{name}"
    if (destination / ".git").exists():
        try:
            cached = Repo(destination)
            # Verify that HEAD and its tree are readable before reusing the cache.
            cached.commit("HEAD").tree
            return destination
        except Exception:
            try:
                shutil.rmtree(destination)
            except OSError as exc:
                raise ValueError(
                    f"The cached repository is damaged but Windows cannot remove it. Stop GitVision and retry. Details: {exc}"
                ) from exc

    temporary = CLONE_ROOT / f".{owner}__{name}.{uuid.uuid4().hex}.tmp"
    try:
        Repo.clone_from(raw_url, temporary)
        verified = Repo(temporary)
        verified.commit("HEAD").tree
        if destination.exists():
            shutil.rmtree(destination)
        temporary.replace(destination)
        return destination
    except Exception as exc:
        if temporary.exists():
            try:
                shutil.rmtree(temporary)
            except OSError:
                pass
        raise ValueError(
            f"Could not clone or verify the public repository. Check the URL, network connection, and folder permissions. Details: {exc}"
        ) from exc


def get_commits(repo, limit=500):
    """Return recent commits with author, date and per-commit change statistics."""
    commits = []
    for commit in repo.iter_commits(max_count=limit):
        try:
            stats = commit.stats
            files_changed = len(stats.files)
            insertions = stats.total["insertions"]
            deletions = stats.total["deletions"]
        except Exception:
            # Keep the history usable even if an individual commit's diff is unavailable.
            files_changed, insertions, deletions = 0, 0, 0
        commits.append({
            "hash": commit.hexsha,
            "short_hash": commit.hexsha[:8],
            "author": commit.author.name or "Unknown",
            "email": commit.author.email or "",
            "message": commit.message.strip().splitlines()[0] if commit.message.strip() else "(no message)",
            "date": commit.committed_datetime,
            "files_changed": files_changed,
            "insertions": insertions,
            "deletions": deletions,
        })
    return commits


def get_repo_summary(repo, commits=None):
    """Return repository-level metrics; optionally reuse an already loaded commit list."""
    if commits is None:
        commits = []
        for commit in repo.iter_commits(max_count=500):
            commits.append({
                "hash": commit.hexsha,
                "short_hash": commit.hexsha[:8],
                "author": commit.author.name or "Unknown",
                "email": commit.author.email or "",
                "message": commit.message.strip().splitlines()[0] if commit.message.strip() else "(no message)",
                "date": commit.committed_datetime,
            })
    branches = sorted(head.name for head in repo.heads)
    contributors = {c.get("email") or c.get("author") for c in commits}
    contributors.discard(None)
    try:
        current_branch = repo.active_branch.name
    except Exception:
        current_branch = "Detached HEAD"
    return {
        "name": Path(repo.working_tree_dir or repo.git_dir).name,
        "commit_count": len(commits),
        "branch_count": len(branches),
        "contributor_count": len(contributors),
        "current_branch": current_branch,
        "latest_commit": commits[0] if commits else None,
    }


def compare_commits(repo, older_hash, newer_hash):
    older = repo.commit(older_hash)
    newer = repo.commit(newer_hash)
    return repo.git.diff(older.hexsha, newer.hexsha, "--no-ext-diff", "--unified=3")


def get_commit_details(repo, commit_hash):
    commit = repo.commit(commit_hash)
    parent = commit.parents[0].hexsha[:8] if commit.parents else "Initial commit"
    files = []
    try:
        for filename, stats in commit.stats.files.items():
            files.append({"file": filename, "insertions": stats["insertions"], "deletions": stats["deletions"]})
    except Exception:
        files = []
    return {
        "hash": commit.hexsha,
        "short_hash": commit.hexsha[:8],
        "author": commit.author.name or "Unknown",
        "email": commit.author.email or "",
        "message": commit.message.strip(),
        "date": commit.committed_datetime,
        "parent": parent,
        "files": files,
    }
