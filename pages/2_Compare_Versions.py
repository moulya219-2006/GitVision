import streamlit as st
from utils.repository import get_repository, get_commits, compare_commits

st.set_page_config(page_title="Compare Versions | GitVision", page_icon="🔀", layout="wide")
st.title("🔀 Compare Versions")
st.caption("Select two commits to inspect the source-code differences between them.")
path = st.session_state.get("repo_path")
if not path:
    st.warning("Load a repository from the Dashboard page sidebar first."); st.stop()
try:
    repo = get_repository(path); commits = get_commits(repo)
except Exception as exc:
    st.error(str(exc)); st.stop()
if len(commits) < 2:
    st.info("At least two commits are required for comparison."); st.stop()
options = {f"{c['short_hash']} — {c['message'][:70]}": c["hash"] for c in commits}
labels = list(options)
older_label = st.selectbox("Older version (base)", labels, index=min(1, len(labels)-1))
newer_label = st.selectbox("Newer version (compare against)", labels, index=0)
if options[older_label] == options[newer_label]:
    st.warning("Choose two different commits.")
elif st.button("Compare commits", type="primary"):
    try:
        diff = compare_commits(repo, options[older_label], options[newer_label])
        if diff: st.code(diff, language="diff", line_numbers=True)
        else: st.info("No differences found between these commits.")
    except Exception as exc:
        st.error(f"Comparison failed: {exc}")
