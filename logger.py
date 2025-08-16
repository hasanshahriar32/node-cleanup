"""
Logging System
Handles application logging and log management
"""

import os
import logging
from datetime import datetime, timedelta
from typing import List
import threading

class Logger:
    def __init__(self):
        self.log_dir = self._get_log_directory()
        self.log_file = os.path.join(self.log_dir, f"nodeCleanup_{datetime.now().strftime('%Y%m%d')}.log")
        self.memory_logs = []
        self.max_memory_logs = 1000
        self.lock = threading.Lock()
        
        self._setup_logging()
    
    def _get_log_directory(self) -> str:
        """Get directory for log files"""
        if os.name == 'nt':  # Windows
            app_data = os.getenv('APPDATA', os.path.expanduser('~'))
            log_dir = os.path.join(app_data, 'NodeCleanup', 'logs')
        else:
            log_dir = os.path.join(os.path.expanduser('~'), '.nodeCleanup', 'logs')
        
        os.makedirs(log_dir, exist_ok=True)
        return log_dir
    
    def _setup_logging(self):
        """Setup Python logging"""
        # Create logger
        self.logger = logging.getLogger('NodeCleanup')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Create file handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def log(self, message: str, level: str = 'INFO'):
        """Log a message"""
        with self.lock:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            formatted_message = f"{timestamp} - {level} - {message}"
            
            # Add to memory logs
            self.memory_logs.append(formatted_message)
            
            # Keep only recent logs in memory
            if len(self.memory_logs) > self.max_memory_logs:
                self.memory_logs = self.memory_logs[-self.max_memory_logs:]
            
            # Log using Python logging
            if level.upper() == 'ERROR':
                self.logger.error(message)
            elif level.upper() == 'WARNING':
                self.logger.warning(message)
            elif level.upper() == 'DEBUG':
                self.logger.debug(message)
            else:
                self.logger.info(message)
    
    def log_error(self, message: str):
        """Log an error message"""
        self.log(message, 'ERROR')
    
    def log_warning(self, message: str):
        """Log a warning message"""
        self.log(message, 'WARNING')
    
    def log_debug(self, message: str):
        """Log a debug message"""
        self.log(message, 'DEBUG')
    
    def get_recent_logs(self, count: int = 100) -> List[str]:
        """Get recent log entries"""
        with self.lock:
            return self.memory_logs[-count:] if count > 0 else self.memory_logs[:]
    
    def get_log_file_path(self) -> str:
        """Get current log file path"""
        return self.log_file
    
    def clear_logs(self):
        """Clear memory logs"""
        with self.lock:
            self.memory_logs.clear()
    
    def cleanup_old_logs(self, retention_days: int = 30):
        """Clean up old log files"""
        try:
            cutoff_date = datetime.now() - timedelta(days=retention_days)
            
            for filename in os.listdir(self.log_dir):
                if filename.startswith('nodeCleanup_') and filename.endswith('.log'):
                    file_path = os.path.join(self.log_dir, filename)
                    
                    # Get file modification time
                    file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                    
                    if file_time < cutoff_date:
                        try:
                            os.remove(file_path)
                            self.log(f"Removed old log file: {filename}")
                        except Exception as e:
                            self.log_error(f"Failed to remove old log file {filename}: {str(e)}")
        
        except Exception as e:
            self.log_error(f"Error cleaning up old logs: {str(e)}")
    
    def get_log_statistics(self) -> dict:
        """Get logging statistics"""
        try:
            log_files = []
            total_size = 0
            
            for filename in os.listdir(self.log_dir):
                if filename.startswith('nodeCleanup_') and filename.endswith('.log'):
                    file_path = os.path.join(self.log_dir, filename)
                    file_size = os.path.getsize(file_path)
                    file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                    
                    log_files.append({
                        'name': filename,
                        'size': file_size,
                        'modified': file_time
                    })
                    total_size += file_size
            
            return {
                'log_files': sorted(log_files, key=lambda x: x['modified'], reverse=True),
                'total_files': len(log_files),
                'total_size': total_size,
                'memory_logs': len(self.memory_logs),
                'current_log_file': os.path.basename(self.log_file)
            }
        
        except Exception as e:
            self.log_error(f"Error getting log statistics: {str(e)}")
            return {
                'log_files': [],
                'total_files': 0,
                'total_size': 0,
                'memory_logs': len(self.memory_logs),
                'current_log_file': os.path.basename(self.log_file)
            }
    
    def export_logs(self, output_path: str, days: int = 7) -> bool:
        """Export recent logs to a file"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with open(output_path, 'w', encoding='utf-8') as output_file:
                output_file.write(f"Node.js Cleanup Manager - Log Export\n")
                output_file.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                output_file.write(f"Last {days} days\n")
                output_file.write("=" * 50 + "\n\n")
                
                # Export from log files
                for filename in sorted(os.listdir(self.log_dir)):
                    if filename.startswith('nodeCleanup_') and filename.endswith('.log'):
                        file_path = os.path.join(self.log_dir, filename)
                        file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                        
                        if file_time >= cutoff_date:
                            output_file.write(f"\n--- {filename} ---\n")
                            try:
                                with open(file_path, 'r', encoding='utf-8') as log_file:
                                    output_file.write(log_file.read())
                            except Exception as e:
                                output_file.write(f"Error reading log file: {str(e)}\n")
                
                # Export memory logs
                output_file.write(f"\n--- Current Session ---\n")
                for log_entry in self.memory_logs:
                    output_file.write(log_entry + "\n")
            
            self.log(f"Logs exported to: {output_path}")
            return True
            
        except Exception as e:
            self.log_error(f"Failed to export logs: {str(e)}")
            return False
