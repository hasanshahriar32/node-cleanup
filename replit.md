# Overview

This is a Node.js Project Cleanup Manager - a desktop application built with Python and Tkinter that helps developers automatically manage and clean up old `node_modules` folders. The application runs as a background service with system tray integration, providing scheduled scanning of the filesystem to identify Node.js projects and their associated dependency folders. It offers both automated and manual cleanup capabilities with configurable thresholds for project age and cleanup frequency.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Application Structure
The application follows a modular architecture with clear separation of concerns:

- **Main Application (`main.py`)**: Entry point that orchestrates all components and manages application lifecycle
- **GUI Layer (`gui.py`)**: Tkinter-based graphical interface with tabbed layout for configuration and monitoring
- **Background Services**: Scheduler and system tray integration for unattended operation
- **Core Logic**: Scanner for filesystem analysis and project detection
- **Support Systems**: Configuration management and logging

## Configuration Management
Uses JSON-based configuration files stored in platform-appropriate locations:
- Windows: `%APPDATA%/NodeCleanup/config.json`
- Other platforms: `~/.nodeCleanup/config.json`

Configuration includes scan frequency, age thresholds, path exclusions, and automation settings with sensible defaults for immediate usability.

## Scanning Engine
Implements recursive filesystem scanning with:
- Configurable depth limits to prevent excessive traversal
- Pattern-based exclusion of system directories
- Node.js project detection via `package.json` presence
- Size calculation and modification time analysis for cleanup decisions

## Background Processing
Utilizes Python's `schedule` library for periodic operations with:
- Configurable scan frequencies (hourly, daily, weekly, monthly)
- Non-blocking execution via threading
- Callback system for GUI updates

## User Interface Design
Multi-layered interface approach:
- **System Tray**: Minimal interface for background operation
- **Main GUI**: Full-featured configuration and monitoring interface
- **Modal Dialogs**: Confirmation prompts for destructive operations

The design prioritizes user control with explicit confirmation requirements for cleanup operations.

## Cross-Platform Compatibility
Handles platform differences through:
- Conditional path construction for configuration storage
- Platform-specific system integration (Windows vs. Unix-like systems)
- Graceful degradation when optional dependencies are unavailable

# Installation & Usage

## Installation Options

### 1. Direct Installation (Recommended)
```bash
# Install from source
pip install -e .

# Or run the installer
python install.py
```

### 2. Development Setup
```bash
# Install dependencies only
pip install schedule psutil pystray pillow

# Run directly
python -m node_cleanup.cli --help
```

## Command Line Usage

### Basic Commands
```bash
# Scan for Node.js projects
node-cleanup scan                    # Scan entire system  
node-cleanup scan ~/projects        # Scan specific directory

# Clean old projects
node-cleanup clean                   # Clean projects >30 days old
node-cleanup clean --age 60          # Clean projects >60 days old
node-cleanup clean --dry-run         # Preview what would be deleted

# Configuration
node-cleanup config show            # Show current settings
node-cleanup config set age_threshold_days 45
node-cleanup config set auto_cleanup true

# GUI & Daemon
node-cleanup gui                     # Start GUI application
node-cleanup daemon                  # Run as background service
node-cleanup-gui                     # Direct GUI launcher
```

### Configuration Options
- `scan_frequency`: hourly, daily, weekly, monthly
- `age_threshold_days`: Days to consider a project old
- `auto_cleanup`: Enable automatic cleanup
- `scan_paths`: Specific directories to scan
- `exclude_paths`: Directories to skip

## Package Structure
```
node_cleanup/
├── __init__.py           # Package initialization
├── cli.py               # Command line interface
├── app.py               # GUI application entry
└── core/                # Core modules
    ├── config_manager.py # Configuration handling
    ├── scanner.py       # Filesystem scanning
    ├── scheduler.py     # Background tasks
    ├── gui.py          # Tkinter interface
    ├── system_tray.py  # System tray integration
    ├── logger.py       # Logging system
    └── utils.py        # Utility functions
```

# External Dependencies

## Required Python Packages
- **schedule**: Task scheduling for automated scans
- **psutil**: System information and process management
- **pystray**: System tray integration
- **pillow**: Image processing for tray icons

## Built-in Dependencies
- **tkinter**: GUI framework (built into Python)
- **threading**: Background operation support
- **pathlib/os**: Filesystem operations
- **json**: Configuration file handling
- **datetime**: Time-based operations

The package is designed for easy distribution and installation via pip, with proper entry points for both CLI and GUI usage.