from git import Repo
from utils.repository import get_repository, get_commits, get_repo_summary, compare_commits, get_commit_details


def make_repo(tmp_path):
    repo = Repo.init(tmp_path)
    (tmp_path / "hello.txt").write_text("first version\n", encoding="utf-8")
    repo.index.add(["hello.txt"])
    first = repo.index.commit("Initial commit")
    (tmp_path / "hello.txt").write_text("second version\n", encoding="utf-8")
    repo.index.add(["hello.txt"])
    second = repo.index.commit("Update hello")
    return repo, first, second


def test_reads_commit_history(tmp_path):
    repo, first, second = make_repo(tmp_path)
    loaded = get_repository(str(tmp_path))
    commits = get_commits(loaded)
    assert len(commits) == 2
    assert commits[0]["hash"] == second.hexsha
    assert commits[1]["hash"] == first.hexsha


def test_repository_summary(tmp_path):
    repo, first, second = make_repo(tmp_path)
    commits = get_commits(repo)
    summary = get_repo_summary(repo, commits=commits)
    assert summary["commit_count"] == 2
    assert summary["branch_count"] >= 1
    assert summary["latest_commit"]["hash"] == second.hexsha


def test_commit_comparison(tmp_path):
    repo, first, second = make_repo(tmp_path)
    diff = compare_commits(repo, first.hexsha, second.hexsha)
    assert "second version" in diff
    assert "first version" in diff


def test_commit_details(tmp_path):
    repo, first, second = make_repo(tmp_path)
    details = get_commit_details(repo, second.hexsha)
    assert details["short_hash"] == second.hexsha[:8]
    assert details["parent"] == first.hexsha[:8]
    assert details["files"][0]["file"] == "hello.txt"
