import os
import tempfile
import platform
import logging
import re
from PIL import Image
import config

system = platform.system()
logger = config.logger

if system == "Linux" or system == "Darwin":
    import cups
elif system == "Windows":
    try:
        import win32printing
    except ImportError:
        win32printing = None
        logger.warning("win32printing not available, will use alternative Windows printing methods")
    
    # Alternative Windows printing methods
    try:
        import win32api
        import win32print
        import win32con
    except ImportError:
        win32api = None
        win32print = None
        win32con = None
        logger.warning("win32api/win32print not available for Windows printing")


def getDefaultPageSize(printerName=None):
    """
    Auto-detect printer's default page size (CUPS only).
    Returns (width_mm, height_mm) or (57, 102) as last fallback.
    """
    if system not in ("Linux", "Darwin"):
        return (57, 102)  # default to 2.25" x 4" on Windows (no CUPS)

    conn = cups.Connection()
    if not printerName:
        printerName = conn.getDefault()

    if not printerName:
        logger.warning("No printer found, falling back to 2.25\" x 4\".")
        return (57, 102)

    attrs = conn.getPrinterAttributes(name=printerName)
    sizeAttr = attrs.get("media-default")

    if sizeAttr and "x" in sizeAttr:
        try:
            w, h = sizeAttr.replace("mm", "").split("x")
            return (float(w), float(h))
        except Exception as e:
            logger.warning(f"Could not parse printer page size: {e}")

    logger.warning("Could not detect page size, falling back to 2.25\" x 4\".")
    return (57, 102)


def sanitizeTaskTitle(title):
    """
    Sanitize task title by removing URLs and markdown formatting.
    
    Args:
        title (str): The original task title that may contain URLs or markdown
        
    Returns:
        str: Cleaned title with URLs and markdown removed
    """
    if not title:
        return ""
    
    # Remove markdown links: [text](url) -> text
    title = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', title)
    
    # Handle unclosed markdown links
    title = re.sub(r'\[([^\]]*)$', r'\1', title)  # unclosed link at end
    title = re.sub(r'^\[([^\]]*)\]', r'\1', title)  # unclosed link at start
    
    # Remove markdown formatting: **bold**, *italic*, `code`, ~~strikethrough~~
    title = re.sub(r'\*\*([^*]+)\*\*', r'\1', title)  # bold
    title = re.sub(r'\*([^*]+)\*', r'\1', title)      # italic
    title = re.sub(r'`([^`]+)`', r'\1', title)        # code
    title = re.sub(r'~~([^~]+)~~', r'\1', title)      # strikethrough
    
    # Handle unclosed markdown formatting
    title = re.sub(r'\*\*([^*]*)$', r'\1', title)     # unclosed bold
    title = re.sub(r'^\*\*([^*]*)\*\*', r'\1', title) # unclosed bold at start
    title = re.sub(r'\*([^*]*)$', r'\1', title)       # unclosed italic
    title = re.sub(r'^\*([^*]*)\*', r'\1', title)     # unclosed italic at start
    title = re.sub(r'`([^`]*)$', r'\1', title)        # unclosed code
    title = re.sub(r'^\`([^`]*)\`', r'\1', title)     # unclosed code at start
    title = re.sub(r'~~([^~]*)$', r'\1', title)       # unclosed strikethrough
    title = re.sub(r'^~~([^~]*)~~', r'\1', title)     # unclosed strikethrough at start
    
    # Remove raw URLs (http/https/ftp/www)
    # This regex matches URLs that start with http, https, ftp, or www
    title = re.sub(r'https?://[^\s]+', '', title)
    title = re.sub(r'ftp://[^\s]+', '', title)
    title = re.sub(r'www\.[^\s]+', '', title)
    
    # Remove email addresses
    title = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', title)
    
    # Clean up extra whitespace and punctuation
    title = re.sub(r'\s+', ' ', title)  # Multiple spaces to single space
    title = re.sub(r'\s*[,\s]*$', '', title)  # Remove trailing commas and spaces
    title = re.sub(r'^\s*[,\s]*', '', title)  # Remove leading commas and spaces
    
    return title.strip()


def getWindowsPrinters():
    """
    Get list of available Windows printers.
    Returns list of printer names.
    """
    if not win32print:
        return []
    
    try:
        printers = []
        for printer in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS):
            printers.append(printer[2])  # printer[2] contains the printer name
        return printers
    except Exception as e:
        logger.error(f"Error getting Windows printers: {e}")
        return []


def getDefaultWindowsPrinter():
    """
    Get the default Windows printer name.
    Returns printer name or None if not found.
    """
    if not win32print:
        return None
    
    try:
        return win32print.GetDefaultPrinter()
    except Exception as e:
        logger.error(f"Error getting default Windows printer: {e}")
        return None


def printImageWindowsWin32Print(imagePath, printerName=None, pageSize=None):
    """
    Print image using win32print (alternative Windows printing method).
    """
    if not win32print or not win32api:
        raise RuntimeError("win32print/win32api not available")
    
    try:
        # Get printer name
        if not printerName:
            printerName = getDefaultWindowsPrinter()
            if not printerName:
                raise RuntimeError("No default printer found")
        
        # Set the printer
        win32print.SetDefaultPrinter(printerName)
        
        # Print the image using Windows shell command
        # This is a more reliable method for Windows
        import subprocess
        
        # Use Windows built-in printing command
        cmd = ['mspaint', '/p', imagePath]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            logger.info(f"Successfully sent {imagePath} to printer {printerName}")
        else:
            logger.warning(f"mspaint printing returned code {result.returncode}")
            # Fallback: try using the image directly
            win32api.ShellExecute(0, "print", imagePath, None, ".", 0)
            logger.info(f"Sent {imagePath} to printer {printerName} via ShellExecute")
            
    except subprocess.TimeoutExpired:
        logger.warning("Printing timed out, but job may have been sent")
    except Exception as e:
        logger.error(f"Error printing with win32print: {e}")
        raise


def printImageWindowsWin32Printing(imagePath, printerName=None, pageSize=None):
    """
    Print image using win32printing library (original method).
    """
    if not win32printing:
        raise RuntimeError("win32printing library not available")
    
    try:
        with win32printing.Printer(printerName or config.defaultPrinterName) as printer:
            printableArea = printer.extents
            
            # Calculate positioning
            img = Image.open(imagePath)
            imgW, imgH = img.size
            
            # Center the image on the page
            x = max(0, (printableArea[0] - imgW) // 2)
            y = max(0, (printableArea[1] - imgH) // 2)

            logger.info(f"Printing to {printerName or config.defaultPrinterName}, "
                        f"centered at ({x}, {y}).")
            
            printer.start_page()
            printer.draw_image(imagePath, x, y, imgW, imgH)
            printer.end_page()
            printer.end_document()
            
    except Exception as e:
        logger.error(f"Error printing with win32printing: {e}")
        raise


def printImage(imagePath, printerName=None, 
               scaleImage=True, autoRotate=True, pageSize=None):
    """
    Print an image cross-platform.
    Priority for page size:
      1. Explicit function argument (pageSize)
      2. config.pageSize (if not None)
      3. Auto-detect from printer
    """
    tempPath = None
    try:
        # Decide final page size
        if pageSize is not None:
            finalPageSize = pageSize
            logger.info(f"Using function override page size: {finalPageSize}")
        elif config.pageSize is not None:
            finalPageSize = config.pageSize
            logger.info(f"Using config page size: {finalPageSize}")
        else:
            finalPageSize = getDefaultPageSize(printerName)
            logger.info(f"Auto-detected printer page size: {finalPageSize}")

        # Open and optionally scale image
        img = Image.open(imagePath)
        if scaleImage:
            dpi = config.dpi
            targetSize = (int(finalPageSize[0] / 25.4 * dpi),
                          int(finalPageSize[1] / 25.4 * dpi))
            img.thumbnail(targetSize, Image.Resampling.LANCZOS)

            tempFile = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
            img.save(tempFile.name, "PNG")
            tempPath = tempFile.name
            imagePath = tempPath
            logger.info(f"Scaled image to {targetSize} at {dpi} dpi.")

        # -----------------------
        # Linux / macOS (CUPS)
        # -----------------------
        if system in ("Linux", "Darwin"):
            conn = cups.Connection()
            if not printerName:
                printerName = conn.getDefault()
            if not printerName:
                raise RuntimeError("No default printer found and no printer specified.")

            options = {
                "media": f"Custom.{finalPageSize[0]}x{finalPageSize[1]}mm",
                "fit-to-page": "True"
            }
            jobId = conn.printFile(printerName, imagePath, "Python Print Job", options)
            logger.info(f"Sent {imagePath} to printer {config.defaultPrinterName}, job ID {jobId}")

        # -----------------------
        # Windows
        # -----------------------
        elif system == "Windows":
            # Try multiple Windows printing methods in order of preference
            methods = []
            
            # Method 1: win32printing (if available)
            if win32printing:
                methods.append(("win32printing", printImageWindowsWin32Printing))
            
            # Method 2: win32print (if available)
            if win32print and win32api:
                methods.append(("win32print", printImageWindowsWin32Print))
            
            if not methods:
                raise RuntimeError("No Windows printing libraries available. Please install pywin32 or win32printing.")
            
            # Try each method until one works
            last_error = None
            for method_name, method_func in methods:
                try:
                    logger.info(f"Trying Windows printing method: {method_name}")
                    method_func(imagePath, printerName, finalPageSize)
                    logger.info(f"Successfully printed using {method_name}")
                    break
                except Exception as e:
                    last_error = e
                    logger.warning(f"Method {method_name} failed: {e}")
                    continue
            else:
                # All methods failed
                raise RuntimeError(f"All Windows printing methods failed. Last error: {last_error}")

        else:
            raise RuntimeError(f"Unsupported system: {system}")

    finally:
        # Always remove temp file if created
        if tempPath and os.path.exists(tempPath):
            os.remove(tempPath)
            logger.info(f"Removed temporary file {tempPath}")
