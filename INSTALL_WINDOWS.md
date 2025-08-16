# Windows Installation Guide

## Solution for Installation Error

If you encounter the classifier error when running `pip install -e .`, here are the solutions:

### Option 1: Use Alternative Installation (Recommended)

```powershell
# Install dependencies first
pip install schedule psutil pystray pillow

# Run directly without installation
python -m node_cleanup.cli --help
python -m node_cleanup.cli scan
python -m node_cleanup.app    # GUI version
```

### Option 2: Use Quick Install Script

```powershell
python quick_install.py
```

### Option 3: Manual Setup

1. Install dependencies:
   ```powershell
   pip install schedule psutil pystray pillow
   ```

2. Add to your Python path or create batch files:
   ```batch
   @echo off
   python -m node_cleanup.cli %*
   ```
   Save as `node-cleanup.bat` in your PATH.

## Usage After Installation

```powershell
# Scan for Node.js projects
python -m node_cleanup.cli scan

# Clean old projects (30+ days)
python -m node_cleanup.cli clean

# Configure settings
python -m node_cleanup.cli config show
python -m node_cleanup.cli config set age_threshold_days 45

# Start GUI
python -m node_cleanup.app
```

## Troubleshooting

- **Error with classifiers**: The PyPI classifier database may be outdated. Use Option 1 instead.
- **Hatchling errors**: Use setuptools build system (already configured).
- **Permission errors**: Run PowerShell as Administrator if needed.

## Features

✅ CLI interface for scanning and cleaning  
✅ GUI with system tray integration  
✅ Configurable thresholds and scheduling  
✅ Cross-platform support  
✅ Safe dry-run mode