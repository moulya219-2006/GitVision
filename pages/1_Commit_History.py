import pandas as pd
import streamlit as st
from utils.repository import get_repository, get_commits, get_commit_details

st.set_page_config(page_title="Commit History | GitVision", page_icon="🕘", layout="wide")
st.title("🕘 Commit History")
st.caption("Search, filter and inspect the changes recorded in your Git repository.")
path = st.session_state.get("repo_path")
if not path:
    st.warning("Load a repository from the Dashboard page sidebar first.")
    st.stop()
try:
    repo = get_repository(path)
    commits = get_commits(repo)
except Exception as exc:
    st.error(str(exc)); st.stop()
if not commits:
    st.info("No commits found."); st.stop()

df = pd.DataFrame(commits)
df["date"] = pd.to_datetime(df["date"], utc=True)
search = st.text_input("Search commit message, author, or hash", placeholder="e.g. bug fix, developer name, or commit hash")
if search:
    mask = (df["message"].str.contains(search, case=False, na=False) | df["author"].str.contains(search, case=False, na=False) | df["hash"].str.contains(search, case=False, na=False))
    df = df[mask]
st.caption(f"Showing {len(df)} matching commit(s), from the latest 500 loaded commits.")
display = df.copy()
display["date"] = display["date"].dt.strftime("%Y-%m-%d %H:%M UTC")
st.dataframe(display[["short_hash", "date", "author", "message", "files_changed", "insertions", "deletions"]], use_container_width=True, hide_index=True)

available = {f"{c['short_hash']} — {c['message'][:65]}": c["hash"] for c in commits}
selection = st.selectbox("Inspect a commit", list(available.keys()))
if selection:
    details = get_commit_details(repo, available[selection])
    st.markdown("### Commit details")
    st.write(details["message"])
    st.caption(f"{details['hash']} · {details['author']} <{details['email']}> · {pd.to_datetime(details['date'], utc=True).strftime('%Y-%m-%d %H:%M UTC')}")
    st.write(f"Parent: `{details['parent']}`")
    st.dataframe(pd.DataFrame(details["files"]), use_container_width=True, hide_index=True)
