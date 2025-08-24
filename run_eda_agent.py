#!/usr/bin/env python3
"""
EDA Agent - Robust Data Analysis Application
Run script for the Streamlit application
"""

import subprocess
import sys
import os
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    
    required_packages = [
        'streamlit', 'pandas', 'plotly', 'boto3', 
        'sqlalchemy', 'openpyxl', 'pyarrow'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"Missing required packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -r requirements.txt")
        return False
    
    return True

def setup_directories():
    """Create necessary directories"""
    
    directories = ['uploads', 'temp', 'exports', 'data']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    
    print("✅ Directories created successfully")

def run_app():
    """Run the Streamlit application"""
    
    print("🚀 Starting EDA Agent...")
    print("📊 Robust Data Analysis Application")
    print("-" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Setup directories
    setup_directories()
    
    # Run Streamlit app
    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 
            'eda_agent_app.py',
            '--server.port=8501',
            '--server.address=0.0.0.0',
            '--theme.base=light'
        ], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running application: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
        sys.exit(0)

if __name__ == "__main__":
    run_app()
