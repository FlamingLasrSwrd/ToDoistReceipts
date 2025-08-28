#!/usr/bin/env python3
"""
Windows setup and configuration helper for Todoist task printing.
This script helps Windows users configure their printer settings.
"""

import platform
import sys
import os

def check_windows():
    """Check if running on Windows."""
    if platform.system() != "Windows":
        print("This script is for Windows only.")
        return False
    return True

def check_dependencies():
    """Check if required Windows printing dependencies are installed."""
    missing = []
    
    try:
        import win32print
        print("✓ win32print available")
    except ImportError:
        missing.append("pywin32")
        print("✗ win32print not available")
    
    try:
        import win32printing
        print("✓ win32printing available")
    except ImportError:
        missing.append("win32printing")
        print("✗ win32printing not available")
    
    if missing:
        print(f"\nMissing dependencies: {', '.join(missing)}")
        print("Run install_windows.bat or install_windows.ps1 to install them.")
        return False
    
    return True

def list_printers():
    """List all available Windows printers."""
    try:
        import win32print
        
        print("\n=== Available Printers ===")
        printers = win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)
        
        if not printers:
            print("No printers found!")
            return []
        
        for i, printer in enumerate(printers):
            status = "✓" if printer[2] == win32print.GetDefaultPrinter() else " "
            print(f"{status} {i+1}. {printer[2]}")
        
        return [p[2] for p in printers]
    
    except Exception as e:
        print(f"Error listing printers: {e}")
        return []

def get_default_printer():
    """Get the default printer name."""
    try:
        import win32print
        default = win32print.GetDefaultPrinter()
        print(f"\nDefault printer: {default}")
        return default
    except Exception as e:
        print(f"Error getting default printer: {e}")
        return None

def test_printing():
    """Test printing functionality."""
    print("\n=== Testing Printing ===")
    
    # Create a simple test image
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create a test image
        img = Image.new('RGB', (400, 200), color='white')
        draw = ImageDraw.Draw(img)
        
        # Add some text
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        draw.text((10, 10), "Windows Printing Test", fill='black', font=font)
        draw.text((10, 40), "If you can see this, printing works!", fill='black', font=font)
        
        # Save test image
        test_path = "windows_test_print.png"
        img.save(test_path)
        print(f"Created test image: {test_path}")
        
        # Try to print it
        try:
            from printImage import printImage
            print("Attempting to print test image...")
            printImage(test_path)
            print("✓ Printing test successful!")
            
            # Clean up
            if os.path.exists(test_path):
                os.remove(test_path)
                
        except Exception as e:
            print(f"✗ Printing test failed: {e}")
            
    except Exception as e:
        print(f"Error creating test image: {e}")

def update_config():
    """Update config.py with Windows-specific settings."""
    print("\n=== Updating Configuration ===")
    
    printers = list_printers()
    if not printers:
        print("No printers available to configure.")
        return
    
    default_printer = get_default_printer()
    
    # Read current config
    try:
        with open('config.py', 'r') as f:
            config_content = f.read()
        
        # Update default printer if needed
        if default_printer:
            # Replace the defaultPrinterName line
            import re
            new_config = re.sub(
                r'defaultPrinterName: str = "[^"]*"',
                f'defaultPrinterName: str = "{default_printer}"',
                config_content
            )
            
            with open('config.py', 'w') as f:
                f.write(new_config)
            
            print(f"✓ Updated config.py with default printer: {default_printer}")
        else:
            print("No default printer found, config not updated.")
            
    except Exception as e:
        print(f"Error updating config: {e}")

def main():
    """Main setup function."""
    print("Windows Setup for Todoist Task Printing")
    print("=" * 40)
    
    if not check_windows():
        return
    
    if not check_dependencies():
        return
    
    # List printers
    printers = list_printers()
    
    # Get default printer
    get_default_printer()
    
    # Update configuration
    update_config()
    
    # Test printing
    test_printing()
    
    print("\n=== Setup Complete ===")
    print("You can now run: python printTodaysTasks.py")
    print("\nIf you encounter issues:")
    print("1. Make sure your printer is properly configured in Windows")
    print("2. Check that the printer is online and has paper")
    print("3. Try running the test again with: python windows_setup.py")

if __name__ == "__main__":
    main()
