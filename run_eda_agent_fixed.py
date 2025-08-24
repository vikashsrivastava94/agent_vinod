#!/usr/bin/env python3
"""
Startup script for the fixed EDA Agent Streamlit app
"""

import subprocess
import sys
import os
import signal
import time

def check_requirements():
    """Check if all required packages are installed"""
    required_packages = [
        'streamlit',
        'pandas',
        'plotly',
        'boto3',
        'langchain-aws'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nInstall them with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    return True

def run_app():
    """Run the EDA Agent app"""
    print("🔍 EDA Agent - Fixed Version")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        return 1
    
    # Change to app directory
    app_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(app_dir)
    
    print("✅ All requirements satisfied")
    print("🚀 Starting EDA Agent...")
    print("\n📝 Fixes applied in this version:")
    print("   ✅ Fixed session state modification error")
    print("   ✅ Added vertical dividers between sections")
    print("   ✅ Made all sections properly scrollable")
    print("   ✅ Improved UI layout and styling")
    print("   ✅ Enhanced welcome screen")
    print("\n🌐 App will be available at: http://localhost:8521")
    print("🛑 Press Ctrl+C to stop the app")
    print("-" * 40)
    
    try:
        # Run streamlit
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'eda_agent_app.py',
            '--server.port=8521',
            '--server.headless=false',
            '--server.enableCORS=false',
            '--server.enableXsrfProtection=false',
            '--theme.base=light',
            '--theme.primaryColor=#007bff',
            '--theme.backgroundColor=#ffffff',
            '--theme.secondaryBackgroundColor=#f8f9fa'
        ], check=True)
        
    except KeyboardInterrupt:
        print("\n\n🛑 App stopped by user")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error running app: {e}")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(run_app())
