"""GitHub API client for AutoDev."""
import os
import requests
from typing import Optional


class GitHubClient:
    """GitHub API interaction."""
    
    def __init__(self, token: str = None, upstream_repo: str = None):
        self.token = token or os.environ.get('GITHUB_TOKEN')
        self.upstream_repo = upstream_repo  # For fork workflow
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json'
        })
    
    def get_issue(self, repo: str, issue_number: int) -> dict:
        """Fetch issue from repository."""
        url = f"https://api.github.com/repos/{repo}/issues/{issue_number}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()
    
    def fork_repo(self, repo: str) -> dict:
        """Fork a repository."""
        url = f"https://api.github.com/repos/{repo}/forks"
        response = self.session.post(url)
        # If already forked, returns existing
        return response.json()
    
    def create_branch(self, repo: str, branch: str, base_sha: str) -> dict:
        """Create a new branch."""
        url = f"https://api.github.com/repos/{repo}/git/refs"
        data = {
            'ref': f'refs/heads/{branch}',
            'sha': base_sha
        }
        response = self.session.post(url, json=data)
        response.raise_for_status()
        return response.json()
    
    def get_default_branch(self, repo: str) -> str:
        """Get default branch name."""
        url = f"https://api.github.com/repos/{repo}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json().get('default_branch', 'main')
    
    def get_branch_sha(self, repo: str, branch: str) -> str:
        """Get SHA of a branch."""
        url = f"https://api.github.com/repos/{repo}/branches/{branch}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()['commit']['sha']
    
    def create_pull_request(self, repo: str, title: str, body: str, head: str, base: str = 'main') -> dict:
        """Create a pull request."""
        url = f"https://api.github.com/repos/{repo}/pulls"
        data = {
            'title': title,
            'body': body,
            'head': head,
            'base': base
        }
        response = self.session.post(url, json=data)
        response.raise_for_status()
        return response.json()
    
    def get_user(self) -> dict:
        """Get current user info."""
        url = "https://api.github.com/user"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()
