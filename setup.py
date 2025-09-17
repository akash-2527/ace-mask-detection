#!/usr/bin/env python3
"""
Face Mask Detection System Setup Script
Automated setup for the complete system
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_node_version():
    """Check if Node.js is available"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        print(f"✅ Node.js {result.stdout.strip()} detected")
        return True
    except FileNotFoundError:
        print("❌ Node.js not found. Please install Node.js 16 or higher")
        return False

def setup_python_environment():
    """Set up Python environment and dependencies"""
    print("\n📦 Setting up Python environment...")
    
    # Create virtual environment
    if not Path('venv').exists():
        if not run_command(f"{sys.executable} -m venv venv", "Creating virtual environment"):
            return False
    
    # Activate virtual environment and install dependencies
    if platform.system() == "Windows":
        pip_cmd = "venv\\Scripts\\pip"
        python_cmd = "venv\\Scripts\\python"
    else:
        pip_cmd = "venv/bin/pip"
        python_cmd = "venv/bin/python"
    
    commands = [
        (f"{pip_cmd} install --upgrade pip", "Upgrading pip"),
        (f"{pip_cmd} install -r backend/requirements.txt", "Installing Python dependencies")
    ]
    
    for cmd, desc in commands:
        if not run_command(cmd, desc):
            return False
    
    return True

def setup_node_environment():
    """Set up Node.js environment and dependencies"""
    print("\n📦 Setting up Node.js environment...")
    
    commands = [
        ("npm install", "Installing Node.js dependencies")
    ]
    
    for cmd, desc in commands:
        if not run_command(cmd, desc):
            return False
    
    return True

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating project directories...")
    
    directories = [
        "backend/models",
        "backend/dataset/with_mask",
        "backend/dataset/without_mask",
        "backend/static"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True

def download_dataset():
    """Download and prepare dataset"""
    print("\n📊 Preparing dataset...")
    
    if platform.system() == "Windows":
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    return run_command(
        f"{python_cmd} -c \"import sys; sys.path.append('backend'); from training.dataset_downloader import DatasetDownloader; downloader = DatasetDownloader(); downloader.download_and_prepare()\"",
        "Downloading and preparing dataset"
    )

def create_startup_scripts():
    """Create convenient startup scripts"""
    print("\n📝 Creating startup scripts...")
    
    # Windows batch file
    with open("start_system.bat", "w") as f:
        f.write("""@echo off
echo Starting Face Mask Detection System...
echo.
echo Starting Backend Server...
start "Backend Server" cmd /k "venv\\Scripts\\python backend\\run_server.py"
echo.
echo Starting Frontend Development Server...
start "Frontend Server" cmd /k "npm run dev"
echo.
echo System started! Check the opened windows.
echo Frontend: http://localhost:5173
echo Backend: http://localhost:5000
pause
""")
    
    # Unix shell script
    with open("start_system.sh", "w") as f:
        f.write("""#!/bin/bash
echo "Starting Face Mask Detection System..."
echo ""
echo "Starting Backend Server..."
venv/bin/python backend/run_server.py &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"
echo ""
echo "Starting Frontend Development Server..."
npm run dev &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"
echo ""
echo "System started!"
echo "Frontend: http://localhost:5173"
echo "Backend: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop both servers"
wait
""")
    
    # Make shell script executable
    if platform.system() != "Windows":
        os.chmod("start_system.sh", 0o755)
    
    print("✅ Startup scripts created")
    return True

def main():
    """Main setup function"""
    print("🚀 Face Mask Detection System - Automated Setup")
    print("=" * 60)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_node_version():
        sys.exit(1)
    
    # Setup steps
    setup_steps = [
        (create_directories, "Creating directories"),
        (setup_python_environment, "Setting up Python environment"),
        (setup_node_environment, "Setting up Node.js environment"),
        (download_dataset, "Downloading dataset"),
        (create_startup_scripts, "Creating startup scripts")
    ]
    
    for step_func, step_name in setup_steps:
        print(f"\n🔧 {step_name}...")
        if not step_func():
            print(f"❌ Setup failed at: {step_name}")
            sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("=" * 60)
    print("\n📋 Next steps:")
    print("1. Run the system:")
    if platform.system() == "Windows":
        print("   - Windows: Double-click 'start_system.bat'")
    else:
        print("   - Unix/Linux/Mac: Run './start_system.sh'")
    print("   - Or manually:")
    print("     Backend: python backend/run_server.py")
    print("     Frontend: npm run dev")
    print("\n2. Access the application:")
    print("   - Frontend: http://localhost:5173")
    print("   - Backend API: http://localhost:5000")
    print("\n3. Train custom model (optional):")
    print("   - Run: npm run train-model")
    print("\n🎯 Enjoy your futuristic face mask detection system!")

if __name__ == "__main__":
    main()