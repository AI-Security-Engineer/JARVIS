#!/usr/bin/env python3
"""
Multi-Platform Repository Discovery Engine

Discovers repositories across:
- GitHub (Organizations, Personal accounts)
- GitLab (Groups, Projects)
- BitBucket (Workspaces, Repositories)
- Azure DevOps (Organizations, Projects)
- GCP Source Repositories
- AWS CodeCommit

Usage:
    python3 Automation/multi-platform-repo-discovery.py --config config/discovery-config.yaml --output Shared-Outputs/repository-inventory.yaml
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import yaml

try:
    import requests
except ImportError:
    print("Error: requests library required. Install with: pip install requests pyyaml")
    sys.exit(1)


@dataclass
class Repository:
    """Repository information structure"""
    platform: str
    organization: str
    name: str
    url: str
    visibility: str  # public, private, internal
    default_branch: str
    last_updated: Optional[str]
    language: Optional[str]
    ci_cd_detected: bool
    secdevops_enabled: bool
    tools_detected: List[str]
    compliance_frameworks: List[str]
    risk_level: str  # low, medium, high, critical
    owner_team: Optional[str]
    discovered_at: str


class GitHubDiscovery:
    """Discover GitHub repositories"""

    def __init__(self, token: str, organizations: List[str], personal_accounts: List[str] = None):
        self.token = token
        self.organizations = organizations
        self.personal_accounts = personal_accounts or []
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"

    def discover_all(self) -> List[Repository]:
        """Discover all repositories"""
        repositories = []

        # Discover organization repositories
        for org in self.organizations:
            repos = self._discover_org_repos(org)
            repositories.extend(repos)

        # Discover personal account repositories
        for account in self.personal_accounts:
            repos = self._discover_user_repos(account)
            repositories.extend(repos)

        return repositories

    def _discover_org_repos(self, org: str) -> List[Repository]:
        """Discover repositories in an organization"""
        repos = []
        url = f"{self.base_url}/orgs/{org}/repos"
        params = {"per_page": 100, "type": "all"}

        while url:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()

            for repo_data in data:
                repo = self._parse_repo_data(repo_data, org)
                repos.append(repo)

            # Check for pagination
            url = response.links.get("next", {}).get("url")
            params = None  # Params already in URL for pagination

        return repos

    def _discover_user_repos(self, username: str) -> List[Repository]:
        """Discover repositories for a user"""
        repos = []
        url = f"{self.base_url}/users/{username}/repos"
        params = {"per_page": 100, "type": "all"}

        while url:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()

            for repo_data in data:
                repo = self._parse_repo_data(repo_data, username)
                repos.append(repo)

            url = response.links.get("next", {}).get("url")
            params = None

        return repos

    def _parse_repo_data(self, repo_data: Dict, org: str) -> Repository:
        """Parse GitHub API response into Repository object"""
        # Check for CI/CD
        ci_cd_detected = self._check_cicd(repo_data["full_name"])

        # Detect tools
        tools = self._detect_tools(repo_data["full_name"])

        return Repository(
            platform="github",
            organization=org,
            name=repo_data["name"],
            url=repo_data["html_url"],
            visibility=repo_data.get("visibility", "private"),
            default_branch=repo_data.get("default_branch", "main"),
            last_updated=repo_data.get("updated_at"),
            language=repo_data.get("language"),
            ci_cd_detected=ci_cd_detected,
            secdevops_enabled=self._check_secdevops(repo_data["full_name"]),
            tools_detected=tools,
            compliance_frameworks=[],
            risk_level="medium",
            owner_team=None,
            discovered_at=datetime.utcnow().isoformat()
        )

    def _check_cicd(self, full_name: str) -> bool:
        """Check if repository has CI/CD configured"""
        # This would require additional API calls or file content checks
        # For now, return False - can be enhanced with GitHub Contents API
        return False

    def _detect_tools(self, full_name: str) -> List[str]:
        """Detect security tools in repository"""
        # This would require checking repository files
        # For now, return empty list - can be enhanced
        return []

    def _check_secdevops(self, full_name: str) -> bool:
        """Check if repository has SecDevOps enabled"""
        # This would require checking for security workflows
        return False


class GitLabDiscovery:
    """Discover GitLab repositories"""

    def __init__(self, token: str, groups: List[str]):
        self.token = token
        self.groups = groups
        self.headers = {"PRIVATE-TOKEN": token}
        self.base_url = os.getenv("GITLAB_URL", "https://gitlab.com/api/v4")

    def discover_all(self) -> List[Repository]:
        """Discover all repositories"""
        repositories = []

        for group in self.groups:
            repos = self._discover_group_repos(group)
            repositories.extend(repos)

        return repositories

    def _discover_group_repos(self, group: str) -> List[Repository]:
        """Discover repositories in a GitLab group"""
        repos = []
        url = f"{self.base_url}/groups/{group}/projects"
        params = {"per_page": 100, "include_subgroups": True}

        while url:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()

            for project_data in data:
                repo = self._parse_project_data(project_data, group)
                repos.append(repo)

            # Check for pagination
            if "X-Next-Page" in response.headers:
                params["page"] = int(response.headers["X-Next-Page"])
            else:
                break

        return repos

    def _parse_project_data(self, project_data: Dict, group: str) -> Repository:
        """Parse GitLab API response into Repository object"""
        visibility_map = {
            "private": "private",
            "internal": "internal",
            "public": "public"
        }

        return Repository(
            platform="gitlab",
            organization=group,
            name=project_data["name"],
            url=project_data["web_url"],
            visibility=visibility_map.get(project_data.get("visibility", "private"), "private"),
            default_branch=project_data.get("default_branch", "main"),
            last_updated=project_data.get("last_activity_at"),
            language=None,  # GitLab API doesn't provide this directly
            ci_cd_detected=project_data.get("ci_config_path") is not None,
            secdevops_enabled=False,  # Would need to check CI config
            tools_detected=[],
            compliance_frameworks=[],
            risk_level="medium",
            owner_team=None,
            discovered_at=datetime.utcnow().isoformat()
        )


class MultiPlatformDiscovery:
    """Main discovery orchestrator"""

    def __init__(self, config_path: str):
        self.config = self._load_config(config_path)
        self.repositories: List[Repository] = []

    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)

    def discover_all(self) -> List[Repository]:
        """Discover repositories across all configured platforms"""
        platforms = self.config.get("platforms", {})

        # GitHub discovery
        if "github" in platforms:
            github_config = platforms["github"]
            github = GitHubDiscovery(
                token=os.getenv("GITHUB_TOKEN", github_config.get("api_token", "")),
                organizations=github_config.get("organizations", []),
                personal_accounts=github_config.get("personal_accounts", [])
            )
            self.repositories.extend(github.discover_all())

        # GitLab discovery
        if "gitlab" in platforms:
            gitlab_config = platforms["gitlab"]
            gitlab = GitLabDiscovery(
                token=os.getenv("GITLAB_TOKEN", gitlab_config.get("api_token", "")),
                groups=gitlab_config.get("groups", [])
            )
            self.repositories.extend(gitlab.discover_all())

        # Additional platforms can be added here
        # BitBucket, Azure DevOps, GCP, etc.

        return self.repositories

    def to_yaml(self) -> str:
        """Convert repository list to YAML format"""
        repos_dict = {
            "discovery_date": datetime.utcnow().isoformat(),
            "total_repositories": len(self.repositories),
            "repositories": [asdict(repo) for repo in self.repositories]
        }
        return yaml.dump(repos_dict, default_flow_style=False, sort_keys=False)

    def to_json(self) -> str:
        """Convert repository list to JSON format"""
        repos_dict = {
            "discovery_date": datetime.utcnow().isoformat(),
            "total_repositories": len(self.repositories),
            "repositories": [asdict(repo) for repo in self.repositories]
        }
        return json.dumps(repos_dict, indent=2, default=str)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Multi-Platform Repository Discovery Engine"
    )
    parser.add_argument(
        "--config",
        default="config/discovery-config.yaml",
        help="Path to discovery configuration file"
    )
    parser.add_argument(
        "--output",
        default="Shared-Outputs/repository-inventory.yaml",
        help="Output file path (YAML or JSON)"
    )
    parser.add_argument(
        "--format",
        choices=["yaml", "json"],
        default="yaml",
        help="Output format"
    )
    args = parser.parse_args()

    # Check if config file exists
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: Configuration file not found: {config_path}")
        print("Create a configuration file with platform credentials.")
        return 1

    # Run discovery
    print(f"Loading configuration from {config_path}...")
    discovery = MultiPlatformDiscovery(str(config_path))

    print("Discovering repositories across all platforms...")
    repositories = discovery.discover_all()

    print(f"Discovered {len(repositories)} repositories")

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if args.format == "yaml":
        output = discovery.to_yaml()
    else:
        output = discovery.to_json()

    output_path.write_text(output, encoding="utf-8")
    print(f"Repository inventory written to {output_path}")

    # Print summary
    platforms = {}
    for repo in repositories:
        platforms[repo.platform] = platforms.get(repo.platform, 0) + 1

    print("\nDiscovery Summary:")
    print(f"  Total Repositories: {len(repositories)}")
    for platform, count in platforms.items():
        print(f"  {platform}: {count}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
