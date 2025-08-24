#!/usr/bin/env python3
"""
Simple startup script for React + FastAPI EDA Agent Demo
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

def check_node_npm():
    """Check if Node.js and npm are installed"""
    try:
        subprocess.run(['node', '--version'], check=True, capture_output=True)
        subprocess.run(['npm', '--version'], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def start_backend():
    """Start the FastAPI backend"""
    print("🚀 Starting FastAPI backend...")
    backend_dir = Path(__file__).parent / 'backend'
    
    return subprocess.Popen([
        sys.executable, '-m', 'uvicorn', 'main_simple:app',
        '--host', '0.0.0.0',
        '--port', '8000',
        '--reload'
    ], cwd=backend_dir)

def start_frontend():
    """Start the React frontend"""
    print("🚀 Starting React frontend...")
    frontend_dir = Path(__file__).parent / 'frontend'
    
    # Check if node_modules exists
    if not (frontend_dir / 'node_modules').exists():
        print("📦 Installing frontend dependencies...")
        subprocess.run(['npm', 'install'], cwd=frontend_dir, check=True)
    
    # Set environment variables
    env = os.environ.copy()
    env['REACT_APP_API_URL'] = 'http://localhost:8000'
    env['PORT'] = '3000'
    
    return subprocess.Popen([
        'npm', 'start'
    ], cwd=frontend_dir, env=env)

def main():
    """Main startup function"""
    print("🔍 EDA Agent - React + FastAPI Demo")
    print("=" * 50)
    
    # Check prerequisites
    if not check_node_npm():
        print("❌ Node.js and npm are required but not found")
        print("Please install Node.js from https://nodejs.org/")
        return 1
    
    print("✅ Node.js and npm found")
    
    # Start services
    backend_process = None
    frontend_process = None
    
    try:
        # Start backend
        backend_process = start_backend()
        time.sleep(3)  # Give backend time to start
        
        # Check if backend started successfully
        if backend_process.poll() is not None:
            print("❌ Backend failed to start")
            return 1
        
        print("✅ Backend started on http://localhost:8000")
        
        # Start frontend
        frontend_process = start_frontend()
        time.sleep(5)  # Give frontend time to start
        
        print("✅ Frontend starting on http://localhost:3000")
        print("\n" + "=" * 50)
        print("🎉 EDA Agent Demo is now running!")
        print("📱 Frontend: http://localhost:3000")
        print("🔧 Backend API: http://localhost:8000")
        print("📚 API Docs: http://localhost:8000/docs")
        print("\n💡 This is a demo version with simulated AI responses")
        print("🛑 Press Ctrl+C to stop both services")
        print("=" * 50)
        
        # Wait for processes
        while True:
            if backend_process.poll() is not None:
                print("❌ Backend process died")
                break
            if frontend_process and frontend_process.poll() is not None:
                print("❌ Frontend process died")
                break
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
    
    finally:
        # Clean up processes
        if backend_process:
            backend_process.terminate()
            try:
                backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                backend_process.kill()
        
        if frontend_process:
            frontend_process.terminate()
            try:
                frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                frontend_process.kill()
        
        print("✅ Services stopped")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
