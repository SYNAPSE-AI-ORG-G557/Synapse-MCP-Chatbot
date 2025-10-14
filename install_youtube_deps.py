#!/usr/bin/env python3
"""
Installation script for YouTube automation dependencies
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    """Main installation function"""
    print("🚀 YouTube Automation Dependencies Installer")
    print("=" * 50)
    
    # Check if we're in a virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment detected")
    else:
        print("⚠️  Warning: Not in a virtual environment")
        print("Consider creating one with: python -m venv venv")
    
    # Install Python packages
    packages = [
        "playwright",
        "python-dotenv",
        "requests",
        "groq",
        "google-generativeai"
    ]
    
    for package in packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"Failed to install {package}")
            return False
    
    # Install Playwright browsers
    if not run_command("playwright install", "Installing Playwright browsers"):
        print("Failed to install Playwright browsers")
        return False
    
    # Install Playwright system dependencies (for Linux)
    if os.name == 'posix':  # Unix-like system
        if not run_command("playwright install-deps", "Installing Playwright system dependencies"):
            print("Failed to install Playwright system dependencies")
            return False
    
    print("\n🎉 All dependencies installed successfully!")
    print("\n📋 Next steps:")
    print("1. Set up your environment variables in .env file:")
    print("   - GROQ_API_KEY=your_groq_api_key")
    print("   - GEMINI_API_KEY=your_gemini_api_key")
    print("2. Run the test: python simple_youtube_test.py")
    print("3. Start using YouTube automation in your MCP chatbot!")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
