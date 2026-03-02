#!/usr/bin/env python3
"""AutoDev - Autonomous Coding Agent Harness.

Usage:
    python run_autodev.py --repo owner/repo --issue 123
    python run_autodev.py --repo user/fork --issue 123 --upstream-repo owner/repo
"""
import argparse
import logging
import os
import sys
import tempfile
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

from config.loader import load_config, get_agent_config, get_github_config, get_execution_config
from core.github_client import GitHubClient
from core.task_decomposer import TaskDecomposer
from core.executor import Executor
from core.parallel_executor import ParallelExecutor
from core.pr_manager import PRManager


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s │ %(levelname)s │ %(message)s'
)
logger = logging.getLogger(__name__)


def setup_local_repo(repo: str, github: GitHubClient, upstream: str = None) -> str:
    """Clone and setup local repository."""
    # Clone the repo (or fork)
    target_repo = upstream or repo
    
    # Get temp dir
    local_repo = tempfile.mkdtemp(prefix='autodev-')
    
    # Clone
    import subprocess
    clone_url = f"https://{github.token}@github.com/{target_repo}.git"
    subprocess.run(['git', 'clone', clone_url, local_repo], check=True)
    
    # If upstream different from target, add remote
    if upstream and upstream != repo:
        upstream_url = f"https://{github.token}@github.com/{repo}.git"
        subprocess.run(['git', 'remote', 'add', 'upstream', upstream_url], 
                      cwd=local_repo, check=True)
    
    logger.info(f"Cloned repo to: {local_repo}")
    return local_repo


def run_autodev(repo: str, issue_number: int, upstream_repo: str = None, 
                config_path: str = None):
    """Run AutoDev on a GitHub issue."""
    
    # Load config
    config = load_config(config_path)
    agent_config = get_agent_config(config)
    github_config = get_github_config(config)
    exec_config = get_execution_config(config)
    
    logger.info("=" * 60)
    logger.info("AutoDev - Autonomous Coding Agent Harness")
    logger.info("=" * 60)
    
    # Step 1: Initialize GitHub client
    logger.info("📥 Step 1: Connecting to GitHub...")
    github = GitHubClient(
        token=github_config.get('token'),
        upstream_repo=upstream_repo
    )
    
    # Fork if needed (fork workflow)
    if upstream_repo and upstream_repo != repo:
        logger.info(f"   Forking {upstream_repo}...")
        fork = github.fork_repo(upstream_repo)
        logger.info(f"   Forked to: {fork.get('full_name', '')}")
    
    # Step 2: Fetch issue
    logger.info(f"📥 Step 2: Fetching issue #{issue_number} from {repo}...")
    issue = github.get_issue(repo, issue_number)
    logger.info(f"   Issue: {issue['title']}")
    
    # Step 3: Setup local repo
    logger.info("📦 Step 3: Setting up local repository...")
    local_repo = setup_local_repo(repo, github, upstream_repo)
    
    # Step 4: Decompose issue
    logger.info("📋 Step 4: Decomposing issue into tasks...")
    decomposer = TaskDecomposer()
    plan = decomposer.decompose(issue)
    logger.info(f"   Found {len(plan['features'])} features")
    
    # Step 5: Execute parallel agents
    logger.info("⚡ Step 5: Running parallel agents...")
    executor = Executor(agent_config)
    parallel = ParallelExecutor(executor, exec_config, github, local_repo)
    
    # Build tasks
    tasks = []
    for feature in plan['features']:
        branch_name = f"feature/{feature['id']}"
        prompt = f"""Implement the following feature: {feature['name']}

Requirements:
"""
        for subtask in feature.get('subtasks', []):
            prompt += f"- {subtask.get('description', '')}\n"
        
        prompt += "\nWrite comprehensive code and tests. Commit your changes."
        
        tasks.append({
            'task_id': feature['id'],
            'branch': branch_name,
            'prompt': prompt
        })
    
    # Run
    logger.info(f"   Running {len(tasks)} tasks in parallel...")
    results = parallel.run_parallel(tasks)
    
    # Check results
    for result in results:
        status = "✅" if result.status == "completed" else "❌"
        logger.info(f"   {status} {result.task_id}: {result.status}")
    
    # Step 6: Push branches
    logger.info("📤 Step 6: Pushing branches...")
    pr_manager = PRManager(github, repo)
    for task in tasks:
        try:
            pr_manager.push_branch(task['branch'], local_repo)
        except Exception as e:
            logger.warning(f"   Failed to push {task['branch']}: {e}")
    
    # Step 7: Create PR
    logger.info("📝 Step 7: Creating pull request...")
    try:
        first_branch = tasks[0]['branch']
        body = f"""## AutoDev Generated PR

**Issue:** #{issue_number}: {issue['title']}

### Features Implemented
"""
        for feature in plan['features']:
            body += f"- {feature['name']}\n"
        
        pr = pr_manager.create_pr(
            branch=first_branch,
            title=f"AutoDev: {issue['title']}",
            body=body
        )
        
        logger.info(f"✅ PR created: {pr.get('html_url', '')}")
    except Exception as e:
        logger.error(f"   Failed to create PR: {e}")
    
    # Cleanup
    parallel.cleanup_worktrees()
    
    logger.info("=" * 60)
    logger.info("AutoDev completed!")
    logger.info("=" * 60)


def main():
    parser = argparse.ArgumentParser(description='AutoDev - Autonomous Coding Agent')
    parser.add_argument('--repo', required=True, help='Repository (owner/repo)')
    parser.add_argument('--issue', type=int, required=True, help='Issue number')
    parser.add_argument('--upstream-repo', help='Upstream repo for fork workflow')
    parser.add_argument('--config', help='Config file path')
    
    args = parser.parse_args()
    
    try:
        run_autodev(
            repo=args.repo,
            issue_number=args.issue,
            upstream_repo=args.upstream_repo,
            config_path=args.config
        )
    except Exception as e:
        logger.error(f"AutoDev failed: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
