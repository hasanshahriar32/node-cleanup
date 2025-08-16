#!/usr/bin/env python3
"""
Node.js Project Cleanup Manager
Main entry point for the application
"""

import sys
import threading
import tkinter as tk
from tkinter import messagebox
import os
import signal

from gui import NodeCleanupGUI
from system_tray import SystemTrayApp
from scheduler import CleanupScheduler
from config_manager import ConfigManager
from logger import Logger

class NodeCleanupApp:
    def __init__(self):
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.scheduler = CleanupScheduler(self.config_manager, self.logger)
        self.gui = None
        self.tray_app = None
        self.running = True
        
    def start(self):
        """Start the application"""
        try:
            # Initialize GUI
            root = tk.Tk()
            root.withdraw()  # Hide main window initially
            
            self.gui = NodeCleanupGUI(root, self.config_manager, self.scheduler, self.logger)
            
            # Initialize system tray
            self.tray_app = SystemTrayApp(self.gui, self.scheduler, self.logger)
            
            # Start scheduler in background thread
            scheduler_thread = threading.Thread(target=self.scheduler.start, daemon=True)
            scheduler_thread.start()
            
            # Start system tray in background thread
            tray_thread = threading.Thread(target=self.tray_app.run, daemon=True)
            tray_thread.start()
            
            self.logger.log("Application started successfully")
            
            # Run main GUI loop
            root.mainloop()
            
        except Exception as e:
            self.logger.log(f"Error starting application: {str(e)}")
            messagebox.showerror("Error", f"Failed to start application: {str(e)}")
            
    def stop(self):
        """Stop the application"""
        self.running = False
        if self.scheduler:
            self.scheduler.stop()
        if self.tray_app:
            self.tray_app.stop()
        self.logger.log("Application stopped")

def signal_handler(signum, frame):
    """Handle system signals for graceful shutdown"""
    sys.exit(0)

if __name__ == "__main__":
    # Handle Ctrl+C gracefully
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        app = NodeCleanupApp()
        app.start()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
