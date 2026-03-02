"""PR Manager for AutoDev."""
import logging

logger = logging.getLogger(__name__)


class PRManager:
    """Manage pull request creation."""
    
    def __init__(self, github_client, repo: str):
        self.github = github_client
        self.repo = repo
    
    def create_pr(self, branch: str, title: str, body: str, base: str = 'main') -> dict:
        """Create a pull request.
        
        Args:
            branch: Source branch
            title: PR title
            body: PR body
            base: Target branch
            
        Returns:
            PR dict from GitHub API
        """
        logger.info(f"Creating PR: {branch} -> {base}")
        
        pr = self.github.create_pull_request(
            repo=self.repo,
            title=title,
            body=body,
            head=branch,
            base=base
        )
        
        logger.info(f"PR created: {pr.get('html_url', '')}")
        return pr
    
    def push_branch(self, branch: str, local_repo: str):
        """Push branch to remote."""
        import subprocess
        
        cmd = ['git', 'push', 'origin', branch]
        result = subprocess.run(
            cmd,
            cwd=local_repo,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise Exception(f"Failed to push branch: {result.stderr}")
        
        logger.info(f"Pushed branch: {branch}")
