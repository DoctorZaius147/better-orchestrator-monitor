"""
Configuration Manager
Handles loading and saving configuration without hardcoding credentials
"""
import json
import os
from pathlib import Path


class ConfigManager:
    """Manages application configuration with secure credential storage"""
    
    def __init__(self, config_path=None):
        if config_path is None:
            # Default to config/config.json in project root
            self.config_path = Path(__file__).parent.parent / "config" / "config.json"
        else:
            self.config_path = Path(config_path)
        
        self.config = None
        self._load_config()
    
    def _load_config(self):
        """Load configuration from JSON file"""
        if not self.config_path.exists():
            self._create_default_config()
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to load config: {e}")
    
    def _create_default_config(self):
        """Create default config file from example"""
        example_path = self.config_path.parent / "config.example.json"
        
        if not example_path.exists():
            raise FileNotFoundError(
                f"Config file not found at {self.config_path} and "
                f"example file not found at {example_path}. "
                f"Please create config.json manually."
            )
        
        # Copy example to config.json
        with open(example_path, 'r', encoding='utf-8') as f:
            example_config = json.load(f)
        
        # Ensure config directory exists
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(example_config, f, indent=2)
        
        self.config = example_config
        print(f"Created config file at {self.config_path}")
        print("Please update it with your credentials!")
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            raise RuntimeError(f"Failed to save config: {e}")
    
    def get(self, *keys, default=None):
        """
        Get nested configuration value
        Example: config.get('orchestrator', 'url')
        """
        value = self.config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    
    def set(self, *keys, value):
        """
        Set nested configuration value
        Example: config.set('ui', 'timezone', value='UTC')
        """
        if len(keys) < 1:
            raise ValueError("At least one key is required")
        
        # Navigate to parent
        current = self.config
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Set value
        current[keys[-1]] = value
    
    # Convenience methods for common configs
    
    @property
    def orchestrator_url(self):
        return self.get('orchestrator', 'url', default='')
    
    @property
    def tenancy_name(self):
        return self.get('orchestrator', 'tenancy_name', default='')
    
    @property
    def username(self):
        return self.get('orchestrator', 'username', default='')
    
    @property
    def password(self):
        return self.get('orchestrator', 'password', default='')
    
    @property
    def default_folder_id(self):
        return self.get('ui', 'default_folder_id')
    
    @property
    def timezone(self):
        return self.get('ui', 'timezone', default='UTC')
    
    @property
    def refresh_interval(self):
        return self.get('ui', 'refresh_interval_seconds', default=30)
    
    def validate(self):
        """Validate that required configuration is present"""
        errors = []
        
        if not self.orchestrator_url:
            errors.append("Orchestrator URL is required")
        
        if not self.username:
            errors.append("Username is required")
        
        if not self.password:
            errors.append("Password is required")
        
        # Check if using default/example values
        if self.username == "your_username":
            errors.append("Please update username in config.json")
        
        if self.password == "your_password":
            errors.append("Please update password in config.json")
        
        return errors
