"""
Utility Functions
Common utility functions used throughout the application
"""

import os
import sys
import subprocess
import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import psutil
from datetime import datetime

def get_system_info() -> Dict[str, Any]:
    """Get system information"""
    try:
        return {
            'platform': sys.platform,
            'python_version': sys.version,
            'cpu_count': psutil.cpu_count(),
            'memory_total': psutil.virtual_memory().total,
            'disk_usage': {drive.device: {
                'total': shutil.disk_usage(drive.mountpoint).total,
                'free': shutil.disk_usage(drive.mountpoint).free
            } for drive in psutil.disk_partitions() if drive.fstype}
        }
    except Exception as e:
        return {'error': str(e)}

def format_bytes(bytes_value: int) -> str:
    """Format bytes to human readable string"""
    if bytes_value == 0:
        return "0 B"
    
    units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
    size = float(bytes_value)
    unit_index = 0
    
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    
    return f"{size:.1f} {units[unit_index]}"

def is_node_project(directory_path: str) -> bool:
    """Check if directory is a Node.js project"""
    package_json_path = os.path.join(directory_path, 'package.json')
    return os.path.isfile(package_json_path)

def get_package_info(package_json_path: str) -> Optional[Dict]:
    """Get package.json information"""
    try:
        with open(package_json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None

def safe_delete_directory(directory_path: str) -> Tuple[bool, str]:
    """Safely delete a directory with error handling"""
    try:
        if not os.path.exists(directory_path):
            return True, "Directory does not exist"
        
        if not os.path.isdir(directory_path):
            return False, "Path is not a directory"
        
        # Check if we have permission
        if not os.access(directory_path, os.W_OK):
            return False, "No write permission"
        
        # Try to delete
        shutil.rmtree(directory_path)
        return True, "Successfully deleted"
        
    except PermissionError:
        return False, "Permission denied"
    except FileNotFoundError:
        return True, "Directory already deleted"
    except OSError as e:
        return False, f"OS error: {str(e)}"
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"

def get_directory_size(directory_path: str) -> int:
    """Get total size of directory in bytes"""
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(directory_path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
                except (OSError, FileNotFoundError):
                    continue
    except (OSError, PermissionError):
        pass
    
    return total_size

def get_available_drives() -> List[str]:
    """Get list of available drives on Windows"""
    drives = []
    try:
        if sys.platform == 'win32':
            import string
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.exists(drive):
                    drives.append(drive)
        else:
            # For Unix-like systems, return common mount points
            drives = ['/']
            for mount_point in ['/home', '/usr', '/opt', '/var']:
                if os.path.exists(mount_point):
                    drives.append(mount_point)
    except Exception:
        drives = ['/'] if sys.platform != 'win32' else ['C:\\']
    
    return drives

def is_process_running(process_name: str) -> bool:
    """Check if a process is running"""
    try:
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] == process_name:
                return True
    except Exception:
        pass
    return False

def kill_process_by_name(process_name: str) -> bool:
    """Kill process by name"""
    try:
        for proc in psutil.process_iter(['name', 'pid']):
            if proc.info['name'] == process_name:
                proc.kill()
                return True
    except Exception:
        pass
    return False

def validate_path(path: str) -> Tuple[bool, str]:
    """Validate if path exists and is accessible"""
    if not path:
        return False, "Path is empty"
    
    if not os.path.exists(path):
        return False, "Path does not exist"
    
    if not os.path.isdir(path):
        return False, "Path is not a directory"
    
    if not os.access(path, os.R_OK):
        return False, "No read permission"
    
    return True, "Path is valid"

def create_backup(source_path: str, backup_dir: str) -> Tuple[bool, str]:
    """Create backup of directory"""
    try:
        if not os.path.exists(source_path):
            return False, "Source path does not exist"
        
        # Create backup directory if it doesn't exist
        os.makedirs(backup_dir, exist_ok=True)
        
        # Generate backup name with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f"{os.path.basename(source_path)}_backup_{timestamp}"
        backup_path = os.path.join(backup_dir, backup_name)
        
        # Copy directory
        shutil.copytree(source_path, backup_path)
        
        return True, backup_path
        
    except Exception as e:
        return False, str(e)

def get_node_version(project_path: str) -> Optional[str]:
    """Get Node.js version used by project"""
    try:
        # Check for .nvmrc file
        nvmrc_path = os.path.join(project_path, '.nvmrc')
        if os.path.exists(nvmrc_path):
            with open(nvmrc_path, 'r') as f:
                return f.read().strip()
        
        # Check package.json engines field
        package_json_path = os.path.join(project_path, 'package.json')
        if os.path.exists(package_json_path):
            package_info = get_package_info(package_json_path)
            if package_info and 'engines' in package_info:
                engines = package_info['engines']
                if 'node' in engines:
                    return engines['node']
        
        return None
        
    except Exception:
        return None

def estimate_cleanup_time(directory_size: int) -> str:
    """Estimate time needed for cleanup based on directory size"""
    # Rough estimate: 100MB per second on average hardware
    bytes_per_second = 100 * 1024 * 1024  # 100MB/s
    
    if directory_size == 0:
        return "< 1 second"
    
    seconds = directory_size / bytes_per_second
    
    if seconds < 1:
        return "< 1 second"
    elif seconds < 60:
        return f"{int(seconds)} seconds"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    else:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''}"

def get_npm_cache_size() -> int:
    """Get size of npm cache"""
    try:
        if sys.platform == 'win32':
            # Windows npm cache location
            cache_path = os.path.join(os.getenv('APPDATA', ''), 'npm-cache')
        else:
            # Unix-like npm cache location
            cache_path = os.path.join(os.path.expanduser('~'), '.npm')
        
        if os.path.exists(cache_path):
            return get_directory_size(cache_path)
        
        return 0
        
    except Exception:
        return 0

def clean_npm_cache() -> Tuple[bool, str]:
    """Clean npm cache"""
    try:
        result = subprocess.run(['npm', 'cache', 'clean', '--force'], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            return True, "npm cache cleaned successfully"
        else:
            return False, f"npm cache clean failed: {result.stderr}"
        
    except subprocess.TimeoutExpired:
        return False, "npm cache clean timed out"
    except FileNotFoundError:
        return False, "npm command not found"
    except Exception as e:
        return False, f"Error cleaning npm cache: {str(e)}"

def is_admin() -> bool:
    """Check if running with administrator privileges"""
    try:
        if sys.platform == 'win32':
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin()
        else:
            return os.geteuid() == 0
    except Exception:
        return False

def get_temp_directory() -> str:
    """Get system temporary directory"""
    try:
        import tempfile
        return tempfile.gettempdir()
    except Exception:
        if sys.platform == 'win32':
            return os.getenv('TEMP', 'C:\\temp')
        else:
            return '/tmp'

def ensure_directory_exists(directory_path: str) -> bool:
    """Ensure directory exists, create if necessary"""
    try:
        os.makedirs(directory_path, exist_ok=True)
        return True
    except Exception:
        return False

def get_file_hash(file_path: str) -> Optional[str]:
    """Get SHA256 hash of file"""
    try:
        import hashlib
        sha256_hash = hashlib.sha256()
        
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        
        return sha256_hash.hexdigest()
        
    except Exception:
        return None
