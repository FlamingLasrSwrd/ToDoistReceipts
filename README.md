# ToDoist Receipts

A Python application that automatically prints your Todoist tasks as physical labels or receipts. Perfect for creating physical task reminders, to-do lists, or task cards.

Each receipt comes with a scanable QR code that leads to that task on the mobile ToDoist app, allowing you to check off the task as you oh so satisfyingly crumble the receipt.

By default all tasks for Today and Overdue are printed and a "printed" label is applied to prevent reprinting. Recurring tasks do not get the label and might be double printed if the script is run again before completing the task (#TODO).

## Features

- **Physical Task Printing**: Print today's tasks as physical labels or receipts
- **QR Code Integration**: Each task includes a QR code for quick mobile access
- **Overdue Task Support**: Option to include overdue tasks
- **Customizable Layout**: Configurable fonts, colors, and page sizes
- **Cross-Platform**: Works on Windows, Linux, and macOS
- **Easy Configuration**: Simple setup with environment variables

## Prior Art
These other projects that attempt the same thing might interest you:

- [Today Machine](https://github.com/goldsamantha/today_machine) - Interface for Todoist, Raspberry Pi, and thermal receipt printer
- [Todo Printer](https://github.com/muncus/todo-printer) - Experiments with thermal printer and Raspberry Pi to print todo list from Todoist
- [Todoist Printer Page](https://github.com/zabaala/todoist-printer-page) - Connect with Todoist API and print all tasks of a selected project
- [Raf's Thermal Calendar](https://github.com/sepi/rafthercal) - Thermal printer calendar with weather and Todoist integration
- [List Printer Pi](https://github.com/loidolt/list-printer-pi) - Raspberry Pi based thermal paper list printer using Python and Todoist API
- [Thermal Print Automator](https://github.com/rogersterling/ThermalPrintAutomator) - Integrate Raspberry Pi with thermal printer to automate task printing from Todoist

## Quick Start

### Prerequisites

- Python 3.7 or later
- A printer connected to your system
- [Todoist API token](https://www.todoist.com/help/articles/find-your-api-token-Jpzx9IIlB)

### Printers
This script's main purpose is to give the user a more tactile todo list. For that, you need a printer. I recommend a thermal receipt printer because of cost: Each task is fractions of a penny compared to ~0.10 for a letter-sized inkjet print. Also, that would be a huge QR-code...

This project was tested on a Zebra GX420RX because a used one was cheap on eBay. Any thermal printer that works with continuous printing should work. Verify that you can print from your computer before anything else. If you don't want to set it as the default printer, make sure to set the name in the config.py file (`defaultPrinterName: Optional[str] = None`).

**It is vitally important to set the page size (especially the width) correctly.** I spent hours troubleshooting my printer before I realized that the printer fails silently if the page is the wrong size.

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/FlamingLasrSwrd/ToDoistReceipts.git
   cd ToDoistReceipts
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your Todoist API token**
   ```bash
   # Option 1: Environment variable
   export TODOIST_API_TOKEN="your_api_token_here"
   
   # Option 2: .env file
   echo "TODOIST_API_TOKEN=your_api_token_here" > .env
   ```

   Get your API token from: https://app.todoist.com/app/settings/integrations/developer

4. **Configure your printer** (see platform-specific guides below)

5. **Run the application**
   ```bash
   python printTodaysTasks.py
   ```

## Platform-Specific Setup

### Windows
See [README_Windows.md](README_Windows.md) for detailed Windows setup instructions.

### Linux/macOS
```bash
# Install CUPS printing support (Linux)
sudo apt-get install python3-cups  # Ubuntu/Debian
# or
sudo yum install python3-cups      # CentOS/RHEL

# macOS has built-in printing support
```

## Configuration

Edit `config.py` to customize:
- Printer settings (DPI, page size)
- Image rendering (fonts, layout)
- Task filtering options
- Date formatting

## Daily Automation

This project is designed to run automatically every day. Here are several ways to set up daily execution:

### 1. Manual Daily Execution
The simplest approach is to run it manually each day:
```bash
python printTodaysTasks.py
```

### 2. Cron Job (Linux/macOS)
Set up a cron job to run automatically every day:

```bash
# Edit your crontab
crontab -e

# Add this line to run it daily at 8:00 AM
0 8 * * * cd /opt/ToDoistReceipts && python printTodaysTasks.py

# Or run it at system startup
@reboot cd /opt/ToDoistReceipts && python printTodaysTasks.py
```

### 3. Windows Task Scheduler
For Windows, set up a scheduled task:
1. Open Task Scheduler
2. Create a new Basic Task
3. Set it to run daily at your preferred time
4. Action: Start a program
5. Program: `python`
6. Arguments: `printTodaysTasks.py`
7. Start in: `C:\Program Files\ToDoistReceipts` (or your preferred installation directory)

### 4. Systemd Timer (Linux)
Use the provided systemd service and timer for robust automation:

**Standard Installation:**
The service files assume the application is installed in `/opt/ToDoistReceipts`. To install there:
```bash
# Create the directory and copy files
sudo mkdir -p /opt/ToDoistReceipts
sudo cp -r . /opt/ToDoistReceipts/
sudo chown -R ToDoistReceipts:ToDoistReceipts /opt/ToDoistReceipts

# Create the service user (optional but recommended)
sudo useradd -r -s /bin/false ToDoistReceipts
```

**Alternative Installation Locations:**
If you prefer a different location, edit the service file before copying:
- `/usr/local/ToDoistReceipts` - Traditional local software location
- `/home/yourusername/ToDoistReceipts` - User-specific installation
- `/var/lib/ToDoistReceipts` - Data directory location

Remember to update the `WorkingDirectory`, `PYTHONPATH`, `ExecStart`, and `ReadWritePaths` in the service file accordingly.

**Enable the service:**
```bash
# Copy the service and timer files to systemd directory
sudo cp ToDoistReceipts.service /etc/systemd/system/
sudo cp ToDoistReceipts.timer /etc/systemd/system/

# Edit the service file to set your username, project path, and API token
sudo nano /etc/systemd/system/ToDoistReceipts.service

# Reload systemd to recognize the new files
sudo systemctl daemon-reload

# Enable and start the timer
sudo systemctl enable ToDoistReceipts.timer
sudo systemctl start ToDoistReceipts.timer

# Check status
sudo systemctl status ToDoistReceipts.timer
```

**View logs:**
```bash
sudo journalctl -u ToDoistReceipts.service
```

**Customize the schedule:**
Edit the timer file to change when it runs:
```bash
sudo nano /etc/systemd/system/ToDoistReceipts.timer
```

Common schedule examples:
- `OnCalendar=*-*-* 08:00:00` - Daily at 8:00 AM (default)
- `OnCalendar=*-*-* 09:30:00` - Daily at 9:30 AM
- `OnCalendar=Mon-Fri 08:00:00` - Weekdays only at 8:00 AM
- `OnCalendar=*-*-* 08:00:00;*-*-* 18:00:00` - Twice daily at 8 AM and 6 PM

After editing, reload and restart:
```bash
sudo systemctl daemon-reload
sudo systemctl restart ToDoistReceipts.timer
```

### 5. Docker with Cron
If you prefer containerization, create a Docker container with cron:

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN echo "0 8 * * * cd /app && python printTodaysTasks.py" | crontab -
CMD ["cron", "-f"]
```

### Automation Features
The project includes several features designed for daily automation:
- **Smart Task Filtering**: Only prints tasks that haven't been marked as "printed" yet
- **Automatic Labeling**: Adds a "printed" label to tasks after printing (except recurring tasks)
- **Error Handling**: Robust error handling prevents crashes
- **Logging**: Comprehensive logging for troubleshooting
- **Environment Variables**: Secure API token management

## Security 

- API tokens are loaded from environment variables
- No credentials are stored in the code
- `.env` files are excluded from version control

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

If you encounter issues:
1. Check the platform-specific README files
2. Verify your printer is working with other applications
3. Ensure your Todoist API token is valid
4. Check the console output for error messages
5. Search existing [GitHub Issues](https://github.com/FlamingLasrSwrd/ToDoistReceipts/issues)
6. Create a new issue if your problem hasn't been reported

Printers, especially thermal printers, are sent from the depths of hell. If you encounter errors, likely it is from your chosen hellspawn.

Also, I have not tested this at all on Windows or Mac. I have not experience with windows programming so all of that code was AI generated. Please let me know if you have issues.

## Roadmap

There is no roadmap. This is a one-off project that probably won't get any more development.
