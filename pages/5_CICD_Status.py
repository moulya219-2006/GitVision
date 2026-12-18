import streamlit as st

st.set_page_config(page_title="CI/CD Status | GitVision", page_icon="⚙️", layout="wide")
st.title("⚙️ CI/CD Pipeline")
st.caption("Understand how GitHub Actions validates changes to GitVision.")

st.info("The workflow is configured in `.github/workflows/ci.yml`. Its live run status appears in your GitHub repository under the Actions tab after you push this project.")

st.subheader("Pipeline stages")
st.markdown("""
| Stage | What it does | Trigger |
|---|---|---|
| Checkout | Downloads the GitVision source code onto a GitHub-hosted runner | Every workflow run |
| Python setup | Prepares Python 3.12 and pip caching | Every workflow run |
| Dependency install | Installs libraries from `requirements.txt` | Every workflow run |
| Automated tests | Runs the pytest test suite | Every workflow run |
| Syntax validation | Compiles the application and page modules | Every workflow run |
| Docker build check | Builds the Docker image to verify container configuration | Every workflow run |
""")

st.subheader("How to activate the pipeline")
st.markdown("""
1. Create a GitHub repository for GitVision.
2. Push the project files, including the `.github/workflows/ci.yml` folder.
3. Open the repository on GitHub and select **Actions**.
4. Open **GitVision CI** to view each run and its logs.
5. Push a small code change to trigger another run.
""")
st.warning("A green workflow badge or successful local test does not mean a deployment has happened. This project currently runs CI checks; continuous deployment must be configured separately after choosing a hosting target.")
