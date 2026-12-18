import pandas as pd
import plotly.express as px
import streamlit as st
from utils.repository import get_repository, get_commits

st.set_page_config(page_title="Contributor Analytics | GitVision", page_icon="📊", layout="wide")
st.title("📊 Contributor Analytics")
st.caption("Explore who contributes to the repository and when development activity occurs.")
path = st.session_state.get("repo_path")
if not path:
    st.warning("Load a repository from the Dashboard page sidebar first."); st.stop()
try:
    repo = get_repository(path); commits = get_commits(repo)
except Exception as exc:
    st.error(str(exc)); st.stop()
if not commits:
    st.info("No commits available for analysis."); st.stop()

df = pd.DataFrame(commits)
df["date"] = pd.to_datetime(df["date"], utc=True)
counts = df.groupby("author", as_index=False).size().sort_values("size", ascending=False)
left, right = st.columns(2)
with left:
    top = counts.head(15).sort_values("size")
    fig = px.bar(top, x="size", y="author", orientation="h", title="Top 15 contributors by commits", template="plotly_dark", labels={"size":"Commits", "author":"Contributor"})
    fig.update_traces(marker_color="#70b7ff")
    fig.update_layout(height=470, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    weekly = df.set_index("date").resample("W").size().reset_index(name="commits")
    fig = px.line(weekly, x="date", y="commits", title="Weekly commit activity", markers=True, template="plotly_dark", labels={"date":"Date", "commits":"Commits"})
    fig.update_traces(line_color="#65c6a5")
    fig.update_layout(height=470, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("### Contributor distribution")
share = counts.head(8).copy()
if len(counts) > 8:
    share.loc[len(share)] = ["Other contributors", int(counts.iloc[8:]["size"].sum())]
fig = px.pie(share, names="author", values="size", hole=.48, template="plotly_dark")
fig.update_layout(height=390, paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

st.markdown("### Code change summary")
summary = pd.DataFrame({"Metric": ["Insertions", "Deletions", "Files changed"], "Total": [int(df["insertions"].sum()), int(df["deletions"].sum()), int(df["files_changed"].sum())]})
st.dataframe(summary, hide_index=True, use_container_width=True)
st.caption("Analytics are based on the latest 500 commits loaded by GitVision. Contributor identity is inferred from Git author name.")
