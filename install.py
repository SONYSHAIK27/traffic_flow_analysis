#!/usr/bin/env python3
"""
Installation Script for Traffic Flow Analysis System
Automates the setup process for the system
"""

import os
import sys
import subprocess
import platform
import shutil

def print_banner():
    """Print installation banner"""
    print("🚗" + "="*50 + "🚗")
    print("    TRAFFIC FLOW ANALYSIS SYSTEM INSTALLER")
    print("🚗" + "="*50 + "🚗")
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} detected")
        print("   This system requires Python 3.8 or higher")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_pip():
    """Check if pip is available"""
    print("\n📦 Checking pip availability...")
    
    try:
        import pip
        print("✅ pip is available")
        return True
    except ImportError:
        print("❌ pip not found")
        print("   Please install pip first")
        return False

def create_virtual_environment():
    """Create virtual environment"""
    print("\n🔧 Creating virtual environment...")
    
    venv_name = "venv"
    
    if os.path.exists(venv_name):
        print(f"⚠️  Virtual environment '{venv_name}' already exists")
        response = input("   Do you want to recreate it? (y/N): ").strip().lower()
        if response == 'y':
            shutil.rmtree(venv_name)
        else:
            print("   Using existing virtual environment")
            return True
    
    try:
        subprocess.run([sys.executable, "-m", "venv", venv_name], check=True)
        print(f"✅ Virtual environment created: {venv_name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return False

def get_activate_script():
    """Get the appropriate activation script path"""
    venv_name = "venv"
    
    if platform.system() == "Windows":
        return os.path.join(venv_name, "Scripts", "activate.bat")
    else:
        return os.path.join(venv_name, "bin", "activate")

def install_dependencies():
    """Install required dependencies"""
    print("\n📥 Installing dependencies...")
    
    try:
        # Install from requirements.txt
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def download_yolo_model():
    """Download YOLO model"""
    print("\n🤖 Downloading YOLO model...")
    
    try:
        # This will be done automatically on first run, but we can test it
        from ultralytics import YOLO
        
        # Try to load the model (this will trigger download if needed)
        model = YOLO("yolov8n.pt")
        print("✅ YOLO model ready")
        return True
    except Exception as e:
        print(f"⚠️  YOLO model download failed: {e}")
        print("   The model will be downloaded automatically on first run")
        return True

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = ["downloads", "output", "logs"]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"⚠️  Directory already exists: {directory}")

def run_tests():
    """Run system tests"""
    print("\n🧪 Running system tests...")
    
    try:
        result = subprocess.run([sys.executable, "test_system.py"], 
                              capture_output=True, text=True, check=True)
        print("✅ System tests passed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ System tests failed: {e}")
        print("   Output:", e.stdout)
        print("   Errors:", e.stderr)
        return False

def print_usage_instructions():
    """Print usage instructions"""
    print("\n" + "="*60)
    print("🎉 INSTALLATION COMPLETED SUCCESSFULLY!")
    print("="*60)
    print()
    print("📋 NEXT STEPS:")
    print()
    print("1. Activate the virtual environment:")
    if platform.system() == "Windows":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print()
    print("2. Test the system:")
    print("   python test_system.py")
    print()
    print("3. Run the demo:")
    print("   python demo_script.py")
    print()
    print("4. Run the full analysis:")
    print("   python main.py")
    print()
    print("📚 For more information, see README.md")
    print()
    print("🚀 Happy traffic analyzing!")

def main():
    """Main installation function"""
    print_banner()
    
    # Check prerequisites
    if not check_python_version():
        return 1
    
    if not check_pip():
        return 1
    
    # Create virtual environment
    if not create_virtual_environment():
        return 1
    
    # Install dependencies
    if not install_dependencies():
        return 1
    
    # Download YOLO model
    download_yolo_model()
    
    # Create directories
    create_directories()
    
    # Run tests
    if not run_tests():
        print("\n⚠️  Some tests failed, but installation may still work")
        print("   You can try running the system manually")
    
    # Print usage instructions
    print_usage_instructions()
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n❌ Installation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Installation failed: {e}")
        sys.exit(1)
