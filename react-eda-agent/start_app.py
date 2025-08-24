#!/usr/bin/env python3
"""
Startup script for React + FastAPI EDA Agent
"""

import subprocess
import sys
import os
import time
import signal
import threading
from pathlib import Path

def check_node_npm():
    """Check if Node.js and npm are installed"""
    try:
        subprocess.run(['node', '--version'], check=True, capture_output=True)
        subprocess.run(['npm', '--version'], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def install_frontend_deps():
    """Install frontend dependencies"""
    print("📦 Installing frontend dependencies...")
    frontend_dir = Path(__file__).parent / 'frontend'
    
    try:
        subprocess.run(['npm', 'install'], cwd=frontend_dir, check=True)
        print("✅ Frontend dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install frontend dependencies: {e}")
        return False

def install_backend_deps():
    """Install backend dependencies"""
    print("📦 Installing backend dependencies...")
    backend_dir = Path(__file__).parent / 'backend'
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      cwd=backend_dir, check=True)
        print("✅ Backend dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install backend dependencies: {e}")
        return False

def start_backend():
    """Start the FastAPI backend"""
    print("🚀 Starting FastAPI backend...")
    backend_dir = Path(__file__).parent / 'backend'
    
    return subprocess.Popen([
        sys.executable, '-m', 'uvicorn', 'main:app',
        '--host', '0.0.0.0',
        '--port', '8000',
        '--reload'
    ], cwd=backend_dir)

def start_frontend():
    """Start the React frontend"""
    print("🚀 Starting React frontend...")
    frontend_dir = Path(__file__).parent / 'frontend'
    
    # Set environment variables
    env = os.environ.copy()
    env['REACT_APP_API_URL'] = 'http://localhost:8000'
    env['PORT'] = '3000'
    
    return subprocess.Popen([
        'npm', 'start'
    ], cwd=frontend_dir, env=env)

def main():
    """Main startup function"""
    print("🔍 EDA Agent - React + FastAPI Stack")
    print("=" * 50)
    
    # Check prerequisites
    if not check_node_npm():
        print("❌ Node.js and npm are required but not found")
        print("Please install Node.js from https://nodejs.org/")
        return 1
    
    print("✅ Node.js and npm found")
    
    # Install dependencies
    if not install_backend_deps():
        return 1
    
    if not install_frontend_deps():
        return 1
    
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
        
        # Check if frontend started successfully
        if frontend_process.poll() is not None:
            print("❌ Frontend failed to start")
            return 1
        
        print("✅ Frontend started on http://localhost:3000")
        print("\n" + "=" * 50)
        print("🎉 EDA Agent is now running!")
        print("📱 Frontend: http://localhost:3000")
        print("🔧 Backend API: http://localhost:8000")
        print("📚 API Docs: http://localhost:8000/docs")
        print("\n🛑 Press Ctrl+C to stop both services")
        print("=" * 50)
        
        # Wait for processes
        while True:
            if backend_process.poll() is not None:
                print("❌ Backend process died")
                break
            if frontend_process.poll() is not None:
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
