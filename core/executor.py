"""Executor for running coding agents."""
import subprocess
import logging
import os

logger = logging.getLogger(__name__)


class Executor:
    """Execute coding agents with Claude Code primary, OpenCode fallback."""
    
    def __init__(self, config: dict):
        self.config = config
        self.primary = config.get('primary', 'claude-code')
        self.fallback = config.get('fallback', 'opencode')
        self.model = config.get('model', 'MiniMax-M2.5-highspeed')
        
        # Claude Code settings
        self.claude_skip = config.get('claude_code', {}).get('skip_permissions', True)
        self.claude_mode = config.get('claude_code', {}).get('permission_mode', 'acceptEdits')
    
    def run_agent(self, task: str, workdir: str, agent_type: str = None) -> dict:
        """Run a coding agent.
        
        Args:
            task: Task description
            workdir: Working directory
            agent_type: Force specific agent (claude-code or opencode)
            
        Returns:
            dict with status, output, error
        """
        agent = agent_type or self.primary
        
        if agent == 'claude-code':
            return self._run_claude_code(task, workdir)
        elif agent == 'opencode':
            return self._run_opencode(task, workdir)
        else:
            raise ValueError(f"Unknown agent type: {agent}")
    
    def _run_claude_code(self, task: str, workdir: str) -> dict:
        """Run Claude Code agent."""
        cmd = [
            'claude',
            '--permission-mode', self.claude_mode,
            '-p', task
        ]
        
        logger.info(f"Running Claude Code in {workdir}")
        
        try:
            result = subprocess.run(
                cmd,
                cwd=workdir,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                return {'status': 'completed', 'output': result.stdout, 'error': ''}
            else:
                return {'status': 'failed', 'output': result.stdout, 'error': result.stderr}
                
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'output': '', 'error': 'Agent timed out'}
        except Exception as e:
            return {'status': 'error', 'output': '', 'error': str(e)}
    
    def _run_opencode(self, task: str, workdir: str) -> dict:
        """Run OpenCode agent as fallback."""
        cmd = f'opencode -m "{self.model}" "{task}"'
        
        logger.info(f"Running OpenCode in {workdir}")
        
        try:
            result = subprocess.run(
                cmd,
                cwd=workdir,
                capture_output=True,
                text=True,
                timeout=300,
                shell=True
            )
            
            if result.returncode == 0:
                return {'status': 'completed', 'output': result.stdout, 'error': ''}
            else:
                return {'status': 'failed', 'output': result.stdout, 'error': result.stderr}
                
        except subprocess.TimeoutExpired:
            return {'status': 'timeout', 'output': '', 'error': 'Agent timed out'}
        except Exception as e:
            return {'status': 'error', 'output': '', 'error': str(e)}
    
    def run_with_fallback(self, task: str, workdir: str) -> dict:
        """Run agent with fallback from primary to secondary."""
        # Try primary first
        result = self.run_agent(task, workdir, agent_type=self.primary)
        
        if result['status'] == 'completed':
            return result
        
        # Log failure and try fallback
        logger.warning(f"{self.primary} failed: {result.get('error', 'Unknown')}")
        logger.info(f"Trying fallback: {self.fallback}")
        
        result = self.run_agent(task, workdir, agent_type=self.fallback)
        return result
