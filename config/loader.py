"""Configuration loader for AutoDev."""
import os
import yaml
from pathlib import Path


def load_config(config_path: str = None) -> dict:
    """Load configuration from YAML file."""
    if config_path is None:
        config_path = Path(__file__).parent / "default.yaml"
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Expand environment variables
    config = _expand_env_vars(config)
    
    return config


def _expand_env_vars(config):
    """Recursively expand environment variables in config."""
    if isinstance(config, dict):
        return {k: _expand_env_vars(v) for k, v in config.items()}
    elif isinstance(config, list):
        return [_expand_env_vars(item) for item in config]
    elif isinstance(config, str) and config.startswith('${') and config.endswith('}'):
        env_var = config[2:-1]
        return os.environ.get(env_var, '')
    return config


def get_agent_config(config: dict = None) -> dict:
    """Get agent-specific configuration."""
    if config is None:
        config = load_config()
    return config.get('agents', {})


def get_github_config(config: dict = None) -> dict:
    """Get GitHub-specific configuration."""
    if config is None:
        config = load_config()
    return config.get('github', {})


def get_execution_config(config: dict = None) -> dict:
    """Get execution-specific configuration."""
    if config is None:
        config = load_config()
    return config.get('execution', {})
