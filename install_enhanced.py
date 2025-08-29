"""
Quick Installation Script for Enhanced Kolam System
==================================================

This script installs additional dependencies for the enhanced version.
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False

def main():
    """Install enhanced dependencies."""
    print("🚀 Installing Enhanced Kolam System Dependencies")
    print("=" * 60)
    
    # Additional packages for enhanced version
    enhanced_packages = [
        "scikit-learn>=1.0.0",
        "fastapi>=0.68.0", 
        "uvicorn>=0.15.0",
        "pydantic>=1.8.0",
        "python-multipart>=0.0.5",
        "joblib>=1.0.0"
    ]
    
    success_count = 0
    total_count = len(enhanced_packages)
    
    for package in enhanced_packages:
        if install_package(package):
            success_count += 1
        print()
    
    print("=" * 60)
    print(f"Installation Summary: {success_count}/{total_count} packages installed successfully")
    
    if success_count == total_count:
        print("🎉 All dependencies installed successfully!")
        print("\nNext steps:")
        print("1. Run: python enhanced_kolam.py")
        print("2. Start API: python api_server.py")
        print("3. Visit: http://localhost:8000/docs")
    else:
        print("⚠️  Some packages failed to install. Please check the errors above.")
        print("\nAlternatively, run: pip install -r requirements.txt")

if __name__ == "__main__":
    main()
