"""
Configuration file for the Todoist task printing application.

This module contains all configuration variables used throughout the application.
"""

import logging
import os
from typing import Tuple, Optional
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("PrintLogger")

# ============================================================================
# APPLICATION BEHAVIOR
# ============================================================================

# Enable/disable features
printEnabled: bool = True  # Send tasks to printer
getOverdueTasks: bool = True  # Get overdue tasks in addition to today's tasks
scaleImage: bool = True
autoRotateImage: bool = True
deleteImagesAfterPrint: bool = False  # Delete image files after successful printing

# ============================================================================
# PRINTER CONFIGURATION
# ============================================================================

# Default DPI for scaling images (Linux/macOS/Windows)
dpi: int = 203

# Default printer name (Windows requires explicit printer name if not None)
# Set to None to auto-detect, or specify your printer name
defaultPrinterName: Optional[str] = None  # e.g. "HP_LaserJet" (Windows), leave None to auto-detect

# Default page size in millimeters (width, height)
# If None, auto-detect from printer attributes
# Override this for labels, receipts, etc.
pageSize: Tuple[int, int] = (57, 102)   # 2.25" x 4" by default

# Example overrides you could swap in:
# pageSize = (210, 297)  # A4 (8.27 x 11.69 in)
# pageSize = (215.9, 279.4)  # Letter (8.5 x 11 in)
pageSize = (80, 114)      # Small custom label

# ============================================================================
# TODOIST API CONFIGURATION
# ============================================================================

# Todoist API token - load from environment variable
todoistApiToken: str = os.getenv('TODOIST_API_TOKEN')

# Validate API token is available
if not todoistApiToken:
    logger.error("TODOIST_API_TOKEN environment variable is not set!")
    logger.error("Please set it using: export TODOIST_API_TOKEN='your_token_here'")
    # You can choose to exit here or continue with a placeholder
    # import sys
    # sys.exit(1)

# Mobile URL schemes for QR codes
taskMobileUrlScheme: str = "todoist://task?id="
projectMobileURLScheme: str = "todoist://project?id="

# ============================================================================
# IMAGE RENDERING CONFIGURATION
# ============================================================================

# Image dimensions
imageWidth: float = 79.375  # 3.125 inches converted to millimeters
imagePixelWidth: int = int((imageWidth / 25.4) * dpi)  # Convert mm to inches, then multiply by DPI

# Colors
bgColor: str = "white"
fgColor: str = "black"

# Layout
margin: int = 60  # pixels

# ============================================================================
# FONT CONFIGURATION
# ============================================================================

# Font paths for different operating systems
# Common font paths - the application will try these in order until it finds a working font

# Windows font paths
WINDOWS_FONTS = [
    "C:/Windows/Fonts/Arial.ttf",
    "C:/Windows/Fonts/Arial-Bold.ttf",
    "C:/Windows/Fonts/Calibri.ttf",
    "C:/Windows/Fonts/Calibri-Bold.ttf",
    "C:/Windows/Fonts/Tahoma.ttf",
    "C:/Windows/Fonts/Tahoma-Bold.ttf",
    "C:/Windows/Fonts/Verdana.ttf",
    "C:/Windows/Fonts/Verdana-Bold.ttf",
]

# macOS font paths
MACOS_FONTS = [
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Arial-Bold.ttf",
    "/Library/Fonts/Arial.ttf",
    "/Library/Fonts/Arial-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial-Bold.ttf",
]

# Linux font paths
LINUX_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-Regular.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-Bold.ttf",
    "/usr/share/fonts/TTF/arial.ttf",
    "/usr/share/fonts/TTF/arialbd.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]

# Font paths (adjust paths or use system fonts)
# These will be auto-detected based on the operating system
titleFontPath: Optional[str] = None  # Will be auto-detected
contentFontPath: Optional[str] = None  # Will be auto-detected

# Font sizes - generalized into three sizes
largeFontSize: int = 36    # For titles and headings
mediumFontSize: int = 22   # For content, dates, and important info
smallFontSize: int = 18    # For labels, captions, and secondary text

# ============================================================================
# FORMATTING
# ============================================================================

# Date format for display
dateFormat: str = "%d %b %Y"  # 04 Aug 2025

# ============================================================================
# OUTPUT CONFIGURATION
# ============================================================================

# Output directory for generated images
outputDir: str = "outputs"
