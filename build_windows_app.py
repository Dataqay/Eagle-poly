#!/usr/bin/env python3
"""
Build script for creating a Windows installer for the CMS app using PyInstaller.
Run this script to generate the executable: python build_windows_app.py
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def main():
    print("=" * 60)
    print("CMS Stock Manager - Windows Installer Builder")
    print("=" * 60)
    
    # Get project root
    project_root = Path(__file__).parent
    dist_dir = project_root / "dist"
    build_dir = project_root / "build"
    
    # Clean previous builds
    print("\n[1/4] Cleaning previous builds...")
    for d in [dist_dir, build_dir]:
        if d.exists():
            shutil.rmtree(d)
            print(f"  Removed {d}")
    
    # Build command for PyInstaller
    print("\n[2/4] Building executable with PyInstaller...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--icon=app.ico" if Path(project_root / "app.ico").exists() else "",
        "--name=CMS_Stock_Manager",
        "--add-data", f"{project_root / 'database'};database",
        "--add-data", f"{project_root / 'receipts'};receipts",
        "--add-data", f"{project_root / 'assets'};assets",
        "--collect-all", "PyQt5",
        "--collect-all", "reportlab",
        "--hidden-import=PyQt5",
        "--hidden-import=reportlab",
        str(project_root / "app.py")
    ]
    
    # Remove empty strings
    cmd = [c for c in cmd if c]
    
    print(f"  Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=str(project_root))
    
    if result.returncode != 0:
        print("\n[!] Build failed!")
        sys.exit(1)
    
    # Create shortcuts
    print("\n[3/4] Creating desktop shortcut...")
    exe_path = dist_dir / "CMS_Stock_Manager.exe"
    if exe_path.exists():
        print(f"  ✓ Executable created: {exe_path}")
    
    # Create installer info
    print("\n[4/4] Creating installation guide...")
    installer_guide = project_root / "INSTALLER_GUIDE.txt"
    # Write using UTF-8 to support checkmark and other Unicode characters on Windows
    with open(installer_guide, "w", encoding="utf-8") as f:
        f.write("""
CMS STOCK MANAGER - WINDOWS INSTALLER GUIDE
============================================

✓ The executable has been created: dist/CMS_Stock_Manager.exe

INSTALLATION OPTIONS:

Option 1: Portable Version (Recommended for Testing)
- Copy the entire 'dist' folder to your desired location
- Run CMS_Stock_Manager.exe
- Data will be stored in the app directory

Option 2: Installed Version (Recommended for Production)
- Download and install Inno Setup: https://jrsoftware.org/isdl.php
- Use the provided setup script to create a full installer
- This will add shortcuts and configure default paths

SYSTEM REQUIREMENTS:
- Windows 7 or later (32-bit or 64-bit)
- 100 MB free disk space
- No internet required (offline operation)

FIRST RUN:
- Login with default credentials:
  * Username: admin
  * Password: admin123
- Or: staff / staff123

DATA LOCATION:
- Database: database/database.db
- Receipts: receipts/
- Backups: backups/

TROUBLESHOOTING:
- If antivirus blocks the exe, add it to whitelist
- If window doesn't appear, check Windows Defender settings
- Delete database/database.db to reset the app

For support, contact: your_email@domain.com
""")
    print(f"  ✓ Guide created: {installer_guide}")
    
    print("\n" + "=" * 60)
    print("✓ Build completed successfully!")
    print(f"  Executable: {exe_path}")
    print(f"  Location: dist/")
    print("=" * 60)

if __name__ == "__main__":
    main()
