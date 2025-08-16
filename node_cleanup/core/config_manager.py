"""
Configuration Manager
Handles application settings and persistence
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List

class ConfigManager:
    def __init__(self):
        self.config_file = self._get_config_path()
        self.default_config = self._get_default_config()
        self.config = self._load_config()
    
    def _get_config_path(self) -> str:
        """Get path for configuration file"""
        # Use AppData on Windows, home directory otherwise
        if os.name == 'nt':  # Windows
            app_data = os.getenv('APPDATA', os.path.expanduser('~'))
            config_dir = os.path.join(app_data, 'NodeCleanup')
        else:
            config_dir = os.path.join(os.path.expanduser('~'), '.nodeCleanup')
        
        # Create directory if it doesn't exist
        os.makedirs(config_dir, exist_ok=True)
        
        return os.path.join(config_dir, 'config.json')
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'scan_frequency': 'daily',  # hourly, daily, weekly, monthly
            'scan_time': '02:00',       # Time for daily scans (24h format)
            'age_threshold_days': 30,   # Days to consider a project old
            'auto_cleanup': False,      # Automatically delete old node_modules
            'prompt_before_cleanup': True,  # Show confirmation dialog
            'scan_paths': [],           # Specific paths to scan (empty = scan all drives)
            'exclude_paths': [          # Paths to exclude from scanning
                'Windows',
                'Program Files',
                'Program Files (x86)',
                'System Volume Information',
                '$Recycle.Bin',
                'ProgramData',
                'node_modules'  # Skip nested node_modules
            ],
            'max_scan_depth': 10,       # Maximum directory depth to scan
            'enable_logging': True,     # Enable logging
            'log_retention_days': 30,   # Days to keep log files
            'minimize_to_tray': True,   # Minimize to system tray
            'start_minimized': False,   # Start application minimized
            'notifications_enabled': True,  # Show notifications
            'backup_before_delete': False   # Create backup before deletion
        }
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                
                # Merge with defaults to ensure all keys exist
                config = self.default_config.copy()
                config.update(loaded_config)
                return config
            else:
                # Create default config file
                self._save_config(self.default_config)
                return self.default_config.copy()
                
        except Exception as e:
            print(f"Error loading config: {e}")
            return self.default_config.copy()
    
    def _save_config(self, config: Dict[str, Any]):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration"""
        return self.config.copy()
    
    def update_config(self, updates: Dict[str, Any]):
        """Update configuration with new values"""
        self.config.update(updates)
        self._save_config(self.config)
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get specific setting value"""
        return self.config.get(key, default)
    
    def set_setting(self, key: str, value: Any):
        """Set specific setting value"""
        self.config[key] = value
        self._save_config(self.config)
    
    def reset_to_defaults(self):
        """Reset configuration to defaults"""
        self.config = self.default_config.copy()
        self._save_config(self.config)
    
    def add_scan_path(self, path: str):
        """Add path to scan paths"""
        scan_paths = self.config.get('scan_paths', [])
        if path not in scan_paths:
            scan_paths.append(path)
            self.set_setting('scan_paths', scan_paths)
    
    def remove_scan_path(self, path: str):
        """Remove path from scan paths"""
        scan_paths = self.config.get('scan_paths', [])
        if path in scan_paths:
            scan_paths.remove(path)
            self.set_setting('scan_paths', scan_paths)
    
    def add_exclude_path(self, path: str):
        """Add path to exclude paths"""
        exclude_paths = self.config.get('exclude_paths', [])
        if path not in exclude_paths:
            exclude_paths.append(path)
            self.set_setting('exclude_paths', exclude_paths)
    
    def remove_exclude_path(self, path: str):
        """Remove path from exclude paths"""
        exclude_paths = self.config.get('exclude_paths', [])
        if path in exclude_paths:
            exclude_paths.remove(path)
            self.set_setting('exclude_paths', exclude_paths)
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return list of errors"""
        errors = []
        
        # Validate scan frequency
        valid_frequencies = ['hourly', 'daily', 'weekly', 'monthly']
        if self.config.get('scan_frequency') not in valid_frequencies:
            errors.append(f"Invalid scan_frequency. Must be one of: {valid_frequencies}")
        
        # Validate age threshold
        age_threshold = self.config.get('age_threshold_days')
        if not isinstance(age_threshold, (int, float)) or age_threshold <= 0:
            errors.append("age_threshold_days must be a positive number")
        
        # Validate scan time format
        scan_time = self.config.get('scan_time', '')
        try:
            if scan_time and ':' in scan_time:
                hours, minutes = scan_time.split(':')
                hours, minutes = int(hours), int(minutes)
                if not (0 <= hours <= 23) or not (0 <= minutes <= 59):
                    errors.append("scan_time must be in HH:MM format (24-hour)")
        except:
            errors.append("scan_time must be in HH:MM format")
        
        # Validate paths exist
        for path in self.config.get('scan_paths', []):
            if not os.path.exists(path):
                errors.append(f"Scan path does not exist: {path}")
        
        return errors
