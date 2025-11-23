#!/bin/bash

# Script to set up cron job for automated PDF scraping and RAG updates

echo "=========================================="
echo "CMF PDF Scraper - Cron Job Setup"
echo "=========================================="
echo ""

# Get the current directory
PROJECT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
PYTHON_PATH=$(which python3)

# Check if Python is available
if [ -z "$PYTHON_PATH" ]; then
    echo "Error: Python3 not found. Please install Python3."
    exit 1
fi

echo "Project Directory: $PROJECT_DIR"
echo "Python Path: $PYTHON_PATH"
echo ""

# Cron job command
CRON_COMMAND="cd $PROJECT_DIR && $PYTHON_PATH -m src.cron_job >> $PROJECT_DIR/cron_job.log 2>&1"

echo "This script will add a cron job to automatically scrape and update your RAG system."
echo ""

# Ask for confirmation
read -p "Do you want to proceed? (y/n): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Setup cancelled."
    exit 0
fi

# Ask for custom schedule
echo ""
echo "Cron schedule options:"
echo "1. Daily at 2:00 AM (default)"
echo "2. Every Monday at 9:00 AM"
echo "3. Every 6 hours"
echo "4. First day of every month at midnight"
echo "5. Custom (enter your own cron expression)"
echo ""
read -p "Select schedule (1-5): " SCHEDULE_CHOICE

case $SCHEDULE_CHOICE in
    1)
        CRON_SCHEDULE="0 2 * * *"
        SCHEDULE_DESC="Daily at 2:00 AM"
        ;;
    2)
        CRON_SCHEDULE="0 9 * * 1"
        SCHEDULE_DESC="Every Monday at 9:00 AM"
        ;;
    3)
        CRON_SCHEDULE="0 */6 * * *"
        SCHEDULE_DESC="Every 6 hours"
        ;;
    4)
        CRON_SCHEDULE="0 0 1 * *"
        SCHEDULE_DESC="First day of every month at midnight"
        ;;
    5)
        read -p "Enter custom cron expression: " CRON_SCHEDULE
        SCHEDULE_DESC="Custom schedule: $CRON_SCHEDULE"
        ;;
    *)
        CRON_SCHEDULE="0 2 * * *"
        SCHEDULE_DESC="Daily at 2:00 AM (default)"
        ;;
esac

echo ""
echo "Selected schedule: $SCHEDULE_DESC"
echo ""

# Create the cron job entry
CRON_ENTRY="$CRON_SCHEDULE $CRON_COMMAND"

# Check if cron job already exists
crontab -l 2>/dev/null | grep -q "src.cron_job"
if [ $? -eq 0 ]; then
    echo "Warning: A cron job for this script already exists."
    read -p "Do you want to replace it? (y/n): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Remove old entry and add new one
        (crontab -l 2>/dev/null | grep -v "src.cron_job"; echo "$CRON_ENTRY") | crontab -
        echo "Cron job updated successfully!"
    else
        echo "Setup cancelled. Existing cron job unchanged."
        exit 0
    fi
else
    # Add new cron job
    (crontab -l 2>/dev/null; echo "$CRON_ENTRY") | crontab -
    echo "Cron job added successfully!"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "The cron job has been configured with the following settings:"
echo "Schedule: $SCHEDULE_DESC"
echo "Log file: $PROJECT_DIR/cron_job.log"
echo ""
echo "You can view your cron jobs with: crontab -l"
echo "You can remove the cron job with: crontab -e"
echo ""
echo "To test the scraper manually, run:"
echo "  cd $PROJECT_DIR"
echo "  python3 -m src.cron_job"
echo ""
