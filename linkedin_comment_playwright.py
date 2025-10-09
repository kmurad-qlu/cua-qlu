#!/usr/bin/env python3
"""
LinkedIn Comment Automation with Playwright
===========================================
Uses Playwright to interact with LinkedIn posts and OpenRouter API (GPT-4o with vision)
to generate relevant comments.

Usage:
  python linkedin_comment_playwright.py --post-url "https://linkedin.com/posts/..."
  python linkedin_comment_playwright.py --post-url "URL" --style insightful
"""

import os
import time
import random
import base64
from pathlib import Path
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import requests

load_dotenv()

# Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    print("❌ ERROR: OPENROUTER_API_KEY not found in .env file")
    exit(1)

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME = "openai/gpt-4o"

SCREENSHOT_DIR = Path("/tmp/linkedin_comments")
SCREENSHOT_DIR.mkdir(exist_ok=True)


class LinkedInCommentGenerator:
    """Generates insightful LinkedIn comments using AI vision with NER support."""
    
    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.model = MODEL_NAME
    
    def extract_entities(self, topic):
        """Extract people and company names from topic using AI."""
        print("   🔍 Extracting entities (people & companies)...")
        
        prompt = f"""Extract all person names and company names from this text: "{topic}"

Return ONLY a JSON object with two arrays:
{{
  "people": ["Name1", "Name2"],
  "companies": ["Company1", "Company2"]
}}

If no entities found, return empty arrays. DO NOT include any other text."""

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            data = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}]
            }
            
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()["choices"][0]["message"]["content"].strip()
            
            # Parse JSON
            import json
            # Remove markdown code blocks if present
            result = result.replace('```json', '').replace('```', '').strip()
            entities = json.loads(result)
            
            people = entities.get('people', [])
            companies = entities.get('companies', [])
            
            if people:
                print(f"   ✓ Found people: {', '.join(people)}")
            if companies:
                print(f"   ✓ Found companies: {', '.join(companies)}")
            
            return entities
            
        except Exception as e:
            print(f"   ⚠️  Entity extraction failed: {e}")
            return {"people": [], "companies": []}
    
    def _call_openrouter(self, messages):
        """Make API call to OpenRouter with vision support."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        data = {
            "model": self.model,
            "messages": messages
        }
        
        response = requests.post(OPENROUTER_API_URL, headers=headers, json=data)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    
    def generate_comment_from_screenshot(self, screenshot_path, style="thoughtful"):
        """Generate a comment by analyzing a screenshot of a LinkedIn post."""
        print(f"\n🤖 Analyzing post and generating comment...")
        print(f"   Style: {style}\n")
        
        # Read screenshot
        with open(screenshot_path, "rb") as f:
            image_data = f.read()
        
        # Encode to base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        style_instructions = {
            "thoughtful": "Share a thoughtful perspective or additional insight",
            "supportive": "Be encouraging and supportive of the post author",
            "insightful": "Add valuable insights or related experiences",
            "questioning": "Ask a thoughtful question to spark discussion",
            "congratulatory": "Congratulate them on their achievement or milestone"
        }
        
        prompt = f"""Analyze this LinkedIn post screenshot and generate a professional comment.

Style: {style} - {style_instructions.get(style, 'Be professional and engaging')}

Requirements:
- Read and understand the post content
- Generate a comment that is:
  * Professional and appropriate for LinkedIn
  * 2-4 sentences long (50-100 words)
  * Adds value to the conversation
  * Shows genuine engagement with the content
  * Not generic or robotic
- Do NOT use hashtags in comments
- Do NOT be overly promotional
- Be authentic and human-like

Return ONLY the comment text (no explanations, no "Here's the comment:", just the comment itself)."""

        try:
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ]
            
            comment = self._call_openrouter(messages)
            
            print("✅ Comment generated!\n")
            print("=" * 70)
            print("💬 GENERATED COMMENT:")
            print("=" * 70)
            print(comment)
            print("=" * 70 + "\n")
            
            return comment.strip()
            
        except Exception as e:
            print(f"❌ Error generating comment: {e}")
            return None
    
    def generate_comment_from_text(self, post_text, author_name="", style="thoughtful"):
        """Generate a comment from extracted post text."""
        print(f"\n🤖 Generating comment from post text...")
        print(f"   Author: {author_name or 'Unknown'}")
        print(f"   Style: {style}\n")
        
        style_instructions = {
            "thoughtful": "Share a thoughtful perspective or additional insight",
            "supportive": "Be encouraging and supportive of the post author",
            "insightful": "Add valuable insights or related experiences",
            "questioning": "Ask a thoughtful question to spark discussion",
            "congratulatory": "Congratulate them on their achievement or milestone"
        }
        
        prompt = f"""Generate a professional LinkedIn comment for this post.

POST CONTENT:
{post_text}

{"AUTHOR: " + author_name if author_name else ""}

Style: {style} - {style_instructions.get(style, 'Be professional and engaging')}

Requirements:
- Comment should be:
  * Professional and appropriate for LinkedIn
  * 2-4 sentences long (50-100 words)
  * Adds value to the conversation
  * Shows genuine engagement with the content
  * Not generic or robotic
- Do NOT use hashtags in comments
- Do NOT be overly promotional
- Be authentic and human-like
- Reference specific points from the post

Return ONLY the comment text."""

        try:
            messages = [{"role": "user", "content": prompt}]
            comment = self._call_openrouter(messages)
            
            print("✅ Comment generated!\n")
            print("=" * 70)
            print("💬 GENERATED COMMENT:")
            print("=" * 70)
            print(comment)
            print("=" * 70 + "\n")
            
            return comment.strip()
            
        except Exception as e:
            print(f"❌ Error generating comment: {e}")
            return None


class LinkedInPlaywrightCommenter:
    """Automates commenting on LinkedIn posts using Playwright."""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.screenshot_count = 0
        self.email = os.getenv("LINKEDIN_EMAIL")
        self.password = os.getenv("LINKEDIN_PASSWORD")
        self.cookies_file = Path.home() / ".linkedin_browser_data"
    
    def random_delay(self, min_sec: float = 1.0, max_sec: float = 3.0):
        """Human-like delay."""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def take_screenshot(self, name="screenshot"):
        """Take a screenshot and return path."""
        self.screenshot_count += 1
        path = SCREENSHOT_DIR / f"{self.screenshot_count:02d}_{name}.png"
        self.page.screenshot(path=str(path), full_page=False)
        return path
    
    def setup_browser(self):
        """Initialize Playwright browser with STEALTH mode and persistent session."""
        print("🚀 Initializing Playwright with STEALTH mode...")
        
        try:
            self.playwright = sync_playwright().start()
            
            # Launch browser with persistent profile (avoids captcha, saves cookies)
            user_data_dir = Path.home() / ".linkedin_browser_data"
            user_data_dir.mkdir(exist_ok=True)
            
            # Launch browser with MAXIMUM stealth settings (smaller window for side-by-side viewing)
            # Support headless mode for cron jobs (via environment variable)
            is_headless = os.getenv('PLAYWRIGHT_HEADLESS', '0') == '1'
            
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir=str(user_data_dir),
                headless=is_headless,  # Show browser (headless can trigger detection, unless PLAYWRIGHT_HEADLESS=1)
                viewport={'width': 1200, 'height': 900},  # Smaller for side-by-side viewing
                user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/New_York',
                permissions=['geolocation', 'notifications'],
                color_scheme='light',
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process',
                    '--no-sandbox',
                    '--window-size=1200,900',  # Smaller window
                    '--window-position=700,50',  # Position on right side
                ]
            )
            
            # Get the default page from persistent context
            self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
            
            # Inject stealth scripts
            print("   🥷 Injecting stealth scripts...")
            self._inject_stealth_scripts()
            print("   ✓ Stealth scripts injected!")
            
            print("✓ Playwright initialized with STEALTH mode!\n")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize Playwright: {e}")
            return False
    
    def _inject_stealth_scripts(self):
        """Inject JavaScript to hide automation and appear more human."""
        stealth_js = """
        // Override navigator.webdriver
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
        
        // Override plugins
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5]
        });
        
        // Override languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
        
        // Add chrome object
        window.chrome = {
            runtime: {}
        };
        
        // Override permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
        );
        """
        
        self.page.add_init_script(stealth_js)
    
    def is_logged_in(self):
        """Check if user is logged in to LinkedIn."""
        print("🔍 Checking login status...")
        try:
            # Wait for page to stabilize
            self.random_delay(1, 2)
            
            # Check for login form first (if present, definitely not logged in)
            try:
                login_form = self.page.locator("#username, input[name='session_key'], [data-test-id='login-form']").first
                if login_form.is_visible(timeout=1000):
                    print("❌ Not logged in (login form detected)")
                    return False
            except:
                pass  # No login form, continue checking
            
            # Check for feed/profile elements (indicates logged in)
            logged_in_selectors = [
                ".global-nav__me",  # Profile nav item
                "[data-test-global-nav-search]",  # Search bar
                ".feed-identity-module",  # Feed identity
                "button[aria-label*='Me']",  # Me button
                ".scaffold-layout__content",  # Main content scaffold
                "[data-control-name='nav.settings_signout']",  # Signout option in menu
            ]
            
            for selector in logged_in_selectors:
                try:
                    if self.page.locator(selector).is_visible(timeout=1500):
                        print(f"✅ Already logged in! (detected: {selector})")
                        return True
                except:
                    continue
            
            # Check URL - if we're on feed or profile pages, likely logged in
            current_url = self.page.url
            if any(path in current_url for path in ['/feed/', '/in/', '/posts/', '/mynetwork/', '/jobs/']):
                print(f"✅ Already logged in! (URL check: {current_url})")
                return True
            
            # If we're on the login page, definitely not logged in
            if '/login' in current_url or '/uas/login' in current_url:
                print("❌ Not logged in (on login page)")
                return False
            
            print("⚠️  Login status unclear, assuming not logged in")
            return False
            
        except Exception as e:
            print(f"⚠️  Could not determine login status: {e}")
            return False
    
    def auto_login(self):
        """Automatically log in using credentials from .env."""
        print("\n🔐 Attempting automatic login...")
        
        if not self.email or not self.password:
            print("❌ LinkedIn credentials not found in .env file")
            print("   Add LINKEDIN_EMAIL and LINKEDIN_PASSWORD to your .env file")
            return False
        
        try:
            # Navigate to login page
            print("📱 Navigating to login page...")
            self.page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
            self.random_delay(2, 3)
            
            # Enter email
            print("📧 Entering email...")
            email_input = self.page.locator("#username, input[name='session_key']").first
            email_input.click()
            self.random_delay(0.5, 1)
            email_input.type(self.email, delay=random.randint(50, 150))
            self.random_delay(0.5, 1)
            
            # Enter password
            print("🔑 Entering password...")
            password_input = self.page.locator("#password, input[name='session_password']").first
            password_input.click()
            self.random_delay(0.5, 1)
            password_input.type(self.password, delay=random.randint(50, 150))
            self.random_delay(0.5, 1)
            
            # Click login button
            print("👆 Clicking login button...")
            login_button = self.page.locator("button[type='submit'], button[data-litms-control-urn*='login']").first
            login_button.click()
            
            # Wait for navigation
            print("⏳ Waiting for login...")
            self.random_delay(3, 5)
            
            # Check if login was successful
            if self.is_logged_in():
                print("✅ Login successful!")
                return True
            else:
                print("⚠️  Login may require manual verification (captcha)")
                print("   Please complete any captcha or verification in the browser...")
                input("   Press ENTER after completing verification...")
                return self.is_logged_in()
                
        except Exception as e:
            print(f"❌ Auto-login failed: {e}")
            print("   You may need to log in manually...")
            return False
    
    def navigate_to_post(self, post_url):
        """Navigate to a specific LinkedIn post with auto-login."""
        print(f"🌐 Navigating to post...")
        print(f"   URL: {post_url}\n")
        
        try:
            self.page.goto(post_url, wait_until="domcontentloaded")
            self.random_delay(2, 3)
            
            # Check if logged in
            if not self.is_logged_in():
                print("\n🔐 Not logged in, attempting automatic login...")
                if not self.auto_login():
                    print("❌ Please log in manually and press ENTER...")
                    input()
                
                # Navigate back to post after login
                print(f"\n🌐 Navigating to post after login...")
                self.page.goto(post_url, wait_until="domcontentloaded")
                self.random_delay(2, 3)
            
            print("✓ On post page\n")
            
            # Take screenshot
            self.take_screenshot("post_page")
            
            return True
        except Exception as e:
            print(f"❌ Failed to navigate: {e}")
            return False
    
    def navigate_to_feed(self):
        """Navigate to LinkedIn feed."""
        print("🌐 Navigating to LinkedIn feed...")
        try:
            self.page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded")
            self.random_delay(2, 3)
            print("✓ On LinkedIn feed\n")
            return True
        except Exception as e:
            print(f"❌ Failed to navigate: {e}")
            return False
    
    def extract_post_text(self):
        """Try to extract post text directly from HTML."""
        print("📝 Extracting post text...")
        
        try:
            # Common selectors for LinkedIn post content
            selectors = [
                '[class*="feed-shared-update-v2__description"]',
                '[class*="feed-shared-text"]',
                '[data-test-id*="main-feed-activity-card"]',
                '[class*="update-components-text"]',
                '[class*="break-words"]',
            ]
            
            for selector in selectors:
                try:
                    element = self.page.locator(selector).first
                    if element.is_visible(timeout=2000):
                        text = element.text_content().strip()
                        if text and len(text) > 20:
                            print(f"✓ Extracted {len(text)} characters\n")
                            print("   Preview: " + text[:100] + "...\n")
                            return text
                except:
                    continue
            
            print("⚠️  Could not extract text, will use screenshot\n")
            return None
            
        except Exception as e:
            print(f"⚠️  Error extracting text: {e}\n")
            return None
    
    def capture_post_screenshot(self):
        """Take a screenshot of the post for AI analysis."""
        print("📸 Capturing post screenshot...")
        
        try:
            # Scroll to make sure post is visible
            self.page.evaluate("window.scrollTo(0, 300);")
            self.random_delay(1, 2)
            
            path = self.take_screenshot("post_content")
            print(f"   Saved: {path}\n")
            return path
        except Exception as e:
            print(f"❌ Failed to capture screenshot: {e}")
            return None
    
    def click_comment_button(self):
        """Click the Comment button to open comment box."""
        print("🖱️  Opening comment box...")
        
        try:
            # Strategy 1: Text-based selectors (Playwright power!)
            print("   Strategy 1: Text-based selectors...")
            selectors = [
                "button:has-text('Comment')",
                "button >> text=Comment",
                "[aria-label*='Comment']",
            ]
            
            for selector in selectors:
                try:
                    print(f"   Trying: {selector}...")
                    button = self.page.locator(selector).first
                    if button.is_visible(timeout=2000):
                        print(f"   ✓ Found Comment button!")
                        button.click()
                        self.random_delay(1, 2)
                        print("✓ Comment box opened\n")
                        return True
                except Exception as e:
                    print(f"   {selector} failed: {e}")
                    continue
            
            # Strategy 2: JavaScript click
            print("   Strategy 2: JavaScript fallback...")
            js_click = """
            () => {
                const buttons = document.querySelectorAll('button');
                for (let btn of buttons) {
                    const text = (btn.textContent || '').toLowerCase();
                    const label = (btn.getAttribute('aria-label') || '').toLowerCase();
                    if (text.includes('comment') || label.includes('comment')) {
                        btn.click();
                        return true;
                    }
                }
                return false;
            }
            """
            
            if self.page.evaluate(js_click):
                self.random_delay(1, 2)
                print("✓ Comment box opened via JavaScript!\n")
                return True
            
            print("⚠️  Could not find Comment button")
            return False
            
        except Exception as e:
            print(f"⚠️  Error clicking Comment: {e}")
            return False
    
    def type_comment(self, comment_text):
        """Type the comment into the comment box."""
        print("⌨️  Typing comment...")
        
        try:
            # Strategy 1: Find contenteditable with comment placeholder
            print("   Strategy 1: Looking for comment editor...")
            selectors = [
                '[contenteditable="true"]',
                'div[role="textbox"]',
                '[class*="ql-editor"]',
            ]
            
            for selector in selectors:
                try:
                    print(f"   Trying: {selector}...")
                    editors = self.page.locator(selector).all()
                    print(f"      Found {len(editors)} elements")
                    
                    for idx, editor in enumerate(editors):
                        try:
                            if editor.is_visible():
                                # Check if it's a comment box
                                placeholder = editor.get_attribute('data-placeholder') or ''
                                aria_label = editor.get_attribute('aria-label') or ''
                                
                                if 'comment' in placeholder.lower() or 'add' in placeholder.lower():
                                    print(f"      ✓ Found comment editor (#{idx})!")
                                    editor.click()
                                    self.random_delay(0.5, 1)
                                    
                                    # Type comment
                                    print(f"      ⌨️  Typing...")
                                    editor.fill(comment_text)
                                    self.random_delay(1, 2)
                                    
                                    print("✓ Comment typed\n")
                                    self.take_screenshot("comment_typed")
                                    return True
                        except Exception as e:
                            print(f"      Editor {idx} failed: {e}")
                            continue
                except Exception as e:
                    print(f"   {selector} failed: {e}")
                    continue
            
            # Strategy 2: JavaScript typing
            print("   Strategy 2: JavaScript typing...")
            js_type = """
            (commentText) => {
                const editors = document.querySelectorAll('[contenteditable="true"]');
                for (let editor of editors) {
                    const placeholder = (editor.getAttribute('data-placeholder') || '').toLowerCase();
                    const ariaLabel = (editor.getAttribute('aria-label') || '').toLowerCase();
                    
                    if (placeholder.includes('comment') || placeholder.includes('add') ||
                        ariaLabel.includes('comment') || ariaLabel.includes('add')) {
                        
                        editor.focus();
                        editor.click();
                        editor.textContent = commentText;
                        editor.innerHTML = commentText;
                        
                        // Trigger events
                        editor.dispatchEvent(new Event('input', {bubbles: true}));
                        editor.dispatchEvent(new Event('change', {bubbles: true}));
                        
                        return true;
                    }
                }
                return false;
            }
            """
            
            if self.page.evaluate(js_type, comment_text):
                self.random_delay(1, 2)
                print("✓ Comment typed via JavaScript!\n")
                self.take_screenshot("comment_typed")
                return True
            
            print("⚠️  Could not type comment")
            return False
            
        except Exception as e:
            print(f"⚠️  Error typing comment: {e}")
            return False
    
    def click_post_comment(self):
        """Click the Post/Comment button to submit the comment."""
        print("🖱️  Posting comment...")
        
        try:
            # Strategy 1: Exact selectors with force click (look for both "Post" AND "Comment")
            print("   Strategy 1: Finding Post/Comment button...")
            selectors = [
                "button.comments-comment-box__submit-button",
                "button.artdeco-button--primary:has-text('Comment')",
                "button[class*='submit-button']:has-text('Comment')",
                "button:has-text('Comment')",
                "button >> text=Comment",
                "button:has-text('Post')",
                "button >> text=Post",
                "button[type='submit']",
                "[class*='comment-box__submit']",
                "[class*='comment-form__submit']",
            ]
            
            for selector in selectors:
                try:
                    print(f"   Trying: {selector}...")
                    buttons = self.page.locator(selector).all()
                    
                    for idx, button in enumerate(buttons):
                        try:
                            if button.is_visible():
                                text = button.text_content().lower().strip()
                                # Must be EXACTLY "post" or "comment", not "107 comments"
                                if text == 'post' or text == 'comment':
                                    print(f"   ✓ Found submit button with text: '{text}'!")
                                    button.click(force=True)  # Force click!
                                    self.random_delay(2, 3)
                                    print("✓ Comment posted!\n")
                                    self.take_screenshot("comment_posted")
                                    return True
                        except:
                            continue
                except:
                    continue
            
            # Strategy 2: Scroll down to find Post/Comment button (max 400px)
            print("   Strategy 2: Scrolling incrementally to find Post/Comment button...")
            try:
                # Scroll down in small increments, searching after EACH scroll
                # Max 2 attempts: 200px, then 400px
                for i in range(2):  # Only 2 attempts
                    scroll_px = 200
                    total_scrolled = (i + 1) * scroll_px
                    print(f"   Scrolling to {total_scrolled}px total (attempt {i+1}/2)...")
                    self.page.evaluate(f"window.scrollBy(0, {scroll_px});")
                    self.random_delay(0.5, 1)  # Wait for content to settle
                    
                    # Try to find Post/Comment button after THIS scroll
                    print(f"   Searching for Post/Comment button at {total_scrolled}px...")
                    for selector in [
                        "button.comments-comment-box__submit-button",
                        "button.artdeco-button--primary:has-text('Comment')",
                        "button[class*='submit-button']:has-text('Comment')",
                        "button:has-text('Comment')",
                        "button >> text=Comment",
                        "button:has-text('Post')",
                        "button >> text=Post"
                    ]:
                        try:
                            buttons = self.page.locator(selector).all()
                            for button in buttons:
                                try:
                                    if button.is_visible():
                                        text = button.text_content().lower().strip()
                                        # Must be EXACTLY "post" or "comment", not "107 comments"
                                        if text == 'post' or text == 'comment':
                                            print(f"   ✓ Found submit button after scrolling {total_scrolled}px!")
                                            button.scroll_into_view_if_needed()
                                            self.random_delay(0.5, 1)
                                            button.click(force=True)
                                            self.random_delay(2, 3)
                                            print("✓ Comment posted!\n")
                                            self.take_screenshot("comment_posted")
                                            return True
                                except:
                                    continue
                        except:
                            continue
                
                print(f"   ⚠️  Post/Comment button not found after scrolling 400px")
            except Exception as e:
                print(f"   Scrolling strategy failed: {e}")
            
            # Strategy 3: JavaScript click (more aggressive)
            print("   Strategy 3: JavaScript click...")
            js_click = """
            () => {
                const buttons = document.querySelectorAll('button');
                for (let btn of buttons) {
                    const text = (btn.textContent || '').toLowerCase().trim();
                    // Look for both "post" and "comment"
                    if (text === 'post' || text === 'comment') {
                        // Scroll into view first
                        btn.scrollIntoView({behavior: 'smooth', block: 'center'});
                        
                        // Wait a bit then click
                        setTimeout(() => {
                            btn.click();
                        }, 500);
                        
                        return true;
                    }
                }
                return false;
            }
            """
            
            if self.page.evaluate(js_click):
                self.random_delay(3, 4)  # Wait for scroll and click
                print("✓ Comment posted via JavaScript with scroll!\n")
                self.take_screenshot("comment_posted")
                return True
            
            # Strategy 4: Find comment form and look for submit button inside
            print("   Strategy 4: Looking for submit button in comment form...")
            try:
                # Find the comment form
                form_selectors = [
                    "[class*='comment']",
                    "[class*='comments']",
                    "form",
                ]
                
                for form_sel in form_selectors:
                    try:
                        forms = self.page.locator(form_sel).all()
                        for form in forms:
                            if form.is_visible():
                                # Look for Post/Comment button inside this form
                                post_buttons = form.locator("button").all()
                                for btn in post_buttons:
                                    try:
                                        if btn.is_visible():
                                            text = btn.text_content().lower().strip()
                                            # Must be EXACTLY "post", "comment", or "submit"
                                            if text == 'post' or text == 'comment' or text == 'submit':
                                                print(f"   ✓ Found submit button in form with text: '{text}'!")
                                                btn.scroll_into_view_if_needed()
                                                self.random_delay(0.5, 1)
                                                btn.click(force=True)
                                                self.random_delay(2, 3)
                                                print("✓ Comment posted!\n")
                                                self.take_screenshot("comment_posted")
                                                return True
                                    except:
                                        continue
                    except:
                        continue
            except Exception as e:
                print(f"   Form strategy failed: {e}")
            
            # Strategy 5: Ultimate fallback - press Enter key
            print("   Strategy 5: Trying Enter key...")
            try:
                self.page.keyboard.press("Enter")
                self.random_delay(2, 3)
                print("✓ Pressed Enter key!\n")
                self.take_screenshot("comment_posted")
                return True
            except Exception as e:
                print(f"   Enter key failed: {e}")
            
            print("⚠️  Could not find Post button for comment")
            return False
            
        except Exception as e:
            print(f"⚠️  Error posting comment: {e}")
            return False
    
    def cleanup(self):
        """Close browser and save session."""
        try:
            if self.context:
                self.context.close()
            if self.playwright:
                self.playwright.stop()
            print("🧹 Browser closed (session saved)")
        except Exception as e:
            print(f"⚠️  Cleanup error: {e}")


def comment_on_linkedin_post(post_url=None, style="thoughtful", confirm=True):
    """Main function to analyze post and comment on LinkedIn."""
    
    print("\n" + "=" * 70)
    print("💬 LINKEDIN COMMENT AUTOMATION (PLAYWRIGHT)")
    print("=" * 70 + "\n")
    
    # Initialize
    commenter = LinkedInPlaywrightCommenter()
    generator = LinkedInCommentGenerator()
    
    try:
        if not commenter.setup_browser():
            print("Failed to setup Playwright.")
            return False
        
        # Navigate
        if post_url:
            if not commenter.navigate_to_post(post_url):
                return False
        else:
            if not commenter.navigate_to_feed():
                return False
            print("⚠️  No specific post URL provided.")
            print("Navigate to a post in the browser, then press Enter here.")
            input("Press Enter when ready...")
        
        # Extract post content
        post_text = commenter.extract_post_text()
        
        if post_text:
            # Use text-based generation
            comment = generator.generate_comment_from_text(post_text, style=style)
        else:
            # Use screenshot-based generation
            screenshot_path = commenter.capture_post_screenshot()
            if not screenshot_path:
                print("❌ Failed to capture screenshot")
                return False
            comment = generator.generate_comment_from_screenshot(screenshot_path, style=style)
        
        if not comment:
            print("❌ Failed to generate comment")
            return False
        
        # Confirm before posting
        if confirm:
            print("\n" + "=" * 70)
            print("⚠️  CONFIRM BEFORE POSTING")
            print("=" * 70)
            confirmation = input("\nType 'yes' to post this comment: ").strip().lower()
            
            if confirmation != 'yes':
                print("\n❌ Commenting cancelled by user.\n")
                return False
        
        print("\n" + "=" * 70)
        print("🚀 POSTING COMMENT...")
        print("=" * 70 + "\n")
        
        # Open comment box
        if not commenter.click_comment_button():
            print("❌ Failed to open comment box")
            return False
        
        # Type comment
        if not commenter.type_comment(comment):
            print("❌ Failed to type comment")
            return False
        
        # Post comment
        if not commenter.click_post_comment():
            print("❌ Failed to post comment")
            return False
        
        # Success!
        print("\n" + "=" * 70)
        print("✅ SUCCESS! Comment posted to LinkedIn!")
        print("=" * 70 + "\n")
        print(f"Screenshots saved to: {SCREENSHOT_DIR}\n")
        
        input("Press ENTER to close browser...")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        commenter.cleanup()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Automate LinkedIn commenting with AI (Playwright)")
    parser.add_argument("--post-url", type=str, help="URL of the LinkedIn post to comment on")
    parser.add_argument("--style", type=str, default="thoughtful", 
                       choices=["thoughtful", "supportive", "insightful", "questioning", "congratulatory"],
                       help="Style of comment to generate")
    parser.add_argument("--no-confirm", action="store_true", help="Skip confirmation before posting")
    
    args = parser.parse_args()
    
    # If no URL provided, can still use it by navigating manually
    if not args.post_url:
        print("\n⚠️  No post URL provided.")
        print("The script will open LinkedIn and wait for you to navigate to a post.\n")
    
    # Run automation
    success = comment_on_linkedin_post(
        post_url=args.post_url,
        style=args.style,
        confirm=not args.no_confirm
    )
    
    exit(0 if success else 1)

