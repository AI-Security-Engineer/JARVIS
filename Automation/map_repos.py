import tempfile
from pathlib import Path

# Load repos
repos = (Path.home() / "Cursor_Projects" / "Projects" / "GitHub-Repo-Security-Tool-Complementarity" / "repos-from-projects.txt").read_text().splitlines()
repos = [r.strip() for r in repos if r.strip() and not r.startswith("#")]

# Load projects
projects = (Path(tempfile.gettempdir()) / "projects_list.txt").read_text().splitlines()

# Map
mapping = {}
for repo in repos:
    repo_name = repo.split("/")[-1]

    # Heuristic match
    match = None
    for p in projects:
        if repo_name in p:
            match = p
            break

    # Special cases
    if not match:
        if "dbk-mm-instant-payments" in repo_name:
            match = "DFH-Instant-Payments-Security-Assessment"
        elif "dbk-mm-payment-processor" in repo_name:
            match = "DFH-Payment-Processor-Security-Assessment"
        elif "dbk-mnv-mosaic" in repo_name:
            match = "NCR-dbk-mnv-mosaic-Security-Assessment"

    if match:
        mapping[repo] = match
    else:
        print(f"Could not map {repo}")

# Print mapping
for r, p in mapping.items():
    print(f"{r}|{p}")
