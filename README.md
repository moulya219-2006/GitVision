# GitVision — Git Version History & Repository Analytics Viewer

GitVision is a Streamlit application for exploring Git repositories through a graphical interface. It provides repository statistics, commit history, commit comparison, branch information, contributor analytics, CI/CD guidance, and Docker instructions.

## Features

- Connect to a local Git repository or clone a public GitHub repository.
- Dashboard cards for commits, local branches, contributors, current branch, insertions, and deletions.
- Weekly commit activity chart, top-contributor chart, and recent commit feed.
- Search and inspect up to 500 recent commits.
- Compare two commits with a unified Git diff.
- Inspect local branches.
- Contributor activity and code-change analytics.
- GitHub Actions CI workflow: install, pytest, syntax validation, and Docker image build.
- Dockerfile for containerized execution.

## Requirements

- Python 3.10 or newer (CI and Docker use Python 3.12).
- Git installed and available on PATH.
- Internet access to clone public GitHub repositories.
- Docker Desktop only if you want to run the container.

## Run on Windows PowerShell

From the extracted `GitVision` folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, run this for the current terminal session, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

If the virtual environment is in the parent folder instead, activate it with `..\.venv\Scripts\Activate.ps1` while your terminal is in the `GitVision` folder.

Open `http://localhost:8501`.

## Run on macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

## Connect a repository

In the Dashboard sidebar:

- **Local repository:** enter the folder containing the `.git` directory.
- **Public GitHub repository:** enter a public GitHub URL such as `https://github.com/pallets/flask` and choose Clone and connect.

GitVision reads repository history. It does not modify tracked source files, commits, or branches. Public GitHub clone caching is stored under the user's home directory in `.gitvision/repositories`.

## Tests

```powershell
python -m pytest -q
```

## GitHub Actions CI

The workflow is stored at `.github/workflows/ci.yml`. It runs on pushes and pull requests targeting `main` or `master`, and can also be started manually. It installs dependencies, runs pytest, validates Python syntax, and builds the Docker image.

To publish this project to GitHub:

```bash
git init
git add .
git commit -m "Add GitVision repository analytics application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/GitVision.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username. Then open the repository's **Actions** tab and inspect the **GitVision CI** workflow. CI is not the same as deployment; a separate hosting target and deployment workflow are required for continuous deployment.

## Docker

Build:

```bash
docker build -t gitvision .
```

Run:

```bash
docker run --rm -p 8501:8501 gitvision
```

Open `http://localhost:8501`.

To analyze a local repository inside Docker, mount it as a read-only volume. PowerShell example:

```powershell
docker run --rm -p 8501:8501 -v "C:\path\to\your\repo:/repos/sample:ro" gitvision
```

Then enter `/repos/sample` as the local repository path in GitVision.

## Project structure

```text
GitVision/
├── app.py
├── config.py
├── git_operations.py
├── requirements.txt
├── Dockerfile
├── pages/
│   ├── 1_Commit_History.py
│   ├── 2_Compare_Versions.py
│   ├── 3_Branch_Viewer.py
│   ├── 4_Contributor_Analytics.py
│   ├── 5_CICD_Status.py
│   └── 6_Docker_Guide.py
├── utils/repository.py
├── tests/test_repository.py
└── .github/workflows/ci.yml
```

## Notes and limitations

- Dashboard metrics and analytics use up to the latest 500 commits.
- Branch Viewer currently lists local branches in the clone, not all remote branches.
- Public GitHub URL cloning is supported; private repository authentication is not included.
- Contributor identity is inferred from Git author name/email; one person may appear under multiple identities.
- CI runs automatically only after the project is pushed to GitHub and the workflow file is present in the repository.
- The CI/CD page explains the configured workflow; it does not claim to show live GitHub run status.
- The Docker page provides commands; it does not detect or control the local Docker daemon.

## Learning outcomes

Git version control, repository analysis, Python application development, automated testing, Continuous Integration with GitHub Actions, and containerization with Docker.
