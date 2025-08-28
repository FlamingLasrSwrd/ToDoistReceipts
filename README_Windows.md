# Todoist Task Printing - Windows Setup Guide

This guide will help you set up the Todoist task printing application on Windows.

## Prerequisites

- Windows 10 or later
- Python 3.7 or later
- A printer connected to your Windows system
- Todoist API token

## Quick Setup

### 1. Install Dependencies

**Option A: Using the provided script (Recommended)**
```cmd
# Run as Administrator in Command Prompt
install_windows.bat
```

**Option B: Using PowerShell**
```powershell
# Run as Administrator in PowerShell
.\install_windows.ps1
```

**Option C: Manual installation**
```cmd
pip install -r requirements.txt
pip install pywin32>=305
pip install win32printing>=0.1.3
```

### 2. Configure Your Setup

Run the Windows setup script to configure your printer:
```cmd
python windows_setup.py
```

This script will:
- Check if all dependencies are installed
- List available printers
- Set your default printer in the configuration
- Test the printing functionality

### 3. Configure Todoist API

**Option A: Using Environment Variables (Recommended)**
```cmd
set TODOIST_API_TOKEN=your_api_token_here
```

**Option B: Using a .env file**
Create a `.env` file in the project directory:
```env
TODOIST_API_TOKEN=your_api_token_here
```

**Option C: PowerShell**
```powershell
$env:TODOIST_API_TOKEN="your_api_token_here"
```

You can get your API token from: https://app.todoist.com/app/settings/integrations/developer

**Security Note:** Never commit your API token to version control. The application now uses environment variables for secure secret handling.

### 4. Test the Application

Run the main application:
```cmd
python printTodaysTasks.py
```

## Troubleshooting

### Common Issues

**1. "No Windows printing libraries available"**
- Make sure you've installed the dependencies: `pip install pywin32 win32printing`
- Run the installation script again

**2. "No default printer found"**
- Check that you have a printer installed in Windows
- Set a default printer in Windows Settings > Devices > Printers & scanners
- Run `python windows_setup.py` to detect and configure printers

**3. "Printing test failed"**
- Make sure your printer is online and has paper
- Check that the printer driver is properly installed
- Try printing a test page from Windows first

**4. "ImportError: No module named 'win32print'"**
- Install pywin32: `pip install pywin32`
- You may need to run: `python -m pip install --upgrade pywin32`

### Checking Available Printers

To see all available printers on your system:
```cmd
python -c "import win32print; print('Available printers:', [p[2] for p in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)])"
```

### Manual Printer Configuration

If automatic configuration doesn't work, you can manually set your printer in `config.py`:
```python
defaultPrinterName: str = "Your Printer Name Here"
```

## Features

The Windows version supports:
- Multiple printing methods (win32print and win32printing)
- Automatic printer detection
- Fallback printing methods
- Custom page sizes
- Image scaling and centering

## File Structure

- `printImage.py` - Core printing functionality with Windows support
- `printTodaysTasks.py` - Main application
- `config.py` - Configuration settings
- `windows_setup.py` - Windows-specific setup and testing
- `install_windows.bat` - Windows installation script
- `install_windows.ps1` - PowerShell installation script

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Run `python windows_setup.py` to diagnose problems
3. Check the console output for error messages
4. Make sure your printer is working with other Windows applications

## Notes

- The application uses Windows' built-in printing system
- Multiple printing methods are tried automatically for better compatibility
- Test images are created to verify printing functionality
- The setup script automatically configures your default printer
