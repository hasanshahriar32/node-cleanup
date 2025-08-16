"""
Command Line Interface for Node.js Cleanup Manager
"""

import argparse
import sys
import json
from typing import List, Optional, Union
from pathlib import Path

from .core.config_manager import ConfigManager
from .core.scanner import NodeProjectScanner
from .core.scheduler import CleanupScheduler
from .core.logger import Logger
from .core.utils import format_bytes


class NodeCleanupCLI:
    def __init__(self):
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.scanner = NodeProjectScanner(self.logger)
        self.scheduler = CleanupScheduler(self.config_manager, self.logger)

    def scan_projects(self, paths: Optional[List[str]] = None, exclude: Optional[List[str]] = None) -> None:
        """Scan for Node.js projects"""
        print("🔍 Scanning for Node.js projects...")
        
        if paths:
            all_projects = []
            for path in paths:
                if Path(path).exists():
                    projects = self.scanner.scan_directory(path, exclude or [])
                    all_projects.extend(projects)
                else:
                    print(f"❌ Path does not exist: {path}")
        else:
            all_projects = self.scanner.scan_system(exclude or [])
        
        if not all_projects:
            print("✅ No Node.js projects found")
            return
        
        print(f"📁 Found {len(all_projects)} Node.js projects:")
        print()
        
        total_size = 0
        projects_with_modules = 0
        
        for project in all_projects:
            status = "📦" if project.has_node_modules else "📋"
            size_str = f"({project.get_size_human_readable()})" if project.has_node_modules else ""
            print(f"{status} {project.project_name:<30} {project.path:<50} {size_str}")
            
            if project.has_node_modules:
                total_size += project.node_modules_size
                projects_with_modules += 1
        
        print()
        print(f"📊 Summary:")
        print(f"   • Total projects: {len(all_projects)}")
        print(f"   • With node_modules: {projects_with_modules}")
        print(f"   • Total size: {format_bytes(total_size)}")

    def clean_old_projects(self, age_days: int, dry_run: bool = False, paths: Optional[List[str]] = None) -> None:
        """Clean old Node.js projects"""
        print(f"🧹 Finding projects older than {age_days} days...")
        
        # Perform scan first
        if paths:
            all_projects = []
            for path in paths:
                if Path(path).exists():
                    projects = self.scanner.scan_directory(path)
                    all_projects.extend(projects)
        else:
            all_projects = self.scanner.scan_system()
        
        # Filter old projects
        old_projects = [p for p in all_projects if p.is_old(age_days) and p.has_node_modules]
        
        if not old_projects:
            print("✅ No old projects found to clean")
            return
        
        print(f"📋 Found {len(old_projects)} old projects:")
        total_size = sum(p.node_modules_size for p in old_projects)
        
        for project in old_projects:
            print(f"   📦 {project.project_name:<30} {project.get_size_human_readable():<10} {project.path}")
        
        print(f"💾 Total space to be freed: {format_bytes(total_size)}")
        
        if dry_run:
            print("🔍 Dry run - no files were deleted")
            return
        
        # Confirm deletion
        response = input(f"\n⚠️  Delete node_modules from {len(old_projects)} projects? (y/N): ")
        if response.lower() != 'y':
            print("❌ Operation cancelled")
            return
        
        # Perform cleanup
        print("🗑️  Cleaning up...")
        results = self.scheduler.cleanup_projects(old_projects)
        
        print(f"✅ Cleanup completed:")
        print(f"   • Successfully cleaned: {len(results['success'])}")
        print(f"   • Failed: {len(results['failed'])}")
        print(f"   • Space freed: {format_bytes(results['total_size_cleaned'])}")
        
        if results['failed']:
            print("\n❌ Failed projects:")
            for failed in results['failed']:
                print(f"   • {failed['project']}: {failed['error']}")

    def show_config(self) -> None:
        """Display current configuration"""
        config = self.config_manager.get_config()
        
        print("⚙️  Current Configuration:")
        print(f"   • Scan frequency: {config.get('scan_frequency', 'daily')}")
        print(f"   • Scan time: {config.get('scan_time', '02:00')}")
        print(f"   • Age threshold: {config.get('age_threshold_days', 30)} days")
        print(f"   • Auto cleanup: {'enabled' if config.get('auto_cleanup', False) else 'disabled'}")
        print(f"   • Scan paths: {config.get('scan_paths', ['system-wide'])}")
        print(f"   • Exclude paths: {config.get('exclude_paths', [])}")

    def set_config(self, key: str, value: str) -> None:
        """Set configuration value"""
        # Convert value to appropriate type
        converted_value: Union[str, int, bool, List[str]] = value
        
        if key in ['age_threshold_days']:
            try:
                converted_value = int(value)
            except ValueError:
                print(f"❌ Invalid value for {key}: must be a number")
                return
        elif key in ['auto_cleanup']:
            converted_value = value.lower() in ['true', 'yes', '1', 'on']
        elif key in ['scan_paths', 'exclude_paths']:
            converted_value = [p.strip() for p in value.split(',') if p.strip()]
        
        self.config_manager.set_setting(key, converted_value)
        print(f"✅ Configuration updated: {key} = {converted_value}")

    def start_gui(self) -> None:
        """Start the GUI application"""
        try:
            import tkinter as tk
            from .core.gui import NodeCleanupGUI
            from .core.system_tray import SystemTrayApp
            import threading
            
            print("🖥️  Starting GUI application...")
            
            # Initialize GUI
            root = tk.Tk()
            root.withdraw()  # Hide initially
            
            gui = NodeCleanupGUI(root, self.config_manager, self.scheduler, self.logger)
            
            # Initialize system tray
            tray_app = SystemTrayApp(gui, self.scheduler, self.logger)
            
            # Start scheduler
            scheduler_thread = threading.Thread(target=self.scheduler.start, daemon=True)
            scheduler_thread.start()
            
            # Start system tray
            tray_thread = threading.Thread(target=tray_app.run, daemon=True)
            tray_thread.start()
            
            self.logger.log("GUI application started")
            
            # Show GUI and start main loop
            gui.show()
            root.mainloop()
            
        except ImportError as e:
            print(f"❌ GUI dependencies not available: {e}")
            print("💡 Install GUI dependencies: pip install tkinter pillow pystray")
        except Exception as e:
            print(f"❌ Error starting GUI: {e}")

    def start_daemon(self) -> None:
        """Start as background daemon"""
        print("🔄 Starting background daemon...")
        print("   • Press Ctrl+C to stop")
        
        try:
            # Start scheduler
            self.scheduler.start()
        except KeyboardInterrupt:
            print("\n🛑 Daemon stopped by user")
        except Exception as e:
            print(f"❌ Error running daemon: {e}")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Node.js Cleanup Manager - Manage and cleanup node_modules folders',
        prog='node-cleanup'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Scan for Node.js projects')
    scan_parser.add_argument('paths', nargs='*', help='Paths to scan (default: system-wide)')
    scan_parser.add_argument('--exclude', '-e', action='append', help='Paths to exclude')
    
    # Clean command
    clean_parser = subparsers.add_parser('clean', help='Clean old Node.js projects')
    clean_parser.add_argument('--age', '-a', type=int, default=30, help='Age threshold in days (default: 30)')
    clean_parser.add_argument('--dry-run', '-d', action='store_true', help='Show what would be deleted without deleting')
    clean_parser.add_argument('paths', nargs='*', help='Paths to scan (default: system-wide)')
    
    # Config commands
    config_parser = subparsers.add_parser('config', help='Manage configuration')
    config_subparsers = config_parser.add_subparsers(dest='config_action', help='Config actions')
    
    config_subparsers.add_parser('show', help='Show current configuration')
    
    set_parser = config_subparsers.add_parser('set', help='Set configuration value')
    set_parser.add_argument('key', help='Configuration key')
    set_parser.add_argument('value', help='Configuration value')
    
    # GUI command
    subparsers.add_parser('gui', help='Start GUI application')
    
    # Daemon command
    subparsers.add_parser('daemon', help='Start as background daemon')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = NodeCleanupCLI()
    
    try:
        if args.command == 'scan':
            cli.scan_projects(args.paths if args.paths else None, args.exclude)
        
        elif args.command == 'clean':
            cli.clean_old_projects(args.age, args.dry_run, args.paths if args.paths else None)
        
        elif args.command == 'config':
            if args.config_action == 'show':
                cli.show_config()
            elif args.config_action == 'set':
                cli.set_config(args.key, args.value)
            else:
                config_parser.print_help()
        
        elif args.command == 'gui':
            cli.start_gui()
        
        elif args.command == 'daemon':
            cli.start_daemon()
    
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()