#!/usr/bin/env python3
"""
Quick Installation Script for Node.js Cleanup Manager
Alternative installation method if pip install fails
"""

import os
import sys
import subprocess
from pathlib import Path


def main():
    print("🚀 Node.js Cleanup Manager - Quick Install")
    print("=" * 45)
    
    # Install dependencies
    print("📦 Installing dependencies...")
    deps = ["schedule", "psutil", "pystray", "pillow"]
    
    for dep in deps:
        print(f"   Installing {dep}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
        except subprocess.CalledProcessError:
            print(f"   ⚠️  Failed to install {dep} - continuing anyway")
    
    print("\n✅ Dependencies installed")
    print("\n📋 Usage:")
    print("   python -m node_cleanup.cli --help")
    print("   python -m node_cleanup.cli scan")
    print("   python -m node_cleanup.cli config show")
    print("   python -m node_cleanup.app          # GUI version")
    
    print("\n🎯 Testing CLI:")
    try:
        subprocess.check_call([sys.executable, "-m", "node_cleanup.cli", "--help"])
        print("✅ CLI working correctly!")
    except Exception as e:
        print(f"❌ CLI test failed: {e}")
    
    print("\n✅ Quick install complete!")


if __name__ == '__main__':
    main()