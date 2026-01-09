# CMS Stock Manager - Build & Installation Guide

## Quick Start (2 minutes)

### Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Build the Windows Executable
```powershell
python build_windows_app.py
```

This creates: `dist/CMS_Stock_Manager.exe`

### Step 3: Run the App
```powershell
dist/CMS_Stock_Manager.exe
```

---

## Distribution Options

### Option A: Portable EXE (Easiest)
1. Run `build_windows_app.py`
2. Copy the entire `dist/` folder to any Windows PC
3. Run `CMS_Stock_Manager.exe`
4. **No installation needed** - app runs directly

### Option B: Full Installer (Professional)
1. Download [Inno Setup](https://jrsoftware.org/isdl.php)
2. Right-click `CMS_Installer.iss` → "Compile"
3. Creates: `installer/CMS_Stock_Manager_Setup.exe`
4. Distribute this installer to clients
5. Users run installer once, app is added to Programs & Features

---

## Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Staff | staff | staff123 |

---

## Features

✅ **Offline Operation** - No internet required  
✅ **Stock Management** - Track products & inventory  
✅ **Sales Recording** - Full cash/partial payment support  
✅ **Receipt Generation** - Professional PDF receipts  
✅ **Customer Debt Tracking** - Auto-calculated balances  
✅ **Dashboard** - Sales totals, low stock alerts, outstanding debts  
✅ **Daily Backups** - Automatic local backup to `backups/` folder  
✅ **Role-Based Access** - Admin vs Staff permissions  

---

## Data Storage

All data is stored locally:
- **Database**: `database/database.db` (SQLite)
- **Receipts**: `receipts/` (PDF files)
- **Backups**: `backups/` (Daily automatic)

---

## System Requirements

- **OS**: Windows 7 or later (32-bit or 64-bit)
- **RAM**: 512 MB minimum
- **Disk**: 100 MB free space
- **Internet**: Not required (fully offline)

---

## Building from Source

### Prerequisites
- Python 3.8+ installed
- pip (comes with Python)

### Full Build Process
```powershell
# 1. Clone/download the project
cd C:\Users\user\OneDrive\Desktop\projects\CMS\cms

# 2. Create virtual environment (optional but recommended)
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app directly
python app.py

# 5. Build Windows executable
python build_windows_app.py

# 6. Test the executable
dist\CMS_Stock_Manager.exe
```

---

## Troubleshooting

### "app.exe is not recognized"
- Add Python to PATH
- Or use full path: `C:\Python311\python.exe app.py`

### PyQt5 doesn't load
```powershell
pip install --upgrade PyQt5
```

### Missing DLLs when running exe
- Ensure `--collect-all PyQt5` is in build_windows_app.py
- Or distribute the entire `dist/` folder (not just exe)

### Antivirus blocks the exe
- Add to Windows Defender/antivirus whitelist
- This is normal for unsigned executables

### Database locked error
- Close other instances of the app
- Delete `database.db-wal` if exists

---

## Customization

### Change Company Name in Receipt
Edit `receipts/receipt_generator.py` line 20

### Change Default Credentials
Edit `app.py` lines 24-25

### Change Window Icon
- Place `app.ico` in project root
- Update `build_windows_app.py` to use it

---

## Distribution Checklist

- [ ] Build executable: `python build_windows_app.py`
- [ ] Test on clean Windows PC
- [ ] Create installer using Inno Setup
- [ ] Test the installer
- [ ] Document system requirements
- [ ] Include changelog/release notes
- [ ] Create support contact information

---

## Support & Updates

For issues or feature requests, please contact support.

**Version**: 1.0.0  
**Last Updated**: January 3, 2026
