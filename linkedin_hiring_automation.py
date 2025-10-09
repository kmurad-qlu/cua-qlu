#!/usr/bin/env python3
"""
LinkedIn Hiring Automation System
==================================
Complete workflow automation for:
1. Posting job openings on LinkedIn
2. Monitoring comments on the post
3. Extracting candidate information
4. Sending automated outreach emails

Author: AI-Powered Recruitment System
"""

import os
import sys
import time
import json
import re
import random
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import requests

# Import existing LinkedIn bots
from linkedin_playwright_bot import LinkedInPlaywrightBot, LinkedInContentGenerator
from linkedin_comment_playwright import LinkedInPlaywrightCommenter

load_dotenv()

# Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")

DATA_DIR = Path("hiring_data")
DATA_DIR.mkdir(exist_ok=True)


class JobPostManager:
    """Manages job posting generation and LinkedIn posting"""
    
    def __init__(self):
        self.content_generator = LinkedInContentGenerator()
        self.linkedin_bot = LinkedInPlaywrightBot()
    
    def generate_job_post(self, job_title, company, job_description, call_to_action="Email us at"):
        """Generate AI-powered job post with call-to-action"""
        print(f"\n🤖 Generating job post for: {job_title} at {company}")
        
        # Build job post prompt
        topic = f"{job_title} position at {company}. {job_description}"
        
        # Custom prompt for job posting
        prompt = f"""Generate a compelling LinkedIn job post for this position:

Job Title: {job_title}
Company: {company}
Description: {job_description}

Requirements:
- Professional and engaging tone
- Highlight key responsibilities and requirements (2-3 bullet points)
- Include company culture/benefits
- Add 2-3 relevant emojis
- End with clear call-to-action: "{call_to_action}"
- Include 3-5 relevant hashtags (#hiring, #jobs, etc.)
- Length: 150-200 words
- Make it exciting and attract top talent!

Return ONLY the post content."""

        try:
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
                json=data
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"].strip()
            
            print("="*70)
            print("📝 GENERATED JOB POST:")
            print("="*70)
            print(content)
            print("="*70 + "\n")
            
            return content
            
        except Exception as e:
            print(f"❌ Error generating job post: {e}")
            return None
    
    def post_to_linkedin(self, content):
        """Post job to LinkedIn and AUTO-CAPTURE post URL"""
        print("\n📱 Posting job to LinkedIn...")
        
        try:
            if not self.linkedin_bot.setup_browser():
                print("❌ Failed to setup browser")
                return None
            
            # Post with entity tagging (company name will be tagged)
            entities = {"people": [], "companies": []}
            success = self.linkedin_bot.post_to_linkedin(content, entities)
            
            if success:
                print("\n✅ Job post published successfully!")
                print("\n" + "="*70)
                print("📋 MANUAL URL INPUT")
                print("="*70)
                print("\nHow to get the post URL:")
                print("  1. Look at the browser window (should show your post)")
                print("  2. Click on your post or the timestamp")
                print("  3. Copy the URL from the address bar")
                print("\nThe URL should look like:")
                print("  https://www.linkedin.com/posts/yourname_activity-123...")
                print("  or")
                print("  https://www.linkedin.com/feed/update/urn:li:activity:123...")
                print("="*70)
                
                post_url = input("\n📋 Paste your LinkedIn post URL here: ").strip()
                
                if not post_url:
                    print("\n❌ No URL provided. Using placeholder...")
                    post_url = "https://www.linkedin.com/posts/PASTE_YOUR_URL_HERE"
                elif '?' in post_url:
                    # Clean URL (remove tracking parameters)
                    post_url = post_url.split('?')[0]
                    print(f"✅ URL cleaned: {post_url}")
                
                # Save post data
                post_data = {
                    "url": post_url,
                    "content": content,
                    "timestamp": datetime.now().isoformat(),
                    "status": "active"
                }
                
                post_file = DATA_DIR / "current_job_post.json"
                with open(post_file, "w") as f:
                    json.dump(post_data, f, indent=2)
                
                print(f"✅ Post data saved to {post_file}")
                return post_url
            else:
                print("❌ Failed to post job")
                return None
                
        finally:
            input("\nPress ENTER to close browser...")
            self.linkedin_bot.cleanup()


class CommentMonitor:
    """Monitors LinkedIn post comments and extracts candidate info"""
    
    def __init__(self):
        self.linkedin_bot = LinkedInPlaywrightCommenter()
    
    def extract_comments_from_post(self, post_url):
        """Navigate to post and extract all comments"""
        print(f"\n👀 Monitoring comments on post: {post_url}")
        
        try:
            if not self.linkedin_bot.setup_browser():
                print("❌ Failed to setup browser")
                return []
            
            # Navigate to post
            if not self.linkedin_bot.navigate_to_post(post_url):
                print("❌ Failed to navigate to post")
                return []
            
            print("\n📊 Extracting comments...")
            print("Scrolling through comments to load all...")
            
            # Scroll to load all comments
            for i in range(5):  # Scroll 5 times to load comments
                self.linkedin_bot.page.evaluate("window.scrollBy(0, 500);")
                self.linkedin_bot.random_delay(1, 2)
            
            # Extract comment data
            comments = []
            
            # Try to find comment elements
            comment_selectors = [
                "[class*='comments-comment-item']",
                "[class*='comment-item']",
                "[data-test-id*='comment']",
                "[class*='feed-shared-comment']"
            ]
            
            for selector in comment_selectors:
                try:
                    print(f"   Trying selector: {selector}...")
                    comment_elements = self.linkedin_bot.page.locator(selector).all()
                    print(f"   Found {len(comment_elements)} potential comments")
                    
                    if len(comment_elements) > 0:
                        for idx, elem in enumerate(comment_elements):
                            try:
                                # Extract comment text
                                text = elem.text_content()
                                
                                # Extract author name (try multiple selectors)
                                author = "Unknown"
                                try:
                                    author_elem = elem.locator("[class*='comment-author'], [class*='hoverable-link-text']").first
                                    if author_elem:
                                        author = author_elem.text_content().strip()
                                except:
                                    pass
                                
                                if text and len(text.strip()) > 5:  # Valid comment
                                    comment_data = {
                                        "author": author,
                                        "text": text.strip(),
                                        "timestamp": datetime.now().isoformat(),
                                        "index": idx
                                    }
                                    comments.append(comment_data)
                                    print(f"   ✓ Comment {idx+1}: {author[:30]} - {text[:50]}...")
                                    
                            except Exception as e:
                                print(f"   ⚠️  Error extracting comment {idx}: {e}")
                                continue
                        
                        break  # Found comments, stop trying selectors
                        
                except Exception as e:
                    print(f"   Selector {selector} failed: {e}")
                    continue
            
            print(f"\n✅ Extracted {len(comments)} comments")
            
            # Save comments
            comments_file = DATA_DIR / f"comments_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(comments_file, "w") as f:
                json.dump(comments, f, indent=2)
            
            print(f"💾 Comments saved to {comments_file}")
            
            return comments
            
        finally:
            input("\nPress ENTER to close browser...")
            self.linkedin_bot.cleanup()
    
    def extract_contact_info(self, comments):
        """Extract email addresses and contact info from comments using AI"""
        print("\n📧 Extracting contact information from comments...")
        
        candidates = []
        
        for comment in comments:
            # Look for email patterns
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, comment['text'])
            
            # Use AI to extract intent and qualifications
            intent_score = self._analyze_candidate_intent(comment['text'])
            
            candidate_data = {
                "name": comment['author'],
                "comment": comment['text'],
                "emails": emails if emails else [],
                "intent_score": intent_score,
                "timestamp": comment['timestamp'],
                "contacted": False
            }
            
            candidates.append(candidate_data)
            
            if emails:
                print(f"   ✅ Found email for {comment['author']}: {emails[0]}")
            else:
                print(f"   ℹ️  {comment['author']} - No email in comment (intent: {intent_score}/10)")
        
        # Save candidates
        candidates_file = DATA_DIR / "candidates.json"
        with open(candidates_file, "w") as f:
            json.dump(candidates, f, indent=2)
        
        print(f"\n💾 {len(candidates)} candidates saved to {candidates_file}")
        
        return candidates
    
    def _analyze_candidate_intent(self, comment_text):
        """Use AI to analyze if comment shows genuine interest (score 1-10)"""
        try:
            prompt = f"""Analyze this LinkedIn comment on a job posting and score the candidate's interest level from 1-10:

Comment: "{comment_text}"

Scoring criteria:
- 9-10: Explicitly interested, asks about application process
- 7-8: Shows relevant experience or skills
- 5-6: General interest or engagement
- 3-4: Polite but not clearly interested
- 1-2: Spam or irrelevant

Return ONLY a single number (1-10)."""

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
            return min(max(score, 1), 10)  # Clamp between 1-10
            
        except Exception as e:
            print(f"   ⚠️  Intent analysis error: {e}")
            return 5  # Default medium score


class OutreachManager:
    """Manages email outreach to candidates"""
    
    def __init__(self):
        self.email_template = None
    
    def generate_outreach_email(self, candidate_name, job_title, company):
        """Generate personalized outreach email using AI"""
        print(f"\n✉️  Generating personalized email for {candidate_name}...")
        
        prompt = f"""Generate a professional and warm outreach email for a job candidate:

Candidate Name: {candidate_name}
Job Title: {job_title}
Company: {company}

Requirements:
- Professional but friendly tone
- Thank them for their interest
- Briefly mention the role and company
- Invite them to apply or schedule a call
- Include clear next steps
- Sign off as the hiring team
- Keep it concise (100-150 words)

Return ONLY the email body (no subject line)."""

        try:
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
                json=data
            )
            response.raise_for_status()
            email_body = response.json()["choices"][0]["message"]["content"].strip()
            
            return email_body
            
        except Exception as e:
            print(f"❌ Error generating email: {e}")
            return None
    
    def send_emails_to_candidates(self, candidates, job_title, company):
        """Send personalized emails to all candidates with email addresses"""
        print("\n📤 Preparing to send outreach emails...")
        
        # Filter candidates with emails
        candidates_with_email = [c for c in candidates if c['emails'] and not c['contacted']]
        
        if not candidates_with_email:
            print("❌ No candidates with email addresses found")
            return
        
        print(f"Found {len(candidates_with_email)} candidates with email addresses")
        
        # Ask for confirmation
        print("\n📋 CANDIDATES TO CONTACT:")
        for idx, candidate in enumerate(candidates_with_email, 1):
            print(f"{idx}. {candidate['name']} - {candidate['emails'][0]} (Intent: {candidate['intent_score']}/10)")
        
        confirm = input(f"\nSend emails to these {len(candidates_with_email)} candidates? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("❌ Email sending cancelled")
            return
        
        print("\n🚀 Starting email outreach...")
        print("NOTE: This will open Gmail in browser to send emails")
        print("Make sure you're logged into Gmail!")
        
        input("Press ENTER when ready to start...")
        
        # Import email automation
        try:
            import asyncio
            from email_slack_automation_playwright import EmailSlackAutomationPlaywright
            
            async def send_all_emails():
                automation = EmailSlackAutomationPlaywright()
                
                try:
                    await automation.setup_browser()
                    
                    sent_count = 0
                    for candidate in candidates_with_email:
                        # Generate personalized email
                        email_body = self.generate_outreach_email(
                            candidate['name'],
                            job_title,
                            company
                        )
                        
                        if not email_body:
                            print(f"⚠️  Skipping {candidate['name']} - email generation failed")
                            continue
                        
                        # Prepare email data
                        email_data = {
                            'recipients': candidate['emails'][0],
                            'subject': f"Regarding {job_title} position at {company}",
                            'body': email_body
                        }
                        
                        # Send email
                        print(f"\n📧 Sending to {candidate['name']} ({candidate['emails'][0]})...")
                        if await automation.send_gmail(email_data):
                            candidate['contacted'] = True
                            candidate['contact_timestamp'] = datetime.now().isoformat()
                            sent_count += 1
                            print(f"✅ Email sent to {candidate['name']}")
                        else:
                            print(f"❌ Failed to send email to {candidate['name']}")
                        
                        # Human-like delay between emails
                        await asyncio.sleep(random.uniform(5, 10))
                    
                    print(f"\n✅ Successfully sent {sent_count}/{len(candidates_with_email)} emails")
                    
                    # Update candidates file
                    candidates_file = DATA_DIR / "candidates.json"
                    with open(candidates_file, "w") as f:
                        json.dump(candidates, f, indent=2)
                    
                finally:
                    await automation.close()
            
            # Run async email sending
            asyncio.run(send_all_emails())
            
        except Exception as e:
            print(f"❌ Error sending emails: {e}")
            import traceback
            traceback.print_exc()


class HiringWorkflow:
    """Main hiring workflow orchestrator"""
    
    def __init__(self):
        self.job_post_manager = JobPostManager()
        self.comment_monitor = CommentMonitor()
        self.outreach_manager = OutreachManager()
        self.workflow_data = {}
    
    def run_complete_workflow(self):
        """Run the complete hiring automation workflow"""
        print("\n" + "="*70)
        print("🎯 LINKEDIN HIRING AUTOMATION SYSTEM")
        print("="*70)
        print("\nComplete workflow:")
        print("1. Generate and post job on LinkedIn")
        print("2. Monitor comments on the post")
        print("3. Extract candidate information")
        print("4. Send automated outreach emails")
        print("="*70 + "\n")
        
        # Step 1: Get job details
        print("📝 STEP 1: JOB DETAILS")
        print("-" * 70)
        
        job_title = input("Job Title (e.g., 'AI Engineer'): ").strip()
        company = input("Company Name: ").strip()
        job_description = input("Brief Description (1-2 sentences): ").strip()
        contact_email = input("Contact Email (for call-to-action): ").strip()
        
        call_to_action = f"Interested? Email us at {contact_email} or comment below!"
        
        # Save workflow data
        self.workflow_data = {
            "job_title": job_title,
            "company": company,
            "job_description": job_description,
            "contact_email": contact_email,
            "start_time": datetime.now().isoformat()
        }
        
        # Step 2: Generate and post job
        print("\n" + "="*70)
        print("📝 STEP 2: GENERATE AND POST JOB")
        print("-" * 70)
        
        job_post_content = self.job_post_manager.generate_job_post(
            job_title, company, job_description, call_to_action
        )
        
        if not job_post_content:
            print("❌ Failed to generate job post")
            return
        
        confirm = input("\nPost this to LinkedIn? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("❌ Workflow cancelled")
            return
        
        post_url = self.job_post_manager.post_to_linkedin(job_post_content)
        
        if not post_url:
            print("❌ Failed to post job")
            return
        
        self.workflow_data['post_url'] = post_url
        
        # Step 3: Wait for comments
        print("\n" + "="*70)
        print("⏰ STEP 3: WAITING FOR COMMENTS")
        print("-" * 70)
        print("\n✅ Job posted successfully!")
        print(f"📱 Post URL: {post_url}")
        print("\n⏰ Wait for candidates to comment on your post...")
        print("💡 Tip: Share the post to get more visibility!")
        
        input("\nPress ENTER when you're ready to check comments...")
        
        # Step 4: Monitor comments
        print("\n" + "="*70)
        print("👀 STEP 4: MONITORING COMMENTS")
        print("-" * 70)
        
        comments = self.comment_monitor.extract_comments_from_post(post_url)
        
        if not comments:
            print("❌ No comments found")
            return
        
        # Step 5: Extract candidate info
        print("\n" + "="*70)
        print("📊 STEP 5: ANALYZING CANDIDATES")
        print("-" * 70)
        
        candidates = self.comment_monitor.extract_contact_info(comments)
        
        # Step 6: Send outreach emails
        print("\n" + "="*70)
        print("📧 STEP 6: OUTREACH EMAILS")
        print("-" * 70)
        
        self.outreach_manager.send_emails_to_candidates(
            candidates, job_title, company
        )
        
        # Step 7: Summary
        print("\n" + "="*70)
        print("✅ WORKFLOW COMPLETE!")
        print("="*70)
        
        total_comments = len(comments)
        candidates_with_email = len([c for c in candidates if c['emails']])
        contacted = len([c for c in candidates if c.get('contacted', False)])
        
        print(f"\n📊 SUMMARY:")
        print(f"   💬 Total Comments: {total_comments}")
        print(f"   👥 Candidates Identified: {len(candidates)}")
        print(f"   📧 Candidates with Email: {candidates_with_email}")
        print(f"   ✅ Emails Sent: {contacted}")
        
        print(f"\n💾 All data saved in: {DATA_DIR}")
        print(f"   - Job post: current_job_post.json")
        print(f"   - Comments: comments_*.json")
        print(f"   - Candidates: candidates.json")
        
        print("\n🎉 Happy hiring!")
    
    def run_monitoring_only(self):
        """Monitor existing job post and send emails"""
        print("\n" + "="*70)
        print("👀 MONITORING MODE - Check Existing Post")
        print("="*70)
        
        # Load existing job post
        post_file = DATA_DIR / "current_job_post.json"
        
        if post_file.exists():
            with open(post_file) as f:
                post_data = json.load(f)
            
            print(f"\n📱 Found existing post:")
            print(f"   URL: {post_data['url']}")
            print(f"   Posted: {post_data['timestamp']}")
            
            use_existing = input("\nUse this post? (yes/no): ").strip().lower()
            
            if use_existing == 'yes':
                post_url = post_data['url']
            else:
                post_url = input("Enter post URL: ").strip()
        else:
            post_url = input("Enter LinkedIn post URL to monitor: ").strip()
        
        # Get job details
        job_title = input("Job Title: ").strip()
        company = input("Company Name: ").strip()
        
        # Monitor and extract
        comments = self.comment_monitor.extract_comments_from_post(post_url)
        
        if comments:
            candidates = self.comment_monitor.extract_contact_info(comments)
            self.outreach_manager.send_emails_to_candidates(candidates, job_title, company)


def main():
    """Main entry point"""
    print("\n" + "="*70)
    print("🚀 LINKEDIN HIRING AUTOMATION")
    print("="*70)
    print("\nSelect mode:")
    print("1. Complete Workflow (Post job + Monitor + Email)")
    print("2. Monitor Existing Post (Skip posting)")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    workflow = HiringWorkflow()
    
    if choice == '1':
        workflow.run_complete_workflow()
    elif choice == '2':
        workflow.run_monitoring_only()
    elif choice == '3':
        print("Goodbye!")
        return
    else:
        print("Invalid choice")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

