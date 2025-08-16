#!/usr/bin/env python3
"""
Test the installation and package functionality
"""

import subprocess
import sys
import importlib


def test_import():
    """Test package import"""
    try:
        import node_cleanup
        print("✅ Package imports successfully")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False


def test_cli():
    """Test CLI functionality"""
    try:
        result = subprocess.run([
            sys.executable, "-m", "node_cleanup.cli", "--help"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ CLI working correctly")
            return True
        else:
            print(f"❌ CLI failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ CLI test error: {e}")
        return False


def test_config():
    """Test configuration system"""
    try:
        result = subprocess.run([
            sys.executable, "-m", "node_cleanup.cli", "config", "show"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and "Configuration:" in result.stdout:
            print("✅ Configuration system working")
            return True
        else:
            print(f"❌ Config test failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Config test error: {e}")
        return False


def main():
    """Run all tests"""
    print("🧪 Testing Node.js Cleanup Manager")
    print("=" * 40)
    
    tests = [
        ("Import Test", test_import),
        ("CLI Test", test_cli),
        ("Config Test", test_config),
    ]
    
    passed = 0
    for name, test_func in tests:
        print(f"\n📋 {name}:")
        if test_func():
            passed += 1
    
    print(f"\n📊 Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("\n🎉 All tests passed! Package is working correctly.")
        print("\n💡 Alternative installation methods:")
        print("   1. python quick_install.py")
        print("   2. Run directly: python -m node_cleanup.cli --help")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")


if __name__ == '__main__':
    main()