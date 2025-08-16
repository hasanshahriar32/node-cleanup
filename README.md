# Node.js Cleanup Manager

🧹 **Automatically manage and clean up old `node_modules` folders to free up disk space**

A powerful desktop application and command-line tool that helps developers identify and clean up old Node.js projects by removing unused `node_modules` directories. Features both GUI and CLI interfaces with configurable automation.

## ✨ Features

- 🔍 **Smart Scanning**: Recursively scan directories for Node.js projects
- 🗂️ **Project Detection**: Automatically identifies projects via `package.json`
- 📊 **Size Analysis**: Calculate and display `node_modules` folder sizes
- ⏰ **Age-based Cleanup**: Clean projects based on last modification date
- 🤖 **Scheduled Automation**: Background scanning with configurable frequency
- 🖥️ **Dual Interface**: Both GUI and command-line interfaces
- 🔧 **System Tray**: Run in background with system tray integration
- ⚙️ **Configurable**: Customizable thresholds, paths, and schedules
- 🔒 **Safe Operations**: Dry-run mode and confirmation prompts

## 📦 Installation

### Option 1: Direct Usage (Recommended)
```bash
# Install dependencies
pip install schedule psutil pystray pillow

# Use directly without installation
python -m node_cleanup.cli --help
```

### Option 2: Package Installation
```bash
# Clone or download the project
git clone https://github.com/hasanshahriar32/node-cleanup.git
cd node-cleanup

# Install as package
pip install -e .
```

### Option 3: Quick Install Script
```bash
python quick_install.py
```

## 🚀 Quick Start

### Command Line Interface

```bash
# Scan for Node.js projects
python -m node_cleanup.cli scan

# Scan specific directory
python -m node_cleanup.cli scan ~/projects

# Clean old projects (30+ days by default)
python -m node_cleanup.cli clean

# Clean with custom age threshold
python -m node_cleanup.cli clean --age 60

# Preview cleanup without deleting (dry-run)
python -m node_cleanup.cli clean --dry-run

# Show current configuration
python -m node_cleanup.cli config show
```

### Graphical User Interface

```bash
# Start GUI application
python -m node_cleanup.app
```

The GUI provides:
- Visual project scanning and results
- Interactive cleanup with confirmation dialogs
- Configuration management interface
- System tray integration for background operation
- Real-time scanning progress

## 📋 Command Reference

### Scanning Commands

```bash
# System-wide scan
python -m node_cleanup.cli scan

# Scan specific paths
python -m node_cleanup.cli scan /path/to/projects ~/workspace

# Exclude specific directories
python -m node_cleanup.cli scan --exclude node_modules --exclude .git
```

### Cleanup Commands

```bash
# Clean projects older than 30 days (default)
python -m node_cleanup.cli clean

# Custom age threshold (in days)
python -m node_cleanup.cli clean --age 45

# Dry run - show what would be deleted
python -m node_cleanup.cli clean --dry-run

# Clean specific paths only
python -m node_cleanup.cli clean ~/old-projects
```

### Configuration Commands

```bash
# View current settings
python -m node_cleanup.cli config show

# Set configuration values
python -m node_cleanup.cli config set age_threshold_days 45
python -m node_cleanup.cli config set auto_cleanup true
python -m node_cleanup.cli config set scan_frequency weekly

# Configure scan paths (comma-separated)
python -m node_cleanup.cli config set scan_paths "/home/user/projects,/workspace"

# Configure exclusions
python -m node_cleanup.cli config set exclude_paths "Windows,Program Files"
```

### Application Modes

```bash
# Start GUI with system tray
python -m node_cleanup.app

# Start as background daemon (CLI only)
python -m node_cleanup.cli daemon

# Start GUI directly (if installed as package)
node-cleanup-gui
```

## ⚙️ Configuration Options

| Setting | Description | Default | Options |
|---------|-------------|---------|---------|
| `scan_frequency` | How often to scan automatically | `daily` | `hourly`, `daily`, `weekly`, `monthly` |
| `scan_time` | Time for daily scans (24h format) | `02:00` | `HH:MM` |
| `age_threshold_days` | Days to consider project old | `30` | Any positive number |
| `auto_cleanup` | Automatically delete old projects | `false` | `true`, `false` |
| `scan_paths` | Specific directories to scan | `[]` | List of paths |
| `exclude_paths` | Directories to skip | System dirs | List of paths |
| `notifications_enabled` | Show system notifications | `true` | `true`, `false` |

### Configuration File Location

- **Windows**: `%APPDATA%\NodeCleanup\config.json`
- **macOS/Linux**: `~/.nodeCleanup/config.json`

## 💡 Usage Examples

### Find Large Projects
```bash
# Scan and identify projects with large node_modules
python -m node_cleanup.cli scan ~/workspace
```
Output:
```
🔍 Scanning for Node.js projects...
📁 Found 5 Node.js projects:

📦 my-react-app                ~/workspace/my-react-app              (245.8 MB)
📦 backend-api                 ~/workspace/backend-api               (156.2 MB)
📋 small-utility              ~/workspace/small-utility             
📦 old-project                ~/workspace/old-project               (198.4 MB)
📋 experiment                 ~/workspace/experiment                

📊 Summary:
   • Total projects: 5
   • With node_modules: 3
   • Total size: 600.4 MB
```

### Clean Up Old Projects
```bash
# Preview cleanup for projects older than 60 days
python -m node_cleanup.cli clean --age 60 --dry-run
```
Output:
```
🧹 Finding projects older than 60 days...
📋 Found 2 old projects:
   📦 old-project                198.4 MB         ~/workspace/old-project
   📦 abandoned-app              89.1 MB          ~/workspace/abandoned-app

💾 Total space to be freed: 287.5 MB
🔍 Dry run - no files were deleted
```

### Configure for Team Use
```bash
# Set up for development team with shared workspace
python -m node_cleanup.cli config set scan_paths "/workspace,/projects"
python -m node_cleanup.cli config set age_threshold_days 14
python -m node_cleanup.cli config set scan_frequency daily
python -m node_cleanup.cli config set auto_cleanup false
```

## 🖥️ GUI Features

The graphical interface provides:

- **Dashboard Tab**: Overview of scanned projects and statistics
- **Scan Tab**: Interactive scanning with progress indicators
- **Config Tab**: Visual configuration management
- **Results Tab**: Detailed project listings with cleanup options
- **System Tray**: Background operation with context menu

### System Tray Menu
- **Show**: Open main window
- **Scan Now**: Trigger immediate scan
- **Scan Results**: View last scan results
- **Quit**: Exit application

## 🛠️ Troubleshooting

### Windows Installation Issues
If you encounter classifier or build errors:
```powershell
# Use direct method instead
pip install schedule psutil pystray pillow
python -m node_cleanup.cli --help
```

### Permission Errors
```bash
# On Unix systems, you might need to adjust permissions
sudo chown -R $USER:$USER ~/.nodeCleanup/
```

### GUI Dependencies
If the GUI doesn't start:
```bash
# Install GUI dependencies
pip install pillow pystray

# Test GUI imports
python -c "import tkinter; import pystray; print('GUI dependencies OK')"
```

### System Tray Issues
On Linux, install system tray dependencies:
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# The app gracefully degrades without system tray support
```

## 📁 Project Structure

```
node_cleanup/
├── __init__.py           # Package initialization
├── cli.py               # Command line interface
├── app.py               # GUI application launcher
└── core/                # Core functionality
    ├── config_manager.py # Configuration handling
    ├── scanner.py       # Project scanning logic
    ├── scheduler.py     # Background task scheduling
    ├── gui.py          # GUI implementation
    ├── system_tray.py  # System tray integration
    ├── logger.py       # Logging system
    └── utils.py        # Utility functions
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📜 License

MIT License - see LICENSE file for details

## 🆘 Support

- **Issues**: Report bugs or request features on GitHub
- **Discussions**: Ask questions in GitHub Discussions
- **Documentation**: Check the wiki for detailed guides

## 🏷️ Version History

- **v1.0.0**: Initial release with CLI and GUI interfaces
- **v1.0.1**: Added Windows compatibility fixes
- **v1.0.2**: Enhanced configuration system

---

**Happy cleaning!** 🧹✨