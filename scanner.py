"""
Node.js Project Scanner
Scans filesystem for Node.js projects and analyzes node_modules folders
"""

import os
import json
import time
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import shutil
from datetime import datetime, timedelta

class NodeProject:
    def __init__(self, path: str, package_json_path: str):
        self.path = path
        self.package_json_path = package_json_path
        self.node_modules_path = os.path.join(path, 'node_modules')
        self.last_modified = None
        self.node_modules_size = 0
        self.has_node_modules = False
        self.project_name = "Unknown"
        
        self._analyze()
    
    def _analyze(self):
        """Analyze the project and node_modules folder"""
        try:
            # Get project name from package.json
            with open(self.package_json_path, 'r', encoding='utf-8') as f:
                package_data = json.load(f)
                self.project_name = package_data.get('name', os.path.basename(self.path))
        except:
            self.project_name = os.path.basename(self.path)
        
        # Check if node_modules exists and get its size
        if os.path.exists(self.node_modules_path):
            self.has_node_modules = True
            self.node_modules_size = self._get_directory_size(self.node_modules_path)
            self.last_modified = datetime.fromtimestamp(os.path.getmtime(self.node_modules_path))
        else:
            # Use package.json modification time if no node_modules
            self.last_modified = datetime.fromtimestamp(os.path.getmtime(self.package_json_path))
    
    def _get_directory_size(self, path: str) -> int:
        """Calculate total size of directory in bytes"""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total_size += os.path.getsize(filepath)
                    except (OSError, FileNotFoundError):
                        continue
        except (OSError, PermissionError):
            pass
        return total_size
    
    def get_size_human_readable(self) -> str:
        """Convert size to human readable format"""
        if self.node_modules_size == 0:
            return "0 B"
        
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        size = float(self.node_modules_size)
        unit_index = 0
        
        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1
        
        return f"{size:.1f} {units[unit_index]}"
    
    def is_old(self, threshold_days: int) -> bool:
        """Check if project is older than threshold"""
        if not self.last_modified:
            return False
        
        threshold_date = datetime.now() - timedelta(days=threshold_days)
        return self.last_modified < threshold_date
    
    def delete_node_modules(self) -> bool:
        """Delete node_modules folder"""
        if not self.has_node_modules:
            return True
        
        try:
            shutil.rmtree(self.node_modules_path)
            self.has_node_modules = False
            self.node_modules_size = 0
            return True
        except Exception as e:
            raise Exception(f"Failed to delete {self.node_modules_path}: {str(e)}")

class NodeProjectScanner:
    def __init__(self, logger=None):
        self.logger = logger
        self.scan_progress_callback = None
        
    def set_progress_callback(self, callback):
        """Set callback for scan progress updates"""
        self.scan_progress_callback = callback
    
    def scan_directory(self, root_path: str, exclude_paths: Optional[List[str]] = None) -> List[NodeProject]:
        """Scan directory for Node.js projects"""
        if exclude_paths is None:
            exclude_paths = []
        
        projects = []
        total_dirs = 0
        scanned_dirs = 0
        
        # First pass: count directories for progress
        for root, dirs, files in os.walk(root_path):
            # Skip excluded paths
            if any(excluded in root for excluded in exclude_paths):
                continue
            total_dirs += 1
        
        # Second pass: actual scanning
        for root, dirs, files in os.walk(root_path):
            scanned_dirs += 1
            
            # Update progress
            if self.scan_progress_callback:
                progress = (scanned_dirs / total_dirs) * 100 if total_dirs > 0 else 0
                self.scan_progress_callback(progress, root)
            
            # Skip excluded paths
            if any(excluded in root for excluded in exclude_paths):
                continue
            
            # Skip node_modules directories themselves
            if 'node_modules' in root:
                continue
                
            # Look for package.json
            if 'package.json' in files:
                try:
                    package_json_path = os.path.join(root, 'package.json')
                    project = NodeProject(root, package_json_path)
                    projects.append(project)
                    
                    if self.logger:
                        self.logger.log(f"Found project: {project.project_name} at {root}")
                        
                except Exception as e:
                    if self.logger:
                        self.logger.log(f"Error analyzing project at {root}: {str(e)}")
        
        if self.logger:
            self.logger.log(f"Scan completed. Found {len(projects)} Node.js projects")
        
        return projects
    
    def get_system_drives(self) -> List[str]:
        """Get all available drives on Windows"""
        import string
        drives = []
        
        for letter in string.ascii_uppercase:
            drive = f"{letter}:\\"
            if os.path.exists(drive):
                drives.append(drive)
        
        return drives
    
    def scan_system(self, exclude_paths: Optional[List[str]] = None) -> List[NodeProject]:
        """Scan entire system for Node.js projects"""
        if exclude_paths is None:
            exclude_paths = [
                'Windows',
                'Program Files',
                'Program Files (x86)',
                'System Volume Information',
                '$Recycle.Bin',
                'ProgramData'
            ]
        
        all_projects = []
        drives = self.get_system_drives()
        
        for drive in drives:
            if self.logger:
                self.logger.log(f"Scanning drive: {drive}")
            
            try:
                projects = self.scan_directory(drive, exclude_paths)
                all_projects.extend(projects)
            except Exception as e:
                if self.logger:
                    self.logger.log(f"Error scanning drive {drive}: {str(e)}")
        
        return all_projects
