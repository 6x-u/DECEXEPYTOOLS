import sys
import subprocess
import os

def check_python_version():
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 6):
        print(f"Error: Python 3.6 or higher required. Current version: {version.major}.{version.minor}")
        sys.exit(1)
    print(f"Python version {version.major}.{version.minor}.{version.micro} - OK")
    return True

def install_requirements():
    requirements = [
        'uncompyle6',
        'xdis',
        'tqdm',
        'colorama',
        'decompyle3'
    ]
    
    missing = []
    
    for package in requirements:
        try:
            __import__(package)
            print(f"{package} - Already installed")
        except ImportError:
            missing.append(package)
            print(f"{package} - Missing")
    
    if missing:
        print(f"\nInstalling missing packages: {', '.join(missing)}")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--quiet'] + missing)
            print("All packages installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Error installing packages: {e}")
            sys.exit(1)
    else:
        print("\nAll required packages are already installed!")
    
    return True

if __name__ == "__main__":
    print("Checking system requirements...")
    print("="*50)
    check_python_version()
    print("="*50)
    install_requirements()
    print("="*50)
    print("System ready!")
