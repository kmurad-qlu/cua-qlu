#!/bin/bash

# Setup Cron Job for LinkedIn Hiring Monitor
# ===========================================
# This script sets up a cron job that runs every minute
# to check for new comments and send emails automatically

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MONITOR_SCRIPT="$SCRIPT_DIR/linkedin_hiring_monitor_cron.py"
LOG_FILE="$SCRIPT_DIR/hiring_data/cron_monitor.log"

echo "=============================================="
echo "⏰ SETUP CRON JOB - LINKEDIN HIRING MONITOR"
echo "=============================================="
echo ""
echo "This will create a cron job that:"
echo "  ✅ Runs every 1 minute"
echo "  ✅ Checks for new comments"
echo "  ✅ Sends emails to new candidates"
echo "  ✅ Tracks sent emails (no duplicates)"
echo "  ✅ Logs to: $LOG_FILE"
echo ""
echo "Cron job will run: * * * * * (every minute)"
echo ""
echo "=============================================="
echo ""

read -p "Setup cron job? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Cancelled."
    exit 0
fi

# Create the cron-compatible monitor script
cat > "$MONITOR_SCRIPT" << 'PYTHON_SCRIPT'
#!/usr/bin/env python3
"""
LinkedIn Hiring Monitor - Cron Job Version
Runs as a cron job every minute
"""

import os
import sys
import json
import re
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import requests

# Change to script directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Import existing modules
from linkedin_comment_playwright import LinkedInPlaywrightCommenter
from linkedin_hiring_automation import OutreachManager

load_dotenv()

DATA_DIR = Path("hiring_data")
DATA_DIR.mkdir(exist_ok=True)

SENT_EMAILS_FILE = DATA_DIR / "sent_emails.json"
CRON_LOG_FILE = DATA_DIR / "cron_monitor.log"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def log(message):
    """Log to file"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(CRON_LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] {message}\n")

def check_and_send_emails():
    """Check for new comments and send emails"""
    try:
        # Load job post
        post_file = DATA_DIR / "current_job_post.json"
        if not post_file.exists():
            log("⚠️  No active job post")
            return
        
        with open(post_file) as f:
            post_data = json.load(f)
        
        # Load job config (if exists)
        config_file = DATA_DIR / "monitor_config.json"
        if not config_file.exists():
            log("⚠️  No monitor config found. Please run setup first.")
            return
        
        with open(config_file) as f:
            config = json.load(f)
        
        post_url = post_data['url']
        job_title = config['job_title']
        company = config['company']
        
        # Load sent emails
        sent_emails = []
        if SENT_EMAILS_FILE.exists():
            with open(SENT_EMAILS_FILE) as f:
                sent_emails = json.load(f)
        
        log(f"Checking post: {post_url}")
        
        # Quick comment extraction (lightweight for cron)
        # Note: Browser will run in headless mode (set by cron's PLAYWRIGHT_HEADLESS=1)
        commenter = LinkedInPlaywrightCommenter()
        
        if not commenter.setup_browser():
            log("❌ Browser setup failed")
            return
        
        try:
            commenter.page.goto(post_url, wait_until="domcontentloaded")
            commenter.random_delay(2, 3)
            
            # Scroll briefly
            for _ in range(2):
                commenter.page.evaluate("window.scrollBy(0, 400);")
                commenter.random_delay(0.5, 0.8)
            
            # Extract comments
            comments = []
            comment_elements = commenter.page.locator("[class*='comments-comment-item']").all()
            
            for elem in comment_elements[:10]:  # Check latest 10 comments
                try:
                    text = elem.text_content()
                    author_elem = elem.locator("[class*='hoverable-link-text']").first
                    author = author_elem.text_content().strip() if author_elem else "Unknown"
                    
                    if text and len(text) > 5:
                        comments.append({"author": author, "text": text.strip()})
                except:
                    continue
            
            log(f"Found {len(comments)} comments")
            
            # Check for new emails
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            sent_email_addresses = [e['email'] for e in sent_emails]
            
            new_candidates = 0
            
            for comment in comments:
                emails = re.findall(email_pattern, comment['text'])
                
                for email in emails:
                    if email not in sent_email_addresses:
                        log(f"🆕 New candidate: {comment['author']} ({email})")
                        
                        # Generate and send email
                        outreach = OutreachManager()
                        email_body = outreach.generate_outreach_email(
                            comment['author'], job_title, company
                        )
                        
                        if email_body:
                            # Send via email automation
                            import asyncio
                            from email_slack_automation_playwright import EmailSlackAutomationPlaywright
                            
                            async def send():
                                automation = EmailSlackAutomationPlaywright()
                                try:
                                    await automation.setup_browser()
                                    return await automation.send_gmail({
                                        'recipients': email,
                                        'subject': f"Regarding {job_title} position at {company}",
                                        'body': email_body
                                    })
                                finally:
                                    await automation.close()
                            
                            if asyncio.run(send()):
                                log(f"✅ Email sent to {email}")
                                sent_emails.append({
                                    "email": email,
                                    "name": comment['author'],
                                    "timestamp": datetime.now().isoformat()
                                })
                                new_candidates += 1
                            else:
                                log(f"❌ Failed to send to {email}")
            
            # Save sent emails
            if new_candidates > 0:
                with open(SENT_EMAILS_FILE, "w") as f:
                    json.dump(sent_emails, f, indent=2)
                log(f"📧 Sent {new_candidates} new emails. Total: {len(sent_emails)}")
            else:
                log("✓ No new candidates")
        
        finally:
            commenter.cleanup()
    
    except Exception as e:
        log(f"❌ Error: {e}")

if __name__ == "__main__":
    check_and_send_emails()
PYTHON_SCRIPT

chmod +x "$MONITOR_SCRIPT"

# Create monitor config
MONITOR_CONFIG="$SCRIPT_DIR/hiring_data/monitor_config.json"

if [ ! -f "$MONITOR_CONFIG" ]; then
    echo ""
    echo "📝 CONFIGURATION"
    echo "=============================================="
    read -p "Job Title (e.g., 'AI Engineer'): " job_title
    read -p "Company Name (e.g., 'Qlu.ai'): " company
    
    cat > "$MONITOR_CONFIG" << JSON_CONFIG
{
  "job_title": "$job_title",
  "company": "$company",
  "created": "$(date -Iseconds)"
}
JSON_CONFIG
    
    echo "✅ Configuration saved"
fi

# Add cron job (use the current Python, with headless browser)
PYTHON_PATH=$(which python3)
CRON_COMMAND="* * * * * cd $SCRIPT_DIR && PLAYWRIGHT_HEADLESS=1 $PYTHON_PATH $MONITOR_SCRIPT >> $LOG_FILE 2>&1"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "linkedin_hiring_monitor_cron.py"; then
    echo ""
    echo "⚠️  Cron job already exists!"
    read -p "Replace existing cron job? (yes/no): " replace
    
    if [ "$replace" == "yes" ]; then
        # Remove old cron job
        crontab -l 2>/dev/null | grep -v "linkedin_hiring_monitor_cron.py" | crontab -
        echo "✅ Removed old cron job"
    else
        echo "Keeping existing cron job"
        exit 0
    fi
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_COMMAND") | crontab -

echo ""
echo "=============================================="
echo "✅ CRON JOB SETUP COMPLETE!"
echo "=============================================="
echo ""
echo "Cron job will run every 1 minute:"
echo "  $CRON_COMMAND"
echo ""
echo "📝 Logs will be saved to:"
echo "  $LOG_FILE"
echo ""
echo "📧 Sent emails tracked in:"
echo "  $SCRIPT_DIR/hiring_data/sent_emails.json"
echo ""
echo "💡 To view logs in real-time:"
echo "  tail -f $LOG_FILE"
echo ""
echo "💡 To remove cron job:"
echo "  crontab -e"
echo "  (then delete the line with 'linkedin_hiring_monitor_cron.py')"
echo ""
echo "✅ Monitoring is now active! Check will run every minute."
echo "=============================================="
echo ""

