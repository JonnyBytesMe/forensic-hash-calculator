#!/usr/bin/env python3
"""
Forensic Hash Calculator Build Script
Builds the Windows executable using PyInstaller.

Author: Forensic Hash Calculator Team
Version: 1.0.0
License: MIT
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build():
    """Clean build directories."""
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
    
    # Clean PyInstaller cache
    if os.path.exists('__pycache__'):
        shutil.rmtree('__pycache__')

def build_executable():
    """Build the Windows executable using PyInstaller."""
    try:
        # Install PyInstaller if not already installed
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'],
                      check=True)
        
        # Build the executable
        subprocess.run([
            'pyinstaller',
            '--clean',
            '--noconfirm',
            '--windowed',
            '--icon=icon.ico',
            '--version-file=file_version_info.txt',
            'forensic_hash_calculator.spec'
        ], check=True)
        
        print("Build completed successfully!")
        print(f"Executable location: {os.path.abspath('dist/ForensicHashCalculator.exe')}")
        
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)

def main():
    """Main build process."""
    print("Starting build process...")
    
    # Clean previous builds
    print("Cleaning previous builds...")
    clean_build()
    
    # Build executable
    print("Building executable...")
    build_executable()
    
    print("Build process completed!")

if __name__ == '__main__':
    main() 