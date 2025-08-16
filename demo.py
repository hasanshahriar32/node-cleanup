#!/usr/bin/env python3
"""
Node.js Cleanup Manager - Demo Script
Shows various CLI commands and installation options
"""

import subprocess
import time


def run_command(cmd):
    """Run command and show output"""
    print(f"\n💻 {cmd}")
    print("─" * 50)
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"Error: {result.stderr}")
    time.sleep(1)


def main():
    print("🚀 Node.js Cleanup Manager - CLI Demo")
    print("=" * 50)
    
    # Show help
    run_command("python -m node_cleanup.cli --help")
    
    # Show current config
    run_command("python -m node_cleanup.cli config show")
    
    # Update configuration
    run_command("python -m node_cleanup.cli config set auto_cleanup true")
    
    # Show updated config
    run_command("python -m node_cleanup.cli config show")
    
    # Scan for projects (this workspace has no Node.js projects)
    run_command("python -m node_cleanup.cli scan")
    
    # Show clean help
    run_command("python -m node_cleanup.cli clean --help")
    
    print("\n🎉 Demo complete!")
    print("\n📦 To install as a system package:")
    print("   pip install -e .")
    print("\n🖥️  Then use anywhere:")
    print("   node-cleanup scan ~/projects")
    print("   node-cleanup clean --age 30")
    print("   node-cleanup-gui")


if __name__ == '__main__':
    main()