'''Configuration loader for the rice data pipeline.

This module centralizes configuration management, loading settings
from config.yaml and providing them as a typed dictionary.
'''
# PERSONAL COMMENT: Centralize setting variables in a separate yaml and a "loading" file for better setting management

from pathlib import Path # Handles path better
from typing import Any, Dict, Optional
import yaml


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    '''Load configuration from YAML file.
    
    Args:
        config_path: Path to the configuration file.
        
    Returns:
        Dictionary containing all configuration settings.
        
    Raises:
        FileNotFoundError: If config file does not exist.
        yaml.YAMLError: If config file is malformed.
    '''
    if config_path is None:
        path = get_project_root() / 'config' / 'config.yaml'
    else:
        path = Path(config_path)
    
    if not path.exists():
        raise FileNotFoundError(f'Config file not found: {path}')
    
    with open(path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    return config


def get_project_root() -> Path:
    '''Get the project root directory.
    
    Returns:
        Path to the project root (parent of src/).
    '''
    return Path(__file__).parent.parent
