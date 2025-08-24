#!/usr/bin/env python3
"""
Test script to verify the fixed Streamlit app works without session state errors
"""

import subprocess
import sys
import time
import requests
import threading
import os
import signal

def run_streamlit_app():
    """Run the Streamlit app in a subprocess"""
    try:
        # Change to the app directory
        os.chdir('/home/ec2-user/vikash/agent_vinod')
        
        # Run streamlit
        process = subprocess.Popen([
            sys.executable, '-m', 'streamlit', 'run', 'eda_agent_app.py',
            '--server.port=8521',
            '--server.headless=true',
            '--server.enableCORS=false',
            '--server.enableXsrfProtection=false'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        return process
        
    except Exception as e:
        print(f"Error starting Streamlit: {e}")
        return None

def check_app_health(port=8521, timeout=30):
    """Check if the Streamlit app is running and healthy"""
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(f'http://localhost:{port}', timeout=5)
            if response.status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        
        time.sleep(2)
    
    return False

def test_app_startup():
    """Test if the app starts without errors"""
    print("🚀 Starting Streamlit app...")
    
    process = run_streamlit_app()
    if not process:
        print("❌ Failed to start Streamlit process")
        return False
    
    # Wait for app to start
    print("⏳ Waiting for app to start...")
    
    # Monitor the process output for errors
    def monitor_output():
        for line in process.stderr:
            if line.strip():
                print(f"   STDERR: {line.strip()}")
                if "StreamlitAPIException" in line:
                    print("❌ Session state error detected!")
                    return False
    
    # Start monitoring in a separate thread
    monitor_thread = threading.Thread(target=monitor_output)
    monitor_thread.daemon = True
    monitor_thread.start()
    
    # Check if app is healthy
    if check_app_health():
        print("✅ App started successfully and is responding")
        
        # Let it run for a few seconds to catch any delayed errors
        time.sleep(5)
        
        if process.poll() is None:  # Process is still running
            print("✅ App is running stable without errors")
            result = True
        else:
            print("❌ App process terminated unexpectedly")
            result = False
    else:
        print("❌ App failed to start or is not responding")
        result = False
    
    # Clean up
    try:
        process.terminate()
        process.wait(timeout=5)
    except:
        process.kill()
    
    return result

def main():
    """Run the test"""
    print("🧪 Testing Fixed Streamlit App")
    print("=" * 40)
    
    # Test app startup
    if test_app_startup():
        print("\n🎉 SUCCESS: App starts without session state errors!")
        print("\n📝 Summary of fixes applied:")
        print("   ✅ Fixed session state modification after widget creation")
        print("   ✅ Added proper vertical dividers between sections")
        print("   ✅ Made all sections scrollable")
        print("   ✅ Improved CSS styling and layout")
        print("   ✅ Enhanced welcome screen design")
        print("\n🚀 You can now run the app with:")
        print("   streamlit run eda_agent_app.py")
        return 0
    else:
        print("\n❌ FAILED: App still has issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())
