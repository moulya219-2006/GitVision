import pandas as pd
import streamlit as st
from utils.repository import get_repository

st.set_page_config(page_title="Branches | GitVision", page_icon="🌿", layout="wide")
st.title("🌿 Branch Viewer")
st.caption("Inspect local branches and the latest commit on each branch.")
path = st.session_state.get("repo_path")
if not path:
    st.warning("Load a repository from the Dashboard page sidebar first."); st.stop()
try:
    repo = get_repository(path); rows = []
    try: active = repo.active_branch.name
    except Exception: active = ""
    for branch in repo.branches:
        commit = branch.commit
        rows.append({"Branch": branch.name, "Current": "Yes" if branch.name == active else "", "Latest commit": commit.hexsha[:8], "Commit message": commit.message.strip().splitlines()[0], "Author": commit.author.name, "Last updated (UTC)": pd.to_datetime(commit.committed_datetime, utc=True)})
    if rows:
        frame = pd.DataFrame(rows)
        frame["Last updated (UTC)"] = pd.to_datetime(frame["Last updated (UTC)"], utc=True).dt.strftime("%Y-%m-%d %H:%M")
        st.dataframe(frame, use_container_width=True, hide_index=True)
        st.metric("Local branches", len(rows))
    else: st.info("No local branches found.")
    st.caption("This view lists local branches available in the selected clone. Remote branches are not included yet.")
except Exception as exc:
    st.error(str(exc))
