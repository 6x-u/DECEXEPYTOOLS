import os
import sys
import subprocess

if __name__ == "__main__":
    print("DECEXEPYTOOLS v2.0 - Starting...")
    print("Checking requirements...")
    
    subprocess.run([sys.executable, 'check_requirements.py'])
    
    print("\nLaunching main application...")
    subprocess.run([sys.executable, 'main.py'])
