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

# External Dependencies

## Required Python Packages
- **tkinter**: Built-in GUI framework for the main interface
- **schedule**: Task scheduling for automated scans
- **threading**: Background operation support
- **pathlib/os**: Filesystem operations and path manipulation
- **json**: Configuration file handling
- **datetime**: Time-based operations and age calculations

## Optional Dependencies
- **pystray**: System tray integration (gracefully degrades if unavailable)
- **PIL (Pillow)**: Icon creation for system tray
- **psutil**: System information gathering for enhanced monitoring

## System Integration
- **File System**: Direct filesystem scanning and manipulation
- **Operating System**: Platform-specific directory conventions and system tray integration
- **Process Management**: Background thread coordination and application lifecycle management

The application is designed to work with minimal dependencies, with optional features that enhance functionality when available but don't break core operations when missing.