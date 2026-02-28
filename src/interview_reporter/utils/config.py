"""Configuration management for interview reporter."""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any


class Config:
    """Configuration manager for interview reporter."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration.
        
        Args:
            config_path: Path to config.yaml or config.json file
        """
        self.config_path = config_path or self._find_config()
        self.config = self._load_config()
        self._set_defaults()

    def _find_config(self) -> Optional[str]:
        """Find config file in current directory or home."""
        possible_paths = [
            "config.yaml",
            "config.json",
            os.path.expanduser("~/.interview_reporter/config.yaml"),
            os.path.expanduser("~/.interview_reporter/config.json"),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        return None

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        if not self.config_path or not os.path.exists(self.config_path):
            return {}
        
        config = {}
        if self.config_path.endswith('.json'):
            with open(self.config_path, 'r') as f:
                config = json.load(f)
        elif self.config_path.endswith(('.yaml', '.yml')):
            try:
                import yaml
                with open(self.config_path, 'r') as f:
                    config = yaml.safe_load(f) or {}
            except ImportError:
                print("Warning: PyYAML not installed. Please install it: pip install pyyaml")
        
        return config

    def _set_defaults(self):
        """Set default configuration values."""
        defaults = {
            'ollama': {
                'model': 'llama3.2',
                'host': 'http://localhost:11434',
                'timeout': 300,
            },
            'whisper': {
                'model': 'base',
                'device': 'cpu',
            },
            'reports': {
                'format': 'pdf',
                'template': 'professional',
            },
            'processing': {
                'parallel': False,
                'max_workers': 4,
            },
        }
        
        # Merge defaults with loaded config
        for key, default_value in defaults.items():
            if key not in self.config:
                self.config[key] = default_value
            elif isinstance(default_value, dict):
                for sub_key, sub_value in default_value.items():
                    if sub_key not in self.config[key]:
                        self.config[key][sub_key] = sub_value

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value if value is not None else default

    def set(self, key: str, value: Any):
        """Set configuration value using dot notation."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value

    def save(self, path: Optional[str] = None):
        """Save configuration to file."""
        path = path or self.config_path or "config.json"
        
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        if path.endswith('.json'):
            with open(path, 'w') as f:
                json.dump(self.config, f, indent=2)
        elif path.endswith(('.yaml', '.yml')):
            try:
                import yaml
                with open(path, 'w') as f:
                    yaml.dump(self.config, f, default_flow_style=False)
            except ImportError:
                print("Warning: PyYAML not installed. Saving as JSON instead.")
                with open(path.replace('.yaml', '.json'), 'w') as f:
                    json.dump(self.config, f, indent=2)

    def __repr__(self) -> str:
        return f"Config({json.dumps(self.config, indent=2)})"
