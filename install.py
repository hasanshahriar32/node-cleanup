#!/usr/bin/env python3
"""
Node.js Cleanup Manager Installation Script
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(command, check=True):
    """Run shell command and handle errors"""
    try:
        result = subprocess.run(command, shell=True, check=check, 
                               capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.CalledProcessError as e:
        return False, e.stdout, e.stderr


def install_package():
    """Install the package in development mode"""
    print("🔧 Installing Node.js Cleanup Manager...")
    
    # Try different installation methods
    methods = [
        ("pip install -e .", "development mode"),
        ("pip install .", "regular install"),
        ("python setup.py develop", "setup.py develop")
    ]
    
    for command, description in methods:
        print(f"\n🔄 Trying {description}: {command}")
        success, stdout, stderr = run_command(command, check=False)
        
        if success:
            print("✅ Installation successful!")
            print("\n📋 Available commands:")
            print("   • node-cleanup scan              - Scan for Node.js projects")
            print("   • node-cleanup clean             - Clean old projects")
            print("   • node-cleanup config show       - Show configuration")
            print("   • node-cleanup config set <key> <value> - Set configuration")
            print("   • node-cleanup gui               - Start GUI application")
            print("   • node-cleanup daemon            - Start background daemon")
            print("   • node-cleanup-gui               - Start GUI directly")
            
            print("\n🔍 Example usage:")
            print("   node-cleanup scan ~/projects    - Scan specific directory")
            print("   node-cleanup clean --age 60     - Clean projects older than 60 days")
            print("   node-cleanup config set age_threshold_days 45")
            
            return True
        else:
            print(f"⚠️  {description} failed: {stderr.strip()}")
    
    print("\n❌ All installation methods failed")
    print("\n🛠️  Manual installation:")
    print("   1. Install dependencies: pip install schedule psutil pystray pillow")
    print("   2. Run directly: python -m node_cleanup.cli --help")
    return False


def create_desktop_shortcut():
    """Create desktop shortcut (optional)"""
    try:
        if sys.platform == 'win32':
            # Windows shortcut creation would go here
            pass
        elif sys.platform == 'darwin':
            # macOS shortcut creation would go here
            pass
        else:
            # Linux desktop entry
            desktop_file = Path.home() / '.local/share/applications/node-cleanup.desktop'
            desktop_file.parent.mkdir(parents=True, exist_ok=True)
            
            desktop_content = f"""[Desktop Entry]
Name=Node.js Cleanup Manager
Comment=Manage and cleanup old node_modules folders
Exec=node-cleanup-gui
Icon=folder-clean
Terminal=false
Type=Application
Categories=Development;Utility;
"""
            desktop_file.write_text(desktop_content)
            print("✅ Desktop shortcut created")
            
    except Exception as e:
        print(f"⚠️  Could not create desktop shortcut: {e}")


def main():
    """Main installation function"""
    print("🚀 Node.js Cleanup Manager Installer")
    print("=" * 40)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version} detected")
    
    # Install the package
    if install_package():
        # Ask about desktop shortcut
        if input("\n🖥️  Create desktop shortcut? (y/N): ").lower() == 'y':
            create_desktop_shortcut()
        
        print("\n🎉 Installation complete!")
        print("   Run 'node-cleanup --help' to get started")
    else:
        print("\n❌ Installation failed")
        sys.exit(1)


if __name__ == '__main__':
    main()