"""Parallel executor for running multiple agents."""
import subprocess
import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TaskResult:
    """Result of a task execution."""
    task_id: str
    status: str
    output: str
    error: str
    agent_id: str


class ParallelExecutor:
    """Execute tasks in parallel with git worktree isolation."""
    
    def __init__(self, executor, config: dict, github_client, local_repo: str):
        self.executor = executor
        self.config = config
        self.github = github_client
        self.local_repo = local_repo
        self.max_agents = config.get('max_agents', 4)
        self.worktrees = []
    
    def run_parallel(self, tasks: list, wait: bool = True, check_interval: int = 15) -> list:
        """Run tasks in parallel using git worktrees.
        
        Args:
            tasks: List of dicts with 'task_id', 'branch', 'prompt'
            wait: Wait for completion
            check_interval: Status check interval
            
        Returns:
            List of TaskResult
        """
        results = []
        
        # Create worktrees and spawn agents
        for task in tasks:
            try:
                worktree = self.create_worktree(task['branch'])
                task['workdir'] = worktree
            except Exception as e:
                logger.error(f"Failed to create worktree for {task['task_id']}: {e}")
                results.append(TaskResult(
                    task_id=task['task_id'],
                    status='error',
                    output='',
                    error=str(e),
                    agent_id=task.get('branch', 'unknown')
                ))
        
        # Run agents in parallel
        with ThreadPoolExecutor(max_workers=self.max_agents) as pool:
            futures = {}
            
            for task in tasks:
                if 'workdir' not in task:
                    continue
                    
                future = pool.submit(
                    self.executor.run_with_fallback,
                    task['prompt'],
                    task['workdir']
                )
                futures[future] = task
            
            # Collect results
            for future in as_completed(futures):
                task = futures[future]
                try:
                    result = future.result()
                    results.append(TaskResult(
                        task_id=task['task_id'],
                        status=result['status'],
                        output=result.get('output', ''),
                        error=result.get('error', ''),
                        agent_id=task.get('branch', 'unknown')
                    ))
                except Exception as e:
                    results.append(TaskResult(
                        task_id=task['task_id'],
                        status='error',
                        output='',
                        error=str(e),
                        agent_id=task.get('branch', 'unknown')
                    ))
        
        return results
    
    def create_worktree(self, branch: str) -> str:
        """Create git worktree for branch."""
        worktree_path = f"{self.local_repo}-{branch}"
        
        # Get main branch SHA
        main_sha = self.github.get_branch_sha(self.local_repo, 'main')
        
        # Create worktree
        cmd = ['git', 'worktree', 'add', '-b', branch, worktree_path, 'main']
        subprocess.run(cmd, check=True, capture_output=True)
        
        self.worktrees.append(worktree_path)
        return worktree_path
    
    def cleanup_worktrees(self):
        """Remove all worktrees."""
        for path in self.worktrees:
            try:
                subprocess.run(['git', 'worktree', 'remove', '--force', path], 
                             check=True, capture_output=True)
                logger.info(f"Removed worktree: {path}")
            except Exception as e:
                logger.error(f"Failed to remove worktree {path}: {e}")
