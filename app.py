import pandas as pd
import plotly.express as px
import streamlit as st

from utils.repository import get_repository, get_commits, get_repo_summary

st.set_page_config(page_title="GitVision | Repository Intelligence", page_icon="🔎", layout="wide")

st.markdown("""
<style>
    .stApp { background: #101216; }
    [data-testid="stSidebar"] { background: #171a20; border-right: 1px solid #292e38; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }
    .hero { padding: 1.5rem 1.7rem; border: 1px solid #303846; border-radius: 18px;
            background: linear-gradient(120deg, #1c2533 0%, #171b25 60%, #20202b 100%); margin-bottom: 1.2rem; }
    .hero-kicker { color: #8ebcff; font-size: .82rem; letter-spacing: .13em; text-transform: uppercase; font-weight: 700; }
    .hero h1 { margin: .35rem 0 .3rem 0; font-size: 2.45rem; }
    .hero p { color: #c1c9d6; margin: 0; font-size: 1.02rem; }
    .metric-card { background: #191e27; border: 1px solid #303846; border-radius: 15px; padding: 1rem 1.1rem; min-height: 112px; }
    .metric-label { color: #aab5c5; font-size: .86rem; margin-bottom: .45rem; }
    .metric-value { color: #f3f6fb; font-size: 1.75rem; font-weight: 750; line-height: 1.2; }
    .metric-note { color: #7f91a8; font-size: .76rem; margin-top: .35rem; }
    .section-title { font-size: 1.25rem; font-weight: 700; margin: 1.4rem 0 .7rem 0; }
    .commit-card { border: 1px solid #303846; background: #191e27; border-radius: 12px; padding: .85rem 1rem; margin-bottom: .55rem; }
    .commit-message { color: #edf2fa; font-weight: 650; }
    .commit-meta { color: #98a6b8; font-size: .82rem; margin-top: .25rem; }
    div[data-testid="stAlert"] { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("# 🔎 GitVision")
    st.caption("GIT REPOSITORY INTELLIGENCE")
    st.divider()
    st.markdown("### Repository connection")
    source = st.radio("Repository source", ["Local repository", "Public GitHub repository"], key="repo_source")
    if source == "Local repository":
        repo_input = st.text_input("Repository folder", value=st.session_state.get("last_local_path", "."), placeholder=r"C:\Users\You\Documents\Project")
        if st.button("Connect repository", type="primary", use_container_width=True):
            try:
                opened = get_repository(repo_input)
                st.session_state["repo_path"] = str(opened.working_tree_dir or opened.git_dir)
                st.session_state["last_local_path"] = repo_input
                st.session_state.pop("repo_error", None)
                st.success("Repository connected.")
            except Exception as exc:
                st.session_state["repo_error"] = str(exc)
    else:
        github_url = st.text_input("Public GitHub URL", value=st.session_state.get("last_github_url", ""), placeholder="https://github.com/owner/repository")
        if st.button("Clone and connect", type="primary", use_container_width=True):
            try:
                from utils.repository import clone_public_repository
                with st.spinner("Cloning repository and preparing history..."):
                    cloned = clone_public_repository(github_url)
                st.session_state["repo_path"] = str(cloned)
                st.session_state["last_github_url"] = github_url
                st.session_state.pop("repo_error", None)
                st.success("Repository connected.")
            except Exception as exc:
                st.session_state["repo_error"] = str(exc)
    if st.session_state.get("repo_error"):
        st.error(st.session_state["repo_error"])
    if st.session_state.get("repo_path"):
        st.divider()
        st.caption("ACTIVE REPOSITORY")
        st.code(st.session_state["repo_path"], language=None)
        if st.button("Disconnect repository", use_container_width=True):
            st.session_state.pop("repo_path", None)
            st.rerun()
    st.divider()
    st.caption("Git • Analytics • CI/CD • Docker")

st.markdown("""
<div class="hero">
  <div class="hero-kicker">Repository intelligence workspace</div>
  <h1>🔎 GitVision</h1>
  <p>Understand your codebase history, compare releases, inspect branches and measure team activity.</p>
</div>
""", unsafe_allow_html=True)

repo_path = st.session_state.get("repo_path")
if not repo_path:
    left, right = st.columns([1.25, 1])
    with left:
        st.subheader("Get started")
        st.write("Connect a local Git folder or clone a public GitHub repository from the sidebar. GitVision reads repository history; it does not change your commits or source files.")
        st.info("Tip: for a local project, select the folder that contains the hidden `.git` directory.")
    with right:
        st.subheader("Workspace modules")
        st.markdown("- **Commit History** — search commits and inspect changed files\n- **Compare Versions** — view code differences between commits\n- **Branch Viewer** — inspect local branches\n- **Contributor Analytics** — explore developer activity\n- **CI/CD Status** — understand the GitHub Actions pipeline\n- **Docker** — build and run the container")
    st.stop()

try:
    repo = get_repository(repo_path)
    with st.spinner("Analyzing repository history..."):
        commits = get_commits(repo, limit=500)
        summary = get_repo_summary(repo, commits=commits)
except Exception as exc:
    st.error(f"Could not analyze repository: {exc}")
    st.stop()

st.success(f"Connected to **{summary['name']}**")
st.caption("Repository metrics are based on the latest 500 commits loaded by GitVision. Branch count includes local branches.")

insertions = sum(c["insertions"] for c in commits)
deletions = sum(c["deletions"] for c in commits)
files_changed = sum(c["files_changed"] for c in commits)
metrics = [
    ("🧾", "Commits analyzed", f"{summary['commit_count']:,}", "Latest 500 commits maximum"),
    ("🌿", "Local branches", f"{summary['branch_count']:,}", "Branches available in this clone"),
    ("👥", "Contributors", f"{summary['contributor_count']:,}", "Based on author email/name"),
    ("📍", "Current branch", summary["current_branch"], "Checked-out branch"),
    ("➕", "Lines added", f"{insertions:,}", "Across commits analyzed"),
    ("➖", "Lines deleted", f"{deletions:,}", "Across commits analyzed"),
]
for row in range(0, len(metrics), 3):
    cols = st.columns(3)
    for col, item in zip(cols, metrics[row:row+3]):
        icon, label, value, note = item
        col.markdown(f'<div class="metric-card"><div class="metric-label">{icon} {label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>', unsafe_allow_html=True)

if commits:
    st.markdown('<div class="section-title">Repository activity</div>', unsafe_allow_html=True)
    df = pd.DataFrame(commits)
    df["date"] = pd.to_datetime(df["date"], utc=True)
    chart_left, chart_right = st.columns([1.4, 1])
    with chart_left:
        daily = df.set_index("date").resample("W").size().reset_index(name="commits")
        fig = px.area(daily, x="date", y="commits", title="Weekly commit activity", template="plotly_dark")
        fig.update_traces(line=dict(color="#69aefc", width=2), fillcolor="rgba(105,174,252,0.18)")
        fig.update_layout(height=330, margin=dict(l=15,r=15,t=55,b=15), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
    with chart_right:
        contributors = df.groupby("author", as_index=False).size().sort_values("size", ascending=False).head(8)
        fig2 = px.bar(contributors.sort_values("size"), x="size", y="author", orientation="h", title="Top contributors", template="plotly_dark", labels={"size":"Commits", "author":"Contributor"})
        fig2.update_traces(marker_color="#65c6a5")
        fig2.update_layout(height=330, margin=dict(l=15,r=15,t=55,b=15), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-title">Recent commit activity</div>', unsafe_allow_html=True)
    for commit in commits[:5]:
        date_text = pd.to_datetime(commit["date"], utc=True).strftime("%d %b %Y · %H:%M UTC")
        st.markdown(f"""<div class=\"commit-card\"><div class=\"commit-message\">{commit['message']}</div><div class=\"commit-meta\">{commit['short_hash']} &nbsp;·&nbsp; {commit['author']} &nbsp;·&nbsp; {date_text} &nbsp;·&nbsp; {commit['files_changed']} files changed</div></div>""", unsafe_allow_html=True)

st.caption(f"GitVision analyzed {len(commits)} commits and {files_changed:,} file-change records for this dashboard view.")
