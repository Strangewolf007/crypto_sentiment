"""
Configuration loader and utility functions.
"""

import os
import yaml
import logging
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any

# Load environment variables
load_dotenv()

# Project root directory
# __file__ is in src/utils/config.py, so we need to go up 3 levels to reach project root
PROJECT_ROOT = Path(__file__).parent.parent.parent.absolute()


def load_config(config_path: str = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to config file. If None, uses default config.yaml
        
    Returns:
        Dictionary containing configuration
    """
    if config_path is None:
        config_path = PROJECT_ROOT / "config.yaml"
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    return config


def get_api_key(key_name: str) -> str:
    """
    Get API key from environment variables.
    
    Args:
        key_name: Name of the environment variable
        
    Returns:
        API key value
        
    Raises:
        ValueError: If API key is not found
    """
    api_key = os.getenv(key_name)
    if not api_key or api_key.startswith('your_'):
        raise ValueError(
            f"API key '{key_name}' not found or not set. "
            f"Please copy .env.example to .env and add your API keys."
        )
    return api_key


def setup_logging(log_level: str = "INFO", log_file: str = None) -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file. If None, logs to console only
        
    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger('crypto_sentiment_tracker')
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        log_path = PROJECT_ROOT / log_file
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def ensure_directories():
    """Create necessary directories if they don't exist."""
    directories = [
        PROJECT_ROOT / "data",
        PROJECT_ROOT / "models",
        PROJECT_ROOT / "logs",
        PROJECT_ROOT / "notebooks"
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


# Initialize on import
ensure_directories()
config = load_config()
logger = setup_logging(
    log_level=config.get('logging', {}).get('level', 'INFO'),
    log_file=config.get('logging', {}).get('file')
)
