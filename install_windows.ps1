# Windows PowerShell installation script for Todoist task printing
Write-Host "Installing Windows printing dependencies..." -ForegroundColor Green
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python from https://python.org" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Install core dependencies
Write-Host "Installing core dependencies..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    Write-Host "Core dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "Warning: Some core dependencies failed to install" -ForegroundColor Yellow
}

# Install Windows-specific dependencies
Write-Host ""
Write-Host "Installing Windows printing dependencies..." -ForegroundColor Yellow

# Install pywin32
try {
    pip install "pywin32>=305"
    Write-Host "pywin32 installed successfully" -ForegroundColor Green
} catch {
    Write-Host "Warning: pywin32 installation failed" -ForegroundColor Yellow
}

# Install win32printing as alternative
try {
    pip install "win32printing>=0.1.3"
    Write-Host "win32printing installed successfully" -ForegroundColor Green
} catch {
    Write-Host "Warning: win32printing installation failed" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To test printing, run: python printTodaysTasks.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "Note: Make sure you have a printer configured in Windows" -ForegroundColor Yellow
Write-Host "You can check available printers by running:" -ForegroundColor Yellow
Write-Host "python -c \"import win32print; print('Available printers:', [p[2] for p in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)])\"" -ForegroundColor Gray
Write-Host ""
Read-Host "Press Enter to exit"
