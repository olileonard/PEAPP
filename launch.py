#!/usr/bin/env python3
"""
Simple launcher script for BTEC Sport Revision App
Handles setup checks and launches the application
"""

import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✓ Python version: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required = ['kivy', 'anthropic', 'sqlite3']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✓ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} not installed")
    
    if missing:
        print("\n⚠️  Missing dependencies detected!")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True

def check_api_key():
    """Check if Anthropic API key is configured"""
    api_key = os.getenv('ANTHROPIC_API_KEY')
    
    if api_key:
        print("✓ Anthropic API key configured")
        return True
    else:
        print("⚠️  Anthropic API key not found")
        print("   Set ANTHROPIC_API_KEY environment variable")
        print("   Or create .env file with your key")
        print("   App will run in offline mode with cached questions")
        return False

def check_database():
    """Check if database exists"""
    if os.path.exists('btec_revision.db'):
        print("✓ Database found")
        return True
    else:
        print("ℹ️  Database will be created on first launch")
        return True

def launch_app():
    """Launch the main application"""
    print("\n🚀 Launching BTEC Sport Revision App...")
    print("-" * 50)
    
    try:
        from btec_revision_app import BTECRevisionApp
        app = BTECRevisionApp()
        app.run()
    except Exception as e:
        print(f"\n❌ Error launching app: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure all dependencies are installed")
        print("2. Check Python version (3.8+ required)")
        print("3. Try: pip install -r requirements.txt --upgrade")
        return False
    
    return True

def main():
    """Main launcher function"""
    print("=" * 50)
    print("BTEC SPORT UNIT 1 REVISION APP")
    print("=" * 50)
    print("\nPerforming startup checks...\n")
    
    # Run all checks
    checks = [
        check_python_version(),
        check_dependencies(),
        check_api_key(),
        check_database(),
    ]
    
    print("\n" + "=" * 50)
    
    if all(checks[:2]):  # Python and dependencies are critical
        launch_app()
    else:
        print("\n❌ Cannot start app - critical requirements not met")
        print("Please install missing dependencies and try again")
        sys.exit(1)

if __name__ == '__main__':
    main()
