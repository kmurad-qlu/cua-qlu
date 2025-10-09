#!/usr/bin/env python3
"""
LinkedIn Hiring Monitor Daemon
===============================
Continuously monitors LinkedIn post for new comments
Automatically sends emails to candidates with email addresses
Tracks sent emails to avoid duplicates

Runs every 60 seconds in the background
"""

import os
import sys
import time
import json
import re
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import requests
import signal

# Import existing modules
from linkedin_comment_playwright import LinkedInPlaywrightCommenter
from linkedin_hiring_automation import OutreachManager

load_dotenv()

# Configuration
DATA_DIR = Path("hiring_data")
DATA_DIR.mkdir(exist_ok=True)

SENT_EMAILS_FILE = DATA_DIR / "sent_emails.json"
MONITOR_LOG_FILE = DATA_DIR / "monitor_log.txt"
CHECK_INTERVAL = 60  # seconds (1 minute)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


class ContinuousMonitor:
    """Continuously monitors LinkedIn post and sends emails automatically"""
    
    def __init__(self):
        self.comment_monitor = LinkedInPlaywrightCommenter()
        self.outreach_manager = OutreachManager()
        self.sent_emails = self.load_sent_emails()
        self.running = True
        self.check_count = 0
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print("\n\n🛑 Shutting down monitor gracefully...")
        self.running = False
    
    def load_sent_emails(self):
        """Load list of emails we've already contacted"""
        if SENT_EMAILS_FILE.exists():
            with open(SENT_EMAILS_FILE) as f:
                return json.load(f)
        return []
    
    def save_sent_email(self, email, candidate_name):
        """Add email to sent list and save"""
        entry = {
            "email": email,
            "name": candidate_name,
            "timestamp": datetime.now().isoformat()
        }
        self.sent_emails.append(entry)
        
        with open(SENT_EMAILS_FILE, "w") as f:
            json.dump(self.sent_emails, f, indent=2)
    
    def log(self, message):
        """Log message to file and console"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        
        print(log_message)
        
        with open(MONITOR_LOG_FILE, "a") as f:
            f.write(log_message + "\n")
    
    def extract_emails_from_text(self, text):
        """Extract all email addresses from text using regex"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.findall(email_pattern, text)
    
    def analyze_comment_intent(self, comment_text):
        """Quick AI analysis of comment intent (score 1-10)"""
        try:
            prompt = f"""Score this LinkedIn comment's interest level (1-10) in a job posting:

Comment: "{comment_text}"

9-10: Explicitly interested, asks to apply
7-8: Shows relevant experience
5-6: General interest
3-4: Polite only
1-2: Spam

Return ONLY a number 1-10."""

            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            }
            
            data = {
                "model": "openai/gpt-4o",
                "messages": [{"role": "user", "content": prompt}]
            }
            
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=10
            )
            response.raise_for_status()
            score_text = response.json()["choices"][0]["message"]["content"].strip()
            
            # Extract number
            score = int(re.search(r'\d+', score_text).group())
            return min(max(score, 1), 10)
            
        except Exception as e:
            self.log(f"   ⚠️  Intent analysis error: {e}")
            return 5
    
    def check_for_new_comments(self, post_url, job_title, company):
        """Check post for new comments and send emails to new candidates"""
        self.check_count += 1
        self.log(f"\n{'='*60}")
        self.log(f"🔍 CHECK #{self.check_count}: Scanning for new comments...")
        self.log(f"{'='*60}")
        
        try:
            # Setup browser (reuse session if possible)
            if not self.comment_monitor.setup_browser():
                self.log("❌ Failed to setup browser")
                return False
            
            # Navigate to post
            self.log(f"📱 Navigating to post...")
            self.comment_monitor.page.goto(post_url, wait_until="domcontentloaded")
            self.comment_monitor.random_delay(2, 3)
            
            # Scroll to load comments
            self.log("📜 Scrolling to load comments...")
            for i in range(3):  # Scroll 3 times
                self.comment_monitor.page.evaluate("window.scrollBy(0, 500);")
                self.comment_monitor.random_delay(0.5, 1)
            
            # Extract comments
            self.log("🔎 Extracting comments...")
            comments = []
            
            comment_selectors = [
                "[class*='comments-comment-item']",
                "[class*='comment-item']",
                "[class*='feed-shared-comment']"
            ]
            
            for selector in comment_selectors:
                try:
                    comment_elements = self.comment_monitor.page.locator(selector).all()
                    
                    if len(comment_elements) > 0:
                        for idx, elem in enumerate(comment_elements):
                            try:
                                text = elem.text_content()
                                
                                # Extract author name
                                author = "Unknown"
                                try:
                                    author_elem = elem.locator("[class*='comment-author'], [class*='hoverable-link-text']").first
                                    if author_elem:
                                        author = author_elem.text_content().strip()
                                except:
                                    pass
                                
                                if text and len(text.strip()) > 5:
                                    comments.append({
                                        "author": author,
                                        "text": text.strip(),
                                        "timestamp": datetime.now().isoformat()
                                    })
                            except:
                                continue
                        break
                except:
                    continue
            
            self.log(f"✅ Found {len(comments)} total comments")
            
            # Process new comments
            new_candidates = 0
            emails_sent = 0
            
            for comment in comments:
                # Extract emails from comment
                emails = self.extract_emails_from_text(comment['text'])
                
                if emails:
                    for email in emails:
                        # Check if we've already contacted this email
                        if email not in [e['email'] for e in self.sent_emails]:
                            self.log(f"\n🆕 NEW CANDIDATE FOUND!")
                            self.log(f"   Name: {comment['author']}")
                            self.log(f"   Email: {email}")
                            
                            # Analyze intent
                            intent_score = self.analyze_comment_intent(comment['text'])
                            self.log(f"   Intent Score: {intent_score}/10")
                            
                            # Only send if intent is reasonable (5+)
                            if intent_score >= 5:
                                # Generate personalized email
                                self.log(f"   📧 Generating personalized email...")
                                email_body = self.outreach_manager.generate_outreach_email(
                                    comment['author'],
                                    job_title,
                                    company
                                )
                                
                                if email_body:
                                    # Send email
                                    self.log(f"   📤 Sending email to {email}...")
                                    
                                    # Import email automation
                                    try:
                                        import asyncio
                                        from email_slack_automation_playwright import EmailSlackAutomationPlaywright
                                        
                                        async def send_email():
                                            automation = EmailSlackAutomationPlaywright()
                                            try:
                                                await automation.setup_browser()
                                                
                                                email_data = {
                                                    'recipients': email,
                                                    'subject': f"Regarding {job_title} position at {company}",
                                                    'body': email_body
                                                }
                                                
                                                success = await automation.send_gmail(email_data)
                                                return success
                                            finally:
                                                await automation.close()
                                        
                                        # Send email
                                        success = asyncio.run(send_email())
                                        
                                        if success:
                                            self.log(f"   ✅ Email sent successfully!")
                                            self.save_sent_email(email, comment['author'])
                                            emails_sent += 1
                                            new_candidates += 1
                                        else:
                                            self.log(f"   ❌ Failed to send email")
                                    
                                    except Exception as e:
                                        self.log(f"   ❌ Email sending error: {e}")
                                else:
                                    self.log(f"   ❌ Failed to generate email")
                            else:
                                self.log(f"   ⏭️  Skipped (low intent score: {intent_score}/10)")
                        else:
                            self.log(f"   ⏭️  Already contacted: {email}")
            
            # Summary
            self.log(f"\n{'='*60}")
            self.log(f"📊 CHECK SUMMARY:")
            self.log(f"   Total comments: {len(comments)}")
            self.log(f"   New candidates: {new_candidates}")
            self.log(f"   Emails sent: {emails_sent}")
            self.log(f"   Total contacted: {len(self.sent_emails)}")
            self.log(f"{'='*60}\n")
            
            return True
            
        except Exception as e:
            self.log(f"❌ Error during check: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        finally:
            try:
                self.comment_monitor.cleanup()
            except:
                pass
    
    def run_continuous_monitoring(self):
        """Main loop - continuously monitor and send emails"""
        self.log("\n" + "="*70)
        self.log("🚀 LINKEDIN HIRING MONITOR DAEMON - STARTED")
        self.log("="*70)
        
        # Load job post data
        post_file = DATA_DIR / "current_job_post.json"
        
        if not post_file.exists():
            self.log("❌ No active job post found!")
            self.log("   Please run the main hiring automation first to post a job.")
            return
        
        with open(post_file) as f:
            post_data = json.load(f)
        
        post_url = post_data.get('url')
        
        if not post_url:
            self.log("❌ No post URL found in job data!")
            return
        
        self.log(f"📱 Monitoring post: {post_url}")
        self.log(f"⏱️  Check interval: {CHECK_INTERVAL} seconds (1 minute)")
        self.log(f"📧 Emails already sent: {len(self.sent_emails)}")
        
        # Ask for job details (needed for emails)
        print("\n" + "="*70)
        print("📝 JOB INFORMATION (needed for outreach emails)")
        print("="*70)
        job_title = input("Job Title (e.g., 'AI Engineer'): ").strip()
        company = input("Company Name (e.g., 'Qlu.ai'): ").strip()
        
        self.log(f"📝 Job: {job_title} at {company}")
        self.log(f"\n✅ Daemon configured and ready!")
        self.log("💡 Press Ctrl+C to stop monitoring\n")
        
        # Main monitoring loop
        while self.running:
            try:
                # Check for new comments
                self.check_for_new_comments(post_url, job_title, company)
                
                # Wait for next check
                if self.running:
                    self.log(f"⏳ Sleeping for {CHECK_INTERVAL} seconds...")
                    self.log(f"   Next check at: {datetime.now().strftime('%H:%M:%S')}")
                    time.sleep(CHECK_INTERVAL)
                
            except KeyboardInterrupt:
                self.log("\n🛑 Interrupted by user")
                break
            except Exception as e:
                self.log(f"❌ Error in monitoring loop: {e}")
                self.log(f"   Retrying in {CHECK_INTERVAL} seconds...")
                time.sleep(CHECK_INTERVAL)
        
        self.log("\n" + "="*70)
        self.log("🛑 LINKEDIN HIRING MONITOR DAEMON - STOPPED")
        self.log(f"📊 Total checks performed: {self.check_count}")
        self.log(f"📧 Total emails sent: {len(self.sent_emails)}")
        self.log("="*70 + "\n")


def main():
    """Main entry point"""
    print("\n" + "="*70)
    print("🤖 LINKEDIN HIRING MONITOR DAEMON")
    print("="*70)
    print("\nThis daemon will:")
    print("  ✅ Check for new comments every 60 seconds")
    print("  ✅ Extract email addresses automatically")
    print("  ✅ Send personalized emails to new candidates")
    print("  ✅ Track sent emails to avoid duplicates")
    print("  ✅ Log all activity to hiring_data/monitor_log.txt")
    print("\n💡 The daemon runs continuously until you press Ctrl+C")
    print("="*70 + "\n")
    
    confirm = input("Start monitoring? (yes/no): ").strip().lower()
    
    if confirm != 'yes':
        print("Cancelled.")
        return
    
    # Create and run monitor
    monitor = ContinuousMonitor()
    
    try:
        monitor.run_continuous_monitoring()
    except KeyboardInterrupt:
        print("\n\n🛑 Daemon stopped by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()



