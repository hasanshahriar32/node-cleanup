"""
Main GUI Application
Tkinter-based user interface for configuration and monitoring
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from datetime import datetime
from typing import List

from .scanner import NodeProject

class NodeCleanupGUI:
    def __init__(self, root, config_manager, scheduler, logger):
        self.root = root
        self.config_manager = config_manager
        self.scheduler = scheduler
        self.logger = logger
        
        self.setup_window()
        self.create_widgets()
        self.load_config()
        
        # Add scan callback
        self.scheduler.add_scan_callback(self.on_scan_complete)
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_window(self):
        """Setup main window"""
        self.root.title("Node.js Cleanup Manager")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Center window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        self.root.geometry(f"800x600+{x}+{y}")
    
    def create_widgets(self):
        """Create GUI widgets"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_scan_tab()
        self.create_config_tab()
        self.create_log_tab()
    
    def create_dashboard_tab(self):
        """Create dashboard tab"""
        dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_frame, text="Dashboard")
        
        # Status section
        status_frame = ttk.LabelFrame(dashboard_frame, text="Status", padding=10)
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_label = ttk.Label(status_frame, text="Ready")
        self.status_label.pack(anchor=tk.W)
        
        self.last_scan_label = ttk.Label(status_frame, text="Last scan: Never")
        self.last_scan_label.pack(anchor=tk.W)
        
        # Summary section
        summary_frame = ttk.LabelFrame(dashboard_frame, text="Scan Summary", padding=10)
        summary_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.total_projects_label = ttk.Label(summary_frame, text="Total projects: 0")
        self.total_projects_label.pack(anchor=tk.W)
        
        self.projects_with_modules_label = ttk.Label(summary_frame, text="Projects with node_modules: 0")
        self.projects_with_modules_label.pack(anchor=tk.W)
        
        self.total_size_label = ttk.Label(summary_frame, text="Total size: 0 B")
        self.total_size_label.pack(anchor=tk.W)
        
        self.old_projects_label = ttk.Label(summary_frame, text="Old projects: 0")
        self.old_projects_label.pack(anchor=tk.W)
        
        # Actions section
        actions_frame = ttk.LabelFrame(dashboard_frame, text="Actions", padding=10)
        actions_frame.pack(fill=tk.X, padx=10, pady=5)
        
        buttons_frame = ttk.Frame(actions_frame)
        buttons_frame.pack(fill=tk.X)
        
        self.scan_button = ttk.Button(buttons_frame, text="Scan Now", command=self.start_scan)
        self.scan_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.cleanup_button = ttk.Button(buttons_frame, text="Cleanup Old Projects", 
                                       command=self.cleanup_old_projects, state=tk.DISABLED)
        self.cleanup_button.pack(side=tk.LEFT)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(actions_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(10, 0))
        
        self.progress_label = ttk.Label(actions_frame, text="")
        self.progress_label.pack(anchor=tk.W)
    
    def create_scan_tab(self):
        """Create scan results tab"""
        scan_frame = ttk.Frame(self.notebook)
        self.notebook.add(scan_frame, text="Scan Results")
        
        # Toolbar
        toolbar_frame = ttk.Frame(scan_frame)
        toolbar_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(toolbar_frame, text="Refresh", command=self.refresh_scan_results).pack(side=tk.LEFT)
        ttk.Button(toolbar_frame, text="Select All Old", command=self.select_all_old).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(toolbar_frame, text="Delete Selected", command=self.delete_selected).pack(side=tk.LEFT, padx=(10, 0))
        
        # Results tree
        tree_frame = ttk.Frame(scan_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Create treeview with scrollbars
        self.tree = ttk.Treeview(tree_frame, columns=('path', 'size', 'modified', 'age'), show='tree headings')
        
        # Configure columns
        self.tree.heading('#0', text='Project Name')
        self.tree.heading('path', text='Path')
        self.tree.heading('size', text='Size')
        self.tree.heading('modified', text='Last Modified')
        self.tree.heading('age', text='Age (days)')
        
        self.tree.column('#0', width=200)
        self.tree.column('path', width=300)
        self.tree.column('size', width=100)
        self.tree.column('modified', width=150)
        self.tree.column('age', width=100)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
    
    def create_config_tab(self):
        """Create configuration tab"""
        config_frame = ttk.Frame(self.notebook)
        self.notebook.add(config_frame, text="Configuration")
        
        # Create scrollable frame
        canvas = tk.Canvas(config_frame)
        scrollbar = ttk.Scrollbar(config_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Scanning settings
        scan_frame = ttk.LabelFrame(scrollable_frame, text="Scanning Settings", padding=10)
        scan_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Scan frequency
        ttk.Label(scan_frame, text="Scan Frequency:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.frequency_var = tk.StringVar()
        frequency_combo = ttk.Combobox(scan_frame, textvariable=self.frequency_var, 
                                     values=['hourly', 'daily', 'weekly', 'monthly'])
        frequency_combo.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Scan time
        ttk.Label(scan_frame, text="Scan Time (24h):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.scan_time_var = tk.StringVar()
        scan_time_entry = ttk.Entry(scan_frame, textvariable=self.scan_time_var, width=10)
        scan_time_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Age threshold
        ttk.Label(scan_frame, text="Age Threshold (days):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.age_threshold_var = tk.IntVar()
        age_threshold_spin = ttk.Spinbox(scan_frame, from_=1, to=365, textvariable=self.age_threshold_var, width=10)
        age_threshold_spin.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Cleanup settings
        cleanup_frame = ttk.LabelFrame(scrollable_frame, text="Cleanup Settings", padding=10)
        cleanup_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.auto_cleanup_var = tk.BooleanVar()
        auto_cleanup_check = ttk.Checkbutton(cleanup_frame, text="Enable automatic cleanup", 
                                           variable=self.auto_cleanup_var)
        auto_cleanup_check.pack(anchor=tk.W)
        
        self.prompt_cleanup_var = tk.BooleanVar()
        prompt_cleanup_check = ttk.Checkbutton(cleanup_frame, text="Prompt before cleanup", 
                                             variable=self.prompt_cleanup_var)
        prompt_cleanup_check.pack(anchor=tk.W)
        
        # Path settings
        path_frame = ttk.LabelFrame(scrollable_frame, text="Path Settings", padding=10)
        path_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Scan paths
        ttk.Label(path_frame, text="Scan Paths (empty = scan all drives):").pack(anchor=tk.W)
        
        scan_paths_frame = ttk.Frame(path_frame)
        scan_paths_frame.pack(fill=tk.X, pady=5)
        
        self.scan_paths_listbox = tk.Listbox(scan_paths_frame, height=4)
        self.scan_paths_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scan_paths_buttons = ttk.Frame(scan_paths_frame)
        scan_paths_buttons.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        
        ttk.Button(scan_paths_buttons, text="Add", command=self.add_scan_path).pack(fill=tk.X, pady=1)
        ttk.Button(scan_paths_buttons, text="Remove", command=self.remove_scan_path).pack(fill=tk.X, pady=1)
        
        # Exclude paths
        ttk.Label(path_frame, text="Exclude Paths:").pack(anchor=tk.W, pady=(10, 0))
        
        exclude_paths_frame = ttk.Frame(path_frame)
        exclude_paths_frame.pack(fill=tk.X, pady=5)
        
        self.exclude_paths_listbox = tk.Listbox(exclude_paths_frame, height=4)
        self.exclude_paths_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        exclude_paths_buttons = ttk.Frame(exclude_paths_frame)
        exclude_paths_buttons.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        
        ttk.Button(exclude_paths_buttons, text="Add", command=self.add_exclude_path).pack(fill=tk.X, pady=1)
        ttk.Button(exclude_paths_buttons, text="Remove", command=self.remove_exclude_path).pack(fill=tk.X, pady=1)
        
        # Save/Reset buttons
        buttons_frame = ttk.Frame(scrollable_frame)
        buttons_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(buttons_frame, text="Save Configuration", command=self.save_config).pack(side=tk.LEFT)
        ttk.Button(buttons_frame, text="Reset to Defaults", command=self.reset_config).pack(side=tk.LEFT, padx=(10, 0))
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_log_tab(self):
        """Create log tab"""
        log_frame = ttk.Frame(self.notebook)
        self.notebook.add(log_frame, text="Logs")
        
        # Toolbar
        toolbar_frame = ttk.Frame(log_frame)
        toolbar_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(toolbar_frame, text="Refresh", command=self.refresh_logs).pack(side=tk.LEFT)
        ttk.Button(toolbar_frame, text="Clear", command=self.clear_logs).pack(side=tk.LEFT, padx=(10, 0))
        
        # Log text
        log_text_frame = ttk.Frame(log_frame)
        log_text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        self.log_text = tk.Text(log_text_frame, wrap=tk.WORD, state=tk.DISABLED)
        log_scrollbar = ttk.Scrollbar(log_text_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def load_config(self):
        """Load configuration into GUI"""
        config = self.config_manager.get_config()
        
        self.frequency_var.set(config.get('scan_frequency', 'daily'))
        self.scan_time_var.set(config.get('scan_time', '02:00'))
        self.age_threshold_var.set(config.get('age_threshold_days', 30))
        self.auto_cleanup_var.set(config.get('auto_cleanup', False))
        self.prompt_cleanup_var.set(config.get('prompt_before_cleanup', True))
        
        # Load paths
        self.scan_paths_listbox.delete(0, tk.END)
        for path in config.get('scan_paths', []):
            self.scan_paths_listbox.insert(tk.END, path)
        
        self.exclude_paths_listbox.delete(0, tk.END)
        for path in config.get('exclude_paths', []):
            self.exclude_paths_listbox.insert(tk.END, path)
        
        # Update dashboard
        self.update_dashboard()
    
    def save_config(self):
        """Save configuration from GUI"""
        config_updates = {
            'scan_frequency': self.frequency_var.get(),
            'scan_time': self.scan_time_var.get(),
            'age_threshold_days': self.age_threshold_var.get(),
            'auto_cleanup': self.auto_cleanup_var.get(),
            'prompt_before_cleanup': self.prompt_cleanup_var.get(),
            'scan_paths': list(self.scan_paths_listbox.get(0, tk.END)),
            'exclude_paths': list(self.exclude_paths_listbox.get(0, tk.END))
        }
        
        # Validate configuration
        errors = self.config_manager.validate_config()
        if errors:
            messagebox.showerror("Configuration Error", "\n".join(errors))
            return
        
        self.config_manager.update_config(config_updates)
        messagebox.showinfo("Success", "Configuration saved successfully!")
        
        # Update scheduler
        self.scheduler._setup_schedule()
    
    def reset_config(self):
        """Reset configuration to defaults"""
        if messagebox.askyesno("Confirm Reset", "Reset all settings to defaults?"):
            self.config_manager.reset_to_defaults()
            self.load_config()
            messagebox.showinfo("Success", "Configuration reset to defaults!")
    
    def add_scan_path(self):
        """Add scan path"""
        path = filedialog.askdirectory(title="Select directory to scan")
        if path:
            self.scan_paths_listbox.insert(tk.END, path)
    
    def remove_scan_path(self):
        """Remove selected scan path"""
        selection = self.scan_paths_listbox.curselection()
        if selection:
            self.scan_paths_listbox.delete(selection[0])
    
    def add_exclude_path(self):
        """Add exclude path"""
        path = filedialog.askdirectory(title="Select directory to exclude")
        if path:
            self.exclude_paths_listbox.insert(tk.END, path)
    
    def remove_exclude_path(self):
        """Remove selected exclude path"""
        selection = self.exclude_paths_listbox.curselection()
        if selection:
            self.exclude_paths_listbox.delete(selection[0])
    
    def start_scan(self):
        """Start scan in background thread"""
        self.scan_button.config(state=tk.DISABLED)
        self.cleanup_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.progress_label.config(text="Starting scan...")
        
        # Set progress callback
        def progress_callback(progress, current_path):
            self.root.after(0, self.update_progress, progress, current_path)
        
        self.scheduler.scanner.set_progress_callback(progress_callback)
        
        # Start scan in background
        def scan_thread():
            try:
                self.scheduler.perform_scan()
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Scan Error", str(e)))
            finally:
                self.root.after(0, self.scan_complete)
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def update_progress(self, progress, current_path):
        """Update progress bar"""
        self.progress_var.set(progress)
        # Truncate long paths for display
        display_path = current_path
        if len(display_path) > 60:
            display_path = "..." + display_path[-57:]
        self.progress_label.config(text=f"Scanning: {display_path}")
    
    def scan_complete(self):
        """Handle scan completion"""
        self.scan_button.config(state=tk.NORMAL)
        self.cleanup_button.config(state=tk.NORMAL)
        self.progress_var.set(100)
        self.progress_label.config(text="Scan completed")
        
        # Update dashboard and results
        self.update_dashboard()
        self.refresh_scan_results()
    
    def on_scan_complete(self, results: List[NodeProject]):
        """Callback for when scan completes"""
        self.root.after(0, self.scan_complete)
    
    def update_dashboard(self):
        """Update dashboard with current data"""
        summary = self.scheduler.get_scan_summary()
        
        self.total_projects_label.config(text=f"Total projects: {summary['total_projects']}")
        self.projects_with_modules_label.config(text=f"Projects with node_modules: {summary['projects_with_node_modules']}")
        self.total_size_label.config(text=f"Total size: {self._format_size(summary['total_size'])}")
        self.old_projects_label.config(text=f"Old projects: {summary['old_projects']}")
        
        if summary['last_scan']:
            self.last_scan_label.config(text=f"Last scan: {summary['last_scan'].strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            self.last_scan_label.config(text="Last scan: Never")
    
    def refresh_scan_results(self):
        """Refresh scan results display"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add projects
        config = self.config_manager.get_config()
        age_threshold = config.get('age_threshold_days', 30)
        
        for project in self.scheduler.scan_results:
            if project.has_node_modules:
                # Calculate age in days
                age_days = (datetime.now() - project.last_modified).days if project.last_modified else 0
                
                # Determine if old
                is_old = project.is_old(age_threshold)
                
                # Insert into tree
                item_id = self.tree.insert('', tk.END, 
                                         text=project.project_name,
                                         values=(project.path, 
                                               project.get_size_human_readable(),
                                               project.last_modified.strftime('%Y-%m-%d %H:%M') if project.last_modified else 'Unknown',
                                               str(age_days)),
                                         tags=('old' if is_old else 'normal',))
        
        # Configure tags
        self.tree.tag_configure('old', background='#ffcccc')
        self.tree.tag_configure('normal', background='white')
    
    def select_all_old(self):
        """Select all old projects in the tree"""
        config = self.config_manager.get_config()
        age_threshold = config.get('age_threshold_days', 30)
        
        self.tree.selection_set()  # Clear selection
        
        for item in self.tree.get_children():
            tags = self.tree.item(item, 'tags')
            if 'old' in tags:
                self.tree.selection_add(item)
    
    def delete_selected(self):
        """Delete selected projects"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select projects to delete.")
            return
        
        # Get selected projects
        selected_projects = []
        for item in selection:
            project_name = self.tree.item(item, 'text')
            project_path = self.tree.item(item, 'values')[0]
            
            # Find matching project
            for project in self.scheduler.scan_results:
                if project.project_name == project_name and project.path == project_path:
                    selected_projects.append(project)
                    break
        
        if not selected_projects:
            return
        
        # Confirm deletion
        total_size = sum(p.node_modules_size for p in selected_projects)
        message = (f"Delete node_modules from {len(selected_projects)} project(s)?\n"
                  f"Total size to be freed: {self._format_size(total_size)}")
        
        if not messagebox.askyesno("Confirm Deletion", message):
            return
        
        # Perform deletion
        results = self.scheduler.cleanup_projects(selected_projects)
        
        # Show results
        success_count = len(results['success'])
        failed_count = len(results['failed'])
        
        message = f"Cleanup completed!\n"
        message += f"Successfully cleaned: {success_count} projects\n"
        message += f"Failed: {failed_count} projects\n"
        message += f"Total size freed: {self._format_size(results['total_size_cleaned'])}"
        
        if results['failed']:
            message += f"\n\nFailed projects:\n"
            for failure in results['failed'][:5]:  # Show first 5 failures
                message += f"- {failure['project']}: {failure['error']}\n"
            if len(results['failed']) > 5:
                message += f"... and {len(results['failed']) - 5} more"
        
        messagebox.showinfo("Cleanup Results", message)
        
        # Refresh display
        self.update_dashboard()
        self.refresh_scan_results()
    
    def cleanup_old_projects(self):
        """Cleanup old projects"""
        config = self.config_manager.get_config()
        age_threshold = config.get('age_threshold_days', 30)
        
        old_projects = self.scheduler.get_old_projects(age_threshold)
        
        if not old_projects:
            messagebox.showinfo("No Old Projects", "No old projects found to clean up.")
            return
        
        total_size = sum(p.node_modules_size for p in old_projects)
        
        if config.get('prompt_before_cleanup', True):
            message = (f"Found {len(old_projects)} old project(s) to clean up.\n"
                      f"Total size to be freed: {self._format_size(total_size)}\n\n"
                      f"Proceed with cleanup?")
            
            if not messagebox.askyesno("Confirm Cleanup", message):
                return
        
        # Perform cleanup
        results = self.scheduler.cleanup_projects(old_projects)
        
        # Show results
        success_count = len(results['success'])
        failed_count = len(results['failed'])
        
        message = f"Cleanup completed!\n"
        message += f"Successfully cleaned: {success_count} projects\n"
        message += f"Failed: {failed_count} projects\n"
        message += f"Total size freed: {self._format_size(results['total_size_cleaned'])}"
        
        messagebox.showinfo("Cleanup Results", message)
        
        # Refresh display
        self.update_dashboard()
        self.refresh_scan_results()
    
    def refresh_logs(self):
        """Refresh log display"""
        logs = self.logger.get_recent_logs(100)
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        
        for log_entry in logs:
            self.log_text.insert(tk.END, log_entry + "\n")
        
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)
    
    def clear_logs(self):
        """Clear log display"""
        if messagebox.askyesno("Confirm Clear", "Clear all logs?"):
            self.logger.clear_logs()
            self.refresh_logs()
    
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
    
    def show(self):
        """Show the main window"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def hide(self):
        """Hide the main window"""
        self.root.withdraw()
    
    def show_scan_results(self):
        """Show scan results tab"""
        self.show()
        self.notebook.select(1)  # Select scan results tab
    
    def on_closing(self):
        """Handle window closing"""
        config = self.config_manager.get_config()
        if config.get('minimize_to_tray', True):
            self.hide()
        else:
            self.quit_application()
    
    def quit_application(self):
        """Quit the application completely"""
        if messagebox.askyesno("Quit", "Are you sure you want to quit?"):
            self.scheduler.stop()
            self.root.quit()
            self.root.destroy()
