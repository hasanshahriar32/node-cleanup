"""
Node.js Cleanup Manager
A desktop application to manage and cleanup old node_modules folders
"""

__version__ = "1.0.0"
__author__ = "Node Cleanup Team"
__description__ = "Automatically manage and clean up old node_modules folders"

from .core.config_manager import ConfigManager
from .core.scanner import NodeProjectScanner, NodeProject
from .core.scheduler import CleanupScheduler
from .core.logger import Logger

__all__ = [
    'ConfigManager',
    'NodeProjectScanner', 
    'NodeProject',
    'CleanupScheduler',
    'Logger'
]