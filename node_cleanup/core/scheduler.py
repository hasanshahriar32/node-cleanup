"""
Cleanup Scheduler
Manages periodic scanning and cleanup operations
"""

import threading
import time
from datetime import datetime, timedelta
from typing import List, Callable, Optional
import schedule

from .scanner import NodeProjectScanner, NodeProject

class CleanupScheduler:
    def __init__(self, config_manager, logger):
        self.config_manager = config_manager
        self.logger = logger
        self.scanner = NodeProjectScanner(logger)
        self.running = False
        self.scan_thread = None
        self.last_scan_time = None
        self.scan_results = []
        self.scan_callbacks = []
        
    def add_scan_callback(self, callback: Callable):
        """Add callback to be called when scan completes"""
        self.scan_callbacks.append(callback)
    
    def start(self):
        """Start the scheduler"""
        self.running = True
        self.logger.log("Scheduler started")
        
        # Set up scheduled tasks based on configuration
        self._setup_schedule()
        
        # Start schedule loop
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False
        schedule.clear()
        self.logger.log("Scheduler stopped")
    
    def _setup_schedule(self):
        """Setup scheduled tasks based on configuration"""
        config = self.config_manager.get_config()
        
        # Clear existing schedules
        schedule.clear()
        
        # Schedule based on scan frequency
        frequency = config.get('scan_frequency', 'daily')
        scan_time = config.get('scan_time', '02:00')
        
        if frequency == 'hourly':
            schedule.every().hour.do(self._scheduled_scan)
        elif frequency == 'daily':
            schedule.every().day.at(scan_time).do(self._scheduled_scan)
        elif frequency == 'weekly':
            schedule.every().week.do(self._scheduled_scan)
        elif frequency == 'monthly':
            schedule.every(30).days.do(self._scheduled_scan)
        
        self.logger.log(f"Scheduled scan: {frequency} at {scan_time}")
    
    def _scheduled_scan(self):
        """Perform scheduled scan and cleanup"""
        self.logger.log("Starting scheduled scan")
        
        try:
            # Perform scan
            self.perform_scan()
            
            # Check if auto-cleanup is enabled
            config = self.config_manager.get_config()
            if config.get('auto_cleanup', False):
                self._auto_cleanup()
            
        except Exception as e:
            self.logger.log(f"Error in scheduled scan: {str(e)}")
    
    def _auto_cleanup(self):
        """Perform automatic cleanup based on configuration"""
        config = self.config_manager.get_config()
        age_threshold = config.get('age_threshold_days', 30)
        
        cleaned_projects = []
        total_size_cleaned = 0
        
        for project in self.scan_results:
            if project.is_old(age_threshold) and project.has_node_modules:
                try:
                    size_before = project.node_modules_size
                    project.delete_node_modules()
                    cleaned_projects.append(project.project_name)
                    total_size_cleaned += size_before
                    
                    self.logger.log(f"Auto-cleaned: {project.project_name}")
                    
                except Exception as e:
                    self.logger.log(f"Failed to auto-clean {project.project_name}: {str(e)}")
        
        if cleaned_projects:
            self.logger.log(f"Auto-cleanup completed. Cleaned {len(cleaned_projects)} projects, "
                          f"freed {self._format_size(total_size_cleaned)}")
        else:
            self.logger.log("Auto-cleanup completed. No projects to clean.")
    
    def perform_scan(self) -> List[NodeProject]:
        """Perform immediate scan"""
        config = self.config_manager.get_config()
        exclude_paths = config.get('exclude_paths', [])
        scan_paths = config.get('scan_paths', [])
        
        self.logger.log("Starting manual scan")
        
        if scan_paths:
            # Scan specific paths
            all_projects = []
            for path in scan_paths:
                projects = self.scanner.scan_directory(path, exclude_paths)
                all_projects.extend(projects)
            self.scan_results = all_projects
        else:
            # Scan entire system
            self.scan_results = self.scanner.scan_system(exclude_paths)
        
        self.last_scan_time = datetime.now()
        
        # Notify callbacks
        for callback in self.scan_callbacks:
            try:
                callback(self.scan_results)
            except Exception as e:
                self.logger.log(f"Error in scan callback: {str(e)}")
        
        self.logger.log(f"Scan completed. Found {len(self.scan_results)} projects")
        return self.scan_results
    
    def get_old_projects(self, age_threshold_days: Optional[int] = None) -> List[NodeProject]:
        """Get projects older than threshold"""
        if age_threshold_days is None:
            config = self.config_manager.get_config()
            age_threshold_days = config.get('age_threshold_days', 30)
        
        # Ensure age_threshold_days is an int
        threshold = age_threshold_days if age_threshold_days is not None else 30
        return [project for project in self.scan_results 
                if project.is_old(threshold) and project.has_node_modules]
    
    def get_scan_summary(self) -> dict:
        """Get summary of last scan"""
        if not self.scan_results:
            return {
                'total_projects': 0,
                'projects_with_node_modules': 0,
                'total_size': 0,
                'old_projects': 0,
                'last_scan': None
            }
        
        projects_with_modules = [p for p in self.scan_results if p.has_node_modules]
        total_size = sum(p.node_modules_size for p in projects_with_modules)
        
        config = self.config_manager.get_config()
        age_threshold = config.get('age_threshold_days', 30)
        old_projects = self.get_old_projects(age_threshold)
        
        return {
            'total_projects': len(self.scan_results),
            'projects_with_node_modules': len(projects_with_modules),
            'total_size': total_size,
            'old_projects': len(old_projects),
            'last_scan': self.last_scan_time
        }
    
    def _format_size(self, size_bytes: int) -> str:
        """Format size in human readable format"""
        if size_bytes == 0:
            return "0 B"
        
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        size = float(size_bytes)
        unit_index = 0
        
        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1
        
        return f"{size:.1f} {units[unit_index]}"
    
    def cleanup_projects(self, projects: List[NodeProject]) -> dict:
        """Clean up specified projects"""
        results = {
            'success': [],
            'failed': [],
            'total_size_cleaned': 0
        }
        
        for project in projects:
            try:
                size_before = project.node_modules_size
                project.delete_node_modules()
                results['success'].append(project.project_name)
                results['total_size_cleaned'] += size_before
                
                self.logger.log(f"Cleaned: {project.project_name} "
                              f"({self._format_size(size_before)})")
                
            except Exception as e:
                results['failed'].append({
                    'project': project.project_name,
                    'error': str(e)
                })
                self.logger.log(f"Failed to clean {project.project_name}: {str(e)}")
        
        return results
