#!/usr/bin/env python3
"""
Email and Slack Automation Script - Playwright Version
Automatically sends emails from Gmail and messages from Slack using Playwright
"""

import os
import time
import json
import random
import asyncio
from datetime import datetime
from playwright.async_api import async_playwright

class EmailSlackAutomationPlaywright:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
    
    async def setup_browser(self):
        """Setup Playwright browser with debugging port"""
        self.playwright = await async_playwright().start()
        
        # Connect to existing Chrome browser
        try:
            self.browser = await self.playwright.chromium.connect_over_cdp("http://localhost:9222")
            print("🔗 Connected to existing Chrome session")
        except Exception as e:
            print(f"⚠️ Could not connect to existing Chrome: {e}")
            print("Starting new browser...")
            self.browser = await self.playwright.chromium.launch(headless=False)
        
        # Get the first page or create new one
        pages = self.browser.contexts[0].pages if self.browser.contexts else []
        if pages:
            self.page = pages[0]
        else:
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()
        
        # Handle redirects automatically
        print("🔗 Setting up automatic redirect handling...")
        await self.page.route("**/*", self.handle_redirects)
    
    async def handle_redirects(self, route):
        """Handle redirects automatically"""
        try:
            # Continue with the request
            await route.continue_()
        except Exception as e:
            print(f"⚠️ Redirect handling: {e}")
            await route.continue_()
    
    async def human_delay(self, min_delay=0.5, max_delay=2.0):
        """Add random human-like delays"""
        delay = random.uniform(min_delay, max_delay)
        await asyncio.sleep(delay)
    
    def get_user_input(self):
        """Get user input for automation actions"""
        print("\n" + "="*60)
        print("📧 EMAIL AND SLACK AUTOMATION (PLAYWRIGHT)")
        print("="*60)
        
        # Ask which actions to perform
        print("\n🎯 SELECT ACTIONS TO PERFORM:")
        print("1. Send Email")
        print("2. Send Slack Channel Message")
        print("3. Send Slack Direct Message (DM)")
        print("4. Send Email + Slack Channel Message")
        print("5. Send Email + Slack DM")
        print("6. Send All (Email + Slack Channel + Slack DM)")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        data = {'actions': choice}
        
        # Email details (if needed)
        if choice in ['1', '4', '5', '6']:
            print("\n📧 EMAIL DETAILS:")
            email_recipients = input("Enter email recipients (comma-separated): ").strip()
            email_subject = input("Enter email subject: ").strip()
            email_body = input("Enter email body: ").strip()
            
            data['email'] = {
                'recipients': email_recipients,
                'subject': email_subject,
                'body': email_body
            }
        
        # Slack Channel details (if needed)
        if choice in ['2', '4', '6']:
            print("\n💬 SLACK CHANNEL DETAILS:")
            slack_workspace = input("Enter Slack workspace URL (e.g., yourcompany.slack.com): ").strip()
            slack_channel = input("Enter Slack channel name (without #): ").strip()
            slack_message = input("Enter Slack channel message: ").strip()
            
            data['slack_channel'] = {
                'workspace': slack_workspace,
                'channel': slack_channel,
                'message': slack_message
            }
        
        # Slack DM details (if needed)
        if choice in ['3', '5', '6']:
            print("\n💬 SLACK DIRECT MESSAGE DETAILS:")
            slack_workspace = input("Enter Slack workspace URL (e.g., yourcompany.slack.com): ").strip()
            slack_user = input("Enter Slack username or display name to DM: ").strip()
            slack_message = input("Enter Slack DM message: ").strip()
            
            data['slack_dm'] = {
                'workspace': slack_workspace,
                'user': slack_user,
                'message': slack_message
            }
        
        return data
    
    async def send_gmail(self, email_data):
        """Send email via Gmail using Playwright"""
        print("\n📧 SENDING EMAIL VIA GMAIL...")
        print("-" * 40)
        
        try:
            # Navigate to Gmail
            print("Opening Gmail...")
            await self.page.goto("https://mail.google.com")
            await self.human_delay(2, 4)  # Human-like wait
            
            # Click Compose button (5 minute timeout for slow loading)
            print("Clicking Compose...")
            await self.page.click("//*[contains(text(), 'Compose') or @aria-label='Compose']", timeout=300000)  # 5 minutes
            await self.human_delay(1, 2)  # Human-like wait
            
            # Fill TO field
            print("Filling TO field...")
            to_field = await self.page.wait_for_selector("//*[@aria-label='To recipients']", timeout=300000)  # 5 minutes
            await to_field.click()
            await to_field.fill("")
            await to_field.type(email_data['recipients'])
            print(f"✓ TO: {email_data['recipients']}")
            
            # Wait for Gmail to process the email and show suggestions
            print("Waiting for Gmail to process recipient...")
            await asyncio.sleep(2)
            
            # Press Down arrow to select first suggestion (if any), then Enter to commit
            print("Selecting recipient suggestion...")
            try:
                await self.page.keyboard.press("ArrowDown")
                await asyncio.sleep(0.3)
                await self.page.keyboard.press("Enter")
                print("✓ Recipient committed")
                await asyncio.sleep(1)  # Wait for field to fully process
            except:
                print("No suggestion, trying Enter directly...")
                await self.page.keyboard.press("Enter")
                await asyncio.sleep(1)
            
            # NOW press TAB to move to Subject field
            print("Pressing TAB to move to Subject field...")
            await self.page.keyboard.press("Tab")
            await asyncio.sleep(1)  # Longer wait to ensure focus moved
            
            # Fill Subject (we already TAB'd into it above)
            print("Filling Subject...")
            subject_filled = False
            
            # We already pressed TAB above, so we should be in subject field now
            try:
                print("Typing subject into focused field...")
                await self.page.keyboard.type(email_data['subject'])
                print(f"✓ Subject: {email_data['subject']}")
                subject_filled = True
            except Exception as e:
                print(f"  Direct typing failed: {e}")
            
            # Strategy 2: If TAB didn't work, try direct field access
            if not subject_filled:
                subject_selectors = [
                    "input[name='subjectbox']",
                    "[aria-label='Subject']",
                    "//input[@name='subjectbox']",
                    "//input[@placeholder='Subject']",
                    "//*[@aria-label='Subject']"
                ]
                
                for idx, selector in enumerate(subject_selectors):
                    try:
                        print(f"Strategy 2.{idx+1}: Trying selector {selector}...")
                        subject_field = await self.page.wait_for_selector(selector, timeout=5000)
                        
                        # Use JavaScript to set value (bypasses ALL overlays)
                        await self.page.evaluate(f"""
                            (selector) => {{
                                let el = document.querySelector("{selector.replace('//', '').replace('*[@', '').replace(']', '')}");
                                if (!el) {{
                                    el = document.evaluate("{selector}", document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
                                }}
                                if (el) {{
                                    el.value = "{email_data['subject']}";
                                    el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                    el.dispatchEvent(new Event('change', {{ bubbles: true }}));
                                    return true;
                                }}
                                return false;
                            }}
                        """, selector)
                        
                        print(f"✓ Subject (via JS): {email_data['subject']}")
                        subject_filled = True
                        break
                    except Exception as e:
                        if idx < len(subject_selectors) - 1:
                            print(f"  Failed, trying next...")
                            continue
            
            if not subject_filled:
                print("⚠️ Could not fill subject, will try after body...")
            
            # Wait to ensure Subject is fully processed
            await asyncio.sleep(1)
            
            # Fill Message Body by TAB from Subject
            print("Pressing TAB to move to Body field...")
            await self.page.keyboard.press("Tab")
            await asyncio.sleep(1)  # Longer wait to ensure focus moved to body
            
            print("Filling Message Body...")
            message_filled = False
            
            # We already TAB'd into body, just type
            try:
                print("Typing body into focused field...")
                await self.page.keyboard.type(email_data['body'])
                print(f"✓ Body: {email_data['body'][:50]}...")
                message_filled = True
            except Exception as e:
                print(f"  Direct typing failed: {e}")
            
            # Strategy 2: If TAB didn't work, try direct field access
            if not message_filled:
                selectors = [
                    "div[aria-label='Message Body']",
                    "div[contenteditable='true']",
                    "div[role='textbox']",
                    "//div[@aria-label='Message Body']",
                    "//div[@contenteditable='true']",
                    "//div[@role='textbox']"
                ]
                
                for idx, selector in enumerate(selectors):
                    try:
                        print(f"Strategy 2.{idx+1}: Trying selector {selector}...")
                        message_area = await self.page.wait_for_selector(selector, timeout=5000)
                        
                        # Force click to focus
                        await message_area.click(force=True)
                        await asyncio.sleep(0.5)
                        
                        # Type using keyboard (most reliable for contenteditable)
                        await self.page.keyboard.type(email_data['body'])
                        
                        # Verify content
                        await asyncio.sleep(0.5)
                        content = await message_area.inner_text()
                        if len(content.strip()) > 10:
                            print(f"✓ Body: {content[:50]}...")
                            message_filled = True
                            break
                    except Exception as e:
                        if idx < len(selectors) - 1:
                            print(f"  Failed, trying next...")
                            continue
                        else:
                            print(f"  All selectors failed: {e}")
                    continue
            
            if not message_filled:
                print("❌ Could not fill message body")
                return False
            
            await asyncio.sleep(2)
            
            # Send the email
            print("Sending email...")
            send_button = await self.page.wait_for_selector("//*[@aria-label='Send']", timeout=300000)  # 5 minutes
            await send_button.click()
            print("✅ Email sent successfully!")
            
            return True
            
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False
    
    async def send_slack_message(self, slack_data):
        """Send message via Slack Channel using Playwright - With channel verification"""
        print("\n💬 SENDING SLACK CHANNEL MESSAGE...")
        print("-" * 40)
        
        try:
            # Navigate to Slack
            workspace_url = f"https://{slack_data['workspace']}"
            print(f"Opening Slack workspace: {workspace_url}")
            await self.page.goto(workspace_url)
            
            # Human-like wait
            print("Waiting for Slack to load...")
            await asyncio.sleep(3)
            
            # Navigate to the specific channel
            print(f"Navigating to channel: #{slack_data['channel']}")
            
            # Method 1: Use Ctrl+K to open channel switcher
            try:
                print("Using Ctrl+K to open channel switcher...")
                await self.page.keyboard.press("Control+k")
                await asyncio.sleep(2)
                
                # Find the channel switcher input field
                print("Looking for channel switcher input...")
                channel_input = await self.page.wait_for_selector("//input[@placeholder*='channel' or @placeholder*='search' or @data-qa='channel_selector_input']")
                
                # Clear and type channel name
                await channel_input.fill("")
                await asyncio.sleep(0.5)
                
                print(f"Typing channel name: #{slack_data['channel']}")
                await channel_input.type(f"#{slack_data['channel']}")
                await asyncio.sleep(2)  # Wait for suggestions
                
                # Look for channel suggestion and click it
                print("Looking for channel suggestion...")
                try:
                    channel_suggestion = await self.page.wait_for_selector(f"//*[contains(text(), '{slack_data['channel']}') or contains(@aria-label, '{slack_data['channel']}')]", timeout=5000)
                    await channel_suggestion.click()
                    print("✓ Channel selected from suggestions")
                except:
                    print("No suggestion found, pressing Enter...")
                    await channel_input.press("Enter")
                
                await asyncio.sleep(3)  # Wait for channel to open
                print("✓ Channel opened successfully")
                
            except Exception as e:
                print(f"⚠️ Ctrl+K method failed: {e}")
                
                # Method 2: Try direct URL navigation
                try:
                    print("Trying direct URL navigation...")
                    channel_url = f"{workspace_url}/channels/{slack_data['channel']}"
                    print(f"Navigating to: {channel_url}")
                    
                    # Navigate with redirect handling
                    response = await self.page.goto(channel_url, wait_until="networkidle")
                    print(f"Navigation response: {response.status}")
                    
                    # Wait for page to load and handle any redirects
                    await asyncio.sleep(3)
                    
                    # Check if we're actually in the channel
                    current_url = self.page.url
                    print(f"Current URL after navigation: {current_url}")
                    
                    if slack_data['channel'] in current_url or "channels" in current_url:
                        print("✓ Channel opened via direct URL")
                    else:
                        print(f"⚠️ URL redirected to: {current_url}")
                        print("This might be due to redirect permissions - continuing anyway...")
                        
                except Exception as url_e:
                    print(f"❌ Direct URL navigation failed: {url_e}")
                    print("❌ All channel navigation methods failed")
                    return False
            
            # CRITICAL: Verify we're in the correct channel
            print(f"🔍 VERIFYING: Checking if we're in the correct channel: #{slack_data['channel']}")
            
            # Check for channel name in various places
            channel_verified = False
            verification_methods = [
                f"//*[contains(text(), '#{slack_data['channel']}')]",
                f"//*[contains(text(), '{slack_data['channel']}')]",
                f"//*[contains(@aria-label, '#{slack_data['channel']}')]",
                f"//*[contains(@aria-label, '{slack_data['channel']}')]",
                "//*[contains(@class, 'c-virtual_list__item')]//*[contains(text(), '#')]",
                "//*[@data-qa='channel_name']"
            ]
            
            for i, selector in enumerate(verification_methods):
                try:
                    print(f"Trying verification method {i+1}: {selector}")
                    element = await self.page.wait_for_selector(selector, timeout=3000)
                    element_text = await element.inner_text()
                    print(f"Found element with text: '{element_text}'")
                    
                    if slack_data['channel'] in element_text or f"#{slack_data['channel']}" in element_text:
                        print(f"✅ VERIFIED: We're in the correct channel: #{slack_data['channel']}")
                        channel_verified = True
                        break
                    else:
                        print(f"⚠️ Channel name mismatch. Expected: #{slack_data['channel']}, Found: {element_text}")
                        
                except Exception as e:
                    print(f"Verification method {i+1} failed: {e}")
                    continue
            
            # If verification failed, ask user to confirm
            if not channel_verified:
                print(f"⚠️ Could not automatically verify channel: #{slack_data['channel']}")
                print("Please check if you're in the correct channel.")
                user_confirm = input(f"Are you in channel #{slack_data['channel']}? (y/n): ").strip().lower()
                if user_confirm != 'y':
                    print("❌ Channel verification failed. Please navigate to the correct channel.")
                    return False
                else:
                    print("✅ User confirmed correct channel")
            
            # Clear any existing content and type the message
            print("Clearing any existing content...")
            await self.page.keyboard.press("Control+a")
            await asyncio.sleep(0.2)
            await self.page.keyboard.press("Delete")
            await asyncio.sleep(0.5)
            
            # Type the message directly
            print("Typing channel message...")
            print(f"Message: '{slack_data['message']}'")
            
            # Type character by character for human-like behavior
            for char in slack_data['message']:
                await self.page.keyboard.type(char)
                await asyncio.sleep(0.05)  # Human-like typing speed
            
            print(f"✓ Channel message typed: {slack_data['message']}")
            await asyncio.sleep(1)
            
            # Send the message
            print("Sending channel message...")
            await self.page.keyboard.press("Enter")
            print("✅ Slack channel message sent successfully!")
            
            return True
            
        except Exception as e:
            print(f"❌ Error sending Slack channel message: {e}")
            return False
    
    async def send_slack_dm(self, slack_data):
        """Send direct message via Slack using Playwright - Simplified approach"""
        print("\n💬 SENDING SLACK DIRECT MESSAGE...")
        print("-" * 40)
        
        try:
            # Navigate to Slack
            workspace_url = f"https://{slack_data['workspace']}"
            print(f"Opening Slack workspace: {workspace_url}")
            await self.page.goto(workspace_url)
            
            # Human-like wait
            print("Waiting for Slack to load...")
            await asyncio.sleep(3)
            
            print(f"Attempting to open DM with: {slack_data['user']}")
            print("Please manually navigate to the DM with this user in Slack")
            print("The script will wait for you to open the DM...")
            
            # Wait for user to manually navigate to DM
            input("Press Enter when you have opened the DM with the user...")
            
            # Clear any existing content and type the message
            print("Clearing any existing content...")
            await self.page.keyboard.press("Control+a")
            await asyncio.sleep(0.2)
            await self.page.keyboard.press("Delete")
            await asyncio.sleep(0.5)
            
            # Type the message directly
            print("Typing DM message...")
            print(f"Message: '{slack_data['message']}'")
            
            # Type character by character for human-like behavior
            for char in slack_data['message']:
                await self.page.keyboard.type(char)
                await asyncio.sleep(0.05)  # Human-like typing speed
            
            print(f"✓ DM message typed: {slack_data['message']}")
            await asyncio.sleep(1)
            
            # Send the message
            print("Sending DM...")
            await self.page.keyboard.press("Enter")
            print("✅ Slack DM sent successfully!")
            
            return True
            
        except Exception as e:
            print(f"❌ Error sending Slack DM: {e}")
            return False
    
    async def run_automation(self):
        """Main automation function"""
        try:
            # Get user input
            data = self.get_user_input()
            choice = data['actions']
            success_count = 0
            
            # Execute selected actions
            if choice in ['1', '4', '5', '6']:  # Email actions
                if await self.send_gmail(data['email']):
                    success_count += 1
            
            if choice in ['2', '4', '6']:  # Slack Channel actions
                if await self.send_slack_message(data['slack_channel']):
                    success_count += 1
            
            if choice in ['3', '5', '6']:  # Slack DM actions
                if await self.send_slack_dm(data['slack_dm']):
                    success_count += 1
            
            # Summary
            print("\n" + "="*60)
            print("📊 AUTOMATION SUMMARY")
            print("="*60)
            print(f"✅ Successfully completed {success_count} task(s)")
            
            if choice in ['1', '4', '5', '6']:
                print(f"📧 Email sent to: {data['email']['recipients']}")
            if choice in ['2', '4', '6']:
                print(f"💬 Slack channel message sent to: #{data['slack_channel']['channel']}")
            if choice in ['3', '5', '6']:
                print(f"💬 Slack DM sent to: {data['slack_dm']['user']}")
            
        except Exception as e:
            print(f"❌ Automation failed: {e}")
            import traceback
            traceback.print_exc()
    
    async def close(self):
        """Close the browser"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

async def main():
    """Main function"""
    print("🚀 Starting Email and Slack Automation (Playwright)...")
    print("Make sure Chrome is running with debugging port 9222")
    print("You can start Chrome with: chrome.exe --remote-debugging-port=9222")
    
    automation = EmailSlackAutomationPlaywright()
    
    try:
        await automation.setup_browser()
        await automation.run_automation()
    finally:
        input("\nPress Enter to close the browser...")
        await automation.close()

if __name__ == "__main__":
    asyncio.run(main())
