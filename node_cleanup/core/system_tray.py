"""
System Tray Integration
Provides system tray functionality for background operation
"""

import tkinter as tk
from tkinter import messagebox
import threading
import time
try:
    import pystray
    from pystray import MenuItem as item
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    pystray = None
    item = None
    Image = None
    ImageDraw = None
    print("Warning: pystray not available. System tray functionality disabled.")

class SystemTrayApp:
    def __init__(self, gui, scheduler, logger):
        self.gui = gui
        self.scheduler = scheduler
        self.logger = logger
        self.icon = None
        self.running = False
        
        if not TRAY_AVAILABLE:
            self.logger.log("System tray not available - pystray not installed")
    
    def create_icon_image(self):
        """Create simple icon image"""
        if not TRAY_AVAILABLE or Image is None or ImageDraw is None:
            return None
        
        # Create a simple icon - a circle with "N" for Node
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(image)
        
        # Draw circle
        draw.ellipse([8, 8, width-8, height-8], fill='#68CC6B', outline='#4CAF50', width=2)
        
        # Draw "N" (simplified)
        draw.text((width//2-8, height//2-10), "N", fill='white', font=None)
        
        return image
    
    def show_gui(self, icon=None, item=None):
        """Show the main GUI"""
        if self.gui:
            self.gui.show()
    
    def perform_scan(self, icon=None, item=None):
        """Trigger immediate scan"""
        try:
            # Run scan in background thread
            def scan_thread():
                results = self.scheduler.perform_scan()
                summary = self.scheduler.get_scan_summary()
                
                # Show notification or message
                message = (f"Scan completed!\n"
                          f"Found {summary['total_projects']} projects\n"
                          f"Projects with node_modules: {summary['projects_with_node_modules']}\n"
                          f"Old projects: {summary['old_projects']}")
                
                if TRAY_AVAILABLE and self.icon:
                    self.icon.notify("Scan Complete", message)
                else:
                    messagebox.showinfo("Scan Complete", message)
            
            threading.Thread(target=scan_thread, daemon=True).start()
            
        except Exception as e:
            self.logger.log(f"Error performing scan from tray: {str(e)}")
    
    def show_scan_results(self, icon=None, item=None):
        """Show scan results window"""
        if self.gui:
            self.gui.show_scan_results()
    
    def quit_application(self, icon=None, item=None):
        """Quit the application"""
        if self.icon:
            self.icon.stop()
        if self.gui:
            self.gui.quit_application()
    
    def create_menu(self):
        """Create context menu for system tray"""
        if not TRAY_AVAILABLE or pystray is None or item is None:
            return None
        
        return pystray.Menu(
            item('Show', self.show_gui, default=True),
            item('Scan Now', self.perform_scan),
            item('Scan Results', self.show_scan_results),
            pystray.Menu.SEPARATOR,
            item('Quit', self.quit_application)
        )
    
    def run(self):
        """Run the system tray"""
        if not TRAY_AVAILABLE:
            return
        
        try:
            self.running = True
            
            # Create icon
            image = self.create_icon_image()
            menu = self.create_menu()
            
            if pystray is not None:
                self.icon = pystray.Icon(
                    "NodeCleanup",
                    image,
                    "Node.js Cleanup Manager",
                    menu
                )
            
            self.logger.log("System tray started")
            
            # Run the icon (this blocks)
            if self.icon is not None:
                self.icon.run()
            
        except Exception as e:
            self.logger.log(f"Error running system tray: {str(e)}")
    
    def stop(self):
        """Stop the system tray"""
        self.running = False
        if self.icon:
            self.icon.stop()
        self.logger.log("System tray stopped")
    
    def update_tooltip(self, message: str):
        """Update system tray tooltip"""
        if self.icon:
            self.icon.title = f"Node.js Cleanup Manager - {message}"
    
    def show_notification(self, title: str, message: str):
        """Show system notification"""
        if TRAY_AVAILABLE and self.icon:
            self.icon.notify(title, message)
        else:
            # Fallback to message box
            messagebox.showinfo(title, message)

# Simple fallback tray for when pystray is not available
class SimpleTrayApp:
    def __init__(self, gui, scheduler, logger):
        self.gui = gui
        self.scheduler = scheduler
        self.logger = logger
        self.running = False
    
    def run(self):
        """Simple fallback - just log that tray is not available"""
        self.logger.log("System tray not available - running without tray support")
        self.running = True
        
        # Keep thread alive
        while self.running:
            time.sleep(1)
    
    def stop(self):
        self.running = False
    
    def show_notification(self, title: str, message: str):
        messagebox.showinfo(title, message)

# Use appropriate tray class based on availability  
if not TRAY_AVAILABLE:
    # Replace SystemTrayApp with SimpleTrayApp when pystray not available
    globals()['SystemTrayApp'] = SimpleTrayApp
