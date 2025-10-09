#!/usr/bin/env python3
"""
LinkedIn Automation with Playwright (Shadow DOM Compatible!)
Playwright can handle Shadow DOM and modern web apps much better than Selenium.
"""

import os
import time
import random
from pathlib import Path
from dotenv import load_dotenv
import requests
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

load_dotenv()

SCREENSHOT_DIR = Path("/tmp/linkedin_screenshots")
SCREENSHOT_DIR.mkdir(exist_ok=True)

class LinkedInContentGenerator:
    """Generate LinkedIn post content using AI."""
    
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = "openai/gpt-4o"
    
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
            
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data
            )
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
    
    def generate_post(self, topic, tone="professional", length="short"):
        """Generate a LinkedIn post with smart entity detection."""
        print(f"\n🤖 Generating post about: {topic}")
        
        # Extract entities first
        entities = self.extract_entities(topic)
        
        # Build entity instruction for prompt
        entity_instruction = ""
        if entities['people'] or entities['companies']:
            entity_instruction = "\n\nIMPORTANT - Entity Tagging:"
            if entities['people']:
                entity_instruction += f"\n- When mentioning these people, keep their FULL NAMES exactly as written: {', '.join(entities['people'])}"
                entity_instruction += "\n  (LinkedIn will auto-suggest tagging them)"
            if entities['companies']:
                entity_instruction += f"\n- When mentioning these companies, keep their EXACT NAMES: {', '.join(entities['companies'])}"
                entity_instruction += "\n  (LinkedIn will auto-suggest tagging them)"
        
        prompt = f"""Generate a LinkedIn post about: "{topic}"

Requirements:
- Tone: {tone}
- Length: {length} (short=100-150 words)
- Include relevant emojis (2-4 emojis to make it engaging) 🚀
- Include 3-5 hashtags
- Professional and engaging
- Start with a hook
- End with a question{entity_instruction}

Return ONLY the post content."""

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            data = {
                "model": self.model,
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
            print("📝 GENERATED POST:")
            print("="*70)
            print(content)
            print("="*70 + "\n")
            
            # Return both content and entities
            return content, entities
            
        except Exception as e:
            print(f"❌ Error generating post: {e}")
            return None, {"people": [], "companies": []}


class LinkedInPlaywrightBot:
    """LinkedIn automation using Playwright."""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.email = os.getenv("LINKEDIN_EMAIL")
        self.password = os.getenv("LINKEDIN_PASSWORD")
        self.cookies_file = Path.home() / ".linkedin_cookies.json"
    
    def random_delay(self, min_sec=1, max_sec=3):
        """Human-like delay."""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def setup_browser(self):
        """Initialize Playwright browser with FULL stealth & anti-detection."""
        print("🚀 Initializing Playwright with STEALTH mode...")
        
        try:
            self.playwright = sync_playwright().start()
            
            # Launch browser with persistent profile (avoids captcha)
            user_data_dir = Path.home() / ".linkedin_browser_data"
            user_data_dir.mkdir(exist_ok=True)
            
            # Launch browser with MAXIMUM stealth settings (smaller window for side-by-side viewing)
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir=str(user_data_dir),
                headless=False,  # Show browser (headless can trigger detection)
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
                    '--disable-setuid-sandbox',
                    '--disable-accelerated-2d-canvas',
                    '--disable-gpu',
                    '--window-size=1200,900',  # Smaller window
                    '--window-position=700,50',  # Position on right side
                    '--disable-background-timer-throttling',
                    '--disable-backgrounding-occluded-windows',
                    '--disable-breakpad',
                    '--disable-component-extensions-with-background-pages',
                    '--disable-extensions',
                    '--disable-features=TranslateUI,BlinkGenPropertyTrees',
                    '--disable-ipc-flooding-protection',
                    '--disable-renderer-backgrounding',
                    '--enable-features=NetworkService,NetworkServiceInProcess',
                    '--force-color-profile=srgb',
                    '--hide-scrollbars',
                    '--metrics-recording-only',
                    '--mute-audio',
                    '--no-first-run',
                    '--no-default-browser-check',
                    '--no-pings',
                    '--password-store=basic',
                    '--use-mock-keychain',
                    '--disable-blink-features=AutomationControlled'
                ]
            )
            
            # Get first page or create new one
            if len(self.context.pages) > 0:
                self.page = self.context.pages[0]
            else:
                self.page = self.context.new_page()
            
            # Inject stealth scripts to hide automation
            self._inject_stealth_scripts()
            
            print("✓ Playwright initialized with STEALTH mode!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize Playwright: {e}")
            return False
    
    def _inject_stealth_scripts(self):
        """Inject JavaScript to hide automation and bypass detection."""
        print("   🥷 Injecting stealth scripts...")
        
        stealth_js = """
        // Override navigator.webdriver
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
        
        // Override plugins to look real
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5]
        });
        
        // Override languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
        
        // Override chrome object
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
        
        // Randomize canvas fingerprint
        const originalToDataURL = HTMLCanvasElement.prototype.toDataURL;
        HTMLCanvasElement.prototype.toDataURL = function(type) {
            const shift = Math.floor(Math.random() * 10) - 5;
            const context = this.getContext('2d');
            const imageData = context.getImageData(0, 0, this.width, this.height);
            for (let i = 0; i < imageData.data.length; i += 4) {
                imageData.data[i] = imageData.data[i] + shift;
            }
            context.putImageData(imageData, 0, 0);
            return originalToDataURL.apply(this, arguments);
        };
        
        // Override battery API
        Object.defineProperty(navigator, 'getBattery', {
            get: () => () => Promise.resolve({
                charging: true,
                chargingTime: 0,
                dischargingTime: Infinity,
                level: 1
            })
        });
        
        // Add realistic connection
        Object.defineProperty(navigator, 'connection', {
            get: () => ({
                effectiveType: '4g',
                rtt: 50,
                downlink: 10,
                saveData: false
            })
        });
        
        // Override hardware concurrency
        Object.defineProperty(navigator, 'hardwareConcurrency', {
            get: () => 8
        });
        
        // Override device memory
        Object.defineProperty(navigator, 'deviceMemory', {
            get: () => 8
        });
        
        console.log('🥷 Stealth mode activated');
        """
        
        try:
            self.context.add_init_script(stealth_js)
            print("   ✓ Stealth scripts injected!")
        except Exception as e:
            print(f"   ⚠️  Stealth injection warning: {e}")
    
    def navigate_to_linkedin(self):
        """Navigate to LinkedIn."""
        print("\n📱 Navigating to LinkedIn...")
        try:
            self.page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded")
            self.random_delay(2, 3)
            print("✓ LinkedIn loaded!")
            
            # Save screenshot
            screenshot_path = SCREENSHOT_DIR / "01_linkedin_feed.png"
            self.page.screenshot(path=str(screenshot_path), full_page=False)
            print(f"📸 Screenshot: {screenshot_path}")
            
            return True
        except Exception as e:
            print(f"❌ Failed to navigate: {e}")
            return False
    
    def is_logged_in(self):
        """Check if user is already logged in."""
        try:
            # Check for feed elements (means logged in)
            feed_selectors = [
                '[aria-label="Start a post"]',
                '[class*="share-box"]',
                'button:has-text("Start a post")',
            ]
            
            for selector in feed_selectors:
                try:
                    if self.page.locator(selector).count() > 0:
                        print("✅ Already logged in!")
                        return True
                except:
                    continue
            
            # Check for login form (means NOT logged in)
            login_selectors = [
                'input[name="session_key"]',
                'input[id="username"]',
                'form[action*="login"]',
            ]
            
            for selector in login_selectors:
                try:
                    if self.page.locator(selector).count() > 0:
                        print("❌ Not logged in")
                        return False
                except:
                    continue
            
            # Default to not logged in
            return False
            
        except Exception as e:
            print(f"⚠️  Could not determine login status: {e}")
            return False
    
    def auto_login(self):
        """Automatically login to LinkedIn."""
        if not self.email or not self.password:
            print("❌ No credentials found in .env file!")
            print("   Add LINKEDIN_EMAIL and LINKEDIN_PASSWORD to .env")
            return False
        
        print("\n🔐 Attempting automatic login...")
        print(f"   Email: {self.email}")
        
        try:
            # Go to login page
            self.page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
            self.random_delay(2, 3)
            
            # Enter email (try multiple selectors) with HUMAN-LIKE typing
            print("   Entering email with human-like behavior...")
            email_selectors = ['input[name="session_key"]', 'input[id="username"]', 'input[type="text"]']
            for selector in email_selectors:
                try:
                    email_input = self.page.locator(selector).first
                    if email_input.is_visible():
                        self._human_like_typing(email_input, self.email)
                        break
                except:
                    continue
            
            # Enter password with HUMAN-LIKE typing
            print("   Entering password with human-like behavior...")
            password_selectors = ['input[name="session_password"]', 'input[id="password"]', 'input[type="password"]']
            for selector in password_selectors:
                try:
                    password_input = self.page.locator(selector).first
                    if password_input.is_visible():
                        self._human_like_typing(password_input, self.password)
                        break
                except:
                    continue
            
            # Click login button
            print("   Clicking login button...")
            login_button_selectors = [
                'button[type="submit"]',
                'button:has-text("Sign in")',
                'button[data-litms-control-urn*="login"]',
            ]
            for selector in login_button_selectors:
                try:
                    button = self.page.locator(selector).first
                    if button.is_visible():
                        button.click()
                        break
                except:
                    continue
            
            # Wait for navigation (or captcha)
            print("   Waiting for login to complete...")
            self.random_delay(3, 5)
            
            # Check for captcha FIRST
            self._detect_and_handle_captcha()
            
            # Check if login was successful
            current_url = self.page.url
            if "feed" in current_url or "mynetwork" in current_url:
                print("✅ Login successful!")
                
                # Save screenshot
                screenshot_path = SCREENSHOT_DIR / "login_success.png"
                self.page.screenshot(path=str(screenshot_path))
                
                return True
            elif "challenge" in current_url or "checkpoint" in current_url:
                # Captcha handler already dealt with this
                return True
            else:
                # Wait a bit more (sometimes redirects are slow)
                self.random_delay(2, 3)
                current_url = self.page.url
                
                if "feed" in current_url or "mynetwork" in current_url:
                    print("✅ Login successful (after delay)!")
                    return True
                
                print(f"⚠️  Login may have failed. Current URL: {current_url}")
                print("   You may need to log in manually...")
                input("   Press ENTER after you've logged in...")
                return True
                
        except Exception as e:
            print(f"❌ Auto-login failed: {e}")
            print("   Please log in manually...")
            input("   Press ENTER after you've logged in...")
            return True
    
    def _simulate_human_mouse_movement(self, x, y):
        """Simulate human-like mouse movement to coordinates."""
        try:
            # Move mouse in a curved path (more human-like)
            steps = random.randint(10, 20)
            current_x, current_y = 0, 0
            
            for step in range(steps):
                progress = step / steps
                # Add some randomness to path
                noise_x = random.randint(-5, 5)
                noise_y = random.randint(-5, 5)
                
                target_x = int(current_x + (x - current_x) * progress) + noise_x
                target_y = int(current_y + (y - current_y) * progress) + noise_y
                
                self.page.mouse.move(target_x, target_y)
                time.sleep(random.uniform(0.01, 0.03))
        except:
            pass
    
    def _human_like_typing(self, element, text):
        """Type text with human-like delays and occasional mistakes."""
        try:
            element.click()
            self.random_delay(0.3, 0.7)
            
            for i, char in enumerate(text):
                # Random delay between keystrokes
                delay = random.uniform(0.05, 0.15)
                
                # Occasionally pause (thinking)
                if random.random() < 0.05:
                    time.sleep(random.uniform(0.3, 0.8))
                
                # Type character
                element.type(char, delay=int(delay * 1000))
                
                # Occasionally make a typo and correct it
                if random.random() < 0.02 and i < len(text) - 1:
                    wrong_char = random.choice('abcdefghijklmnopqrstuvwxyz')
                    element.type(wrong_char, delay=100)
                    time.sleep(random.uniform(0.1, 0.3))
                    self.page.keyboard.press('Backspace')
                    time.sleep(random.uniform(0.1, 0.2))
            
            self.random_delay(0.2, 0.5)
        except Exception as e:
            print(f"   ⚠️  Human typing failed, using fallback: {e}")
            element.fill(text)
    
    def _detect_and_handle_captcha(self):
        """Detect captcha and handle it intelligently."""
        print("   🔍 Checking for captcha...")
        
        try:
            # Check current URL for captcha indicators
            current_url = self.page.url
            
            if any(word in current_url.lower() for word in ['challenge', 'checkpoint', 'verify', 'captcha']):
                print("   ⚠️  CAPTCHA DETECTED!")
                print("   🤖 Attempting intelligent bypass...")
                
                # Wait for network to be idle (captcha might be loading)
                try:
                    self.page.wait_for_load_state('networkidle', timeout=5000)
                except:
                    pass
                
                # Take screenshot for debugging
                screenshot_path = SCREENSHOT_DIR / "captcha_detected.png"
                self.page.screenshot(path=str(screenshot_path))
                print(f"   📸 Captcha screenshot: {screenshot_path}")
                
                # Strategy 1: Wait and retry (sometimes captcha disappears)
                print("   Strategy 1: Waiting for captcha to resolve...")
                self.random_delay(3, 5)
                
                # Check if captcha is gone
                new_url = self.page.url
                if not any(word in new_url.lower() for word in ['challenge', 'checkpoint', 'verify', 'captcha']):
                    print("   ✅ Captcha resolved automatically!")
                    return True
                
                # Strategy 2: Look for iframe captcha
                print("   Strategy 2: Checking for iframe captcha...")
                frames = self.page.frames
                for frame in frames:
                    try:
                        frame_url = frame.url
                        if 'recaptcha' in frame_url or 'captcha' in frame_url:
                            print(f"   Found captcha frame: {frame_url}")
                            # Let user solve it
                            print("\n" + "="*70)
                            print("   ⚠️  CAPTCHA REQUIRES MANUAL COMPLETION")
                            print("="*70)
                            print("   Please complete the captcha in the browser window.")
                            input("   Press ENTER after completing captcha...")
                            
                            # Wait for page to update
                            self.random_delay(2, 3)
                            return True
                    except:
                        continue
                
                # Strategy 3: Manual intervention
                print("\n" + "="*70)
                print("   ⚠️  PLEASE COMPLETE CAPTCHA MANUALLY")
                print("="*70)
                print("   The browser window is open.")
                print("   Complete the captcha/verification.")
                input("   Press ENTER when done...")
                
                return True
            
            print("   ✓ No captcha detected")
            return True
            
        except Exception as e:
            print(f"   ⚠️  Captcha detection error: {e}")
            return True
    
    def find_and_click_start_post(self):
        """Find and click 'Start a post' button."""
        print("\n🖱️  Finding 'Start a post' button...")
        
        # Strategy 1: Try SPECIFIC share box at top of feed (not posts!)
        print("   Strategy 1: Click share box at TOP of feed...")
        try:
            # Look for share box with position check (must be near top)
            specific_selectors = [
                "[class*='share-box']",  # LinkedIn's share box
                "[class*='share-creation']",  # Share creation
                "button[aria-label*='Start a post']",  # Aria label
            ]
            
            for selector in specific_selectors:
                try:
                    elements = self.page.locator(selector).all()
                    for elem in elements:
                        try:
                            # Check position - must be in top 400px
                            box = elem.bounding_box()
                            if box and box['y'] < 400:  # Top of feed
                                print(f"   Found share box at y={box['y']}: {selector}")
                                elem.click()
                                
                                # Wait for modal
                                print(f"   Waiting for modal...")
                                try:
                                    self.page.wait_for_selector("[role='dialog']", timeout=10000, state='visible')
                                    print(f"   ✓ Modal opened!")
                                    self.random_delay(1, 2)
                                    screenshot_path = SCREENSHOT_DIR / "02_modal_opened.png"
                                    self.page.screenshot(path=str(screenshot_path), full_page=False)
                                    print(f"   📸 Screenshot: {screenshot_path}")
                                    return True
                                except:
                                    print(f"   ⚠️ Modal didn't appear, trying next...")
                                    continue
                        except:
                            continue
                except:
                    continue
        except Exception as e:
            print(f"   Strategy 1 error: {e}")
        
        # Strategy 2: Try text selectors
        print("   Strategy 2: Text-based selectors...")
        selectors = [
            "text=Start a post",
            "p:has-text('Start a post')",
            "//p[text()='Start a post']",
        ]
        
        for selector in selectors:
            try:
                print(f"   Trying: {selector[:60]}...")
                button = self.page.locator(selector).first
                
                if button.is_visible(timeout=2000):
                    print(f"   ✓ Found text element!")
                    # Try clicking the parent instead
                    parent_script = """
                    (element) => {
                        // Click the parent container
                        let parent = element.parentElement;
                        while (parent) {
                            if (parent.classList.contains('share-box') ||
                                parent.classList.contains('share-creation') ||
                                parent.getAttribute('role') === 'button') {
                                parent.click();
                                return true;
                            }
                            parent = parent.parentElement;
                        }
                        // Fallback: click the element itself
                        element.click();
                        return true;
                    }
                    """
                    button.evaluate(parent_script)
                    
                    # Wait for modal to appear (with longer timeout!)
                    print(f"   Waiting for modal to open...")
                    try:
                        self.page.wait_for_selector("[role='dialog']", timeout=10000, state='visible')
                        print(f"   ✓ Modal opened!")
                        self.random_delay(1, 2)
                        screenshot_path = SCREENSHOT_DIR / "02_modal_opened.png"
                        self.page.screenshot(path=str(screenshot_path), full_page=False)
                        print(f"   📸 Screenshot: {screenshot_path}")
                        return True
                    except:
                        print(f"   ⚠️ Modal didn't appear, trying next strategy...")
                        continue
            except Exception as e:
                print(f"   Selector failed: {e}")
                continue
        
        # Strategy 3: JavaScript aggressive click
        print("   Strategy 3: JavaScript click on Start a post area...")
        try:
            js_click = """
            () => {
                // Find the "Start a post" area and click it
                const elements = document.querySelectorAll('*');
                for (let elem of elements) {
                    const text = elem.textContent || '';
                    if (text.includes('Start a post') && elem.getBoundingClientRect().width > 300) {
                        elem.click();
                        return true;
                    }
                }
                return false;
            }
            """
            
            if self.page.evaluate(js_click):
                # Wait for modal
                print(f"   Waiting for modal to open...")
                try:
                    self.page.wait_for_selector("[role='dialog']", timeout=10000, state='visible')
                    print(f"   ✓ Modal opened via JavaScript!")
                    self.random_delay(1, 2)
                    screenshot_path = SCREENSHOT_DIR / "02_modal_opened.png"
                    self.page.screenshot(path=str(screenshot_path), full_page=False)
                    print(f"   📸 Screenshot: {screenshot_path}")
                    return True
                except:
                    print(f"   ⚠️ Modal didn't appear")
        except Exception as e:
            print(f"   JavaScript click failed: {e}")
        
        print("   ❌ Could not open 'Start a post' modal")
        return False
    
    def type_with_tag_support(self, editor, content, entities):
        """Type content with @ tags for LinkedIn mentions."""
        print("      ⌨️  Typing with tag support...")
        
        # Extract people and company names
        all_entities = entities.get('people', []) + entities.get('companies', [])
        
        if not all_entities:
            # No entities, just type normally
            editor.fill(content)
            return True
        
        print(f"      🏷️  Adding @ tags for: {', '.join(all_entities)}")
        
        # Sort entities by length (longest first) to avoid partial replacements
        sorted_entities = sorted(all_entities, key=len, reverse=True)
        
        # Add @ symbol before entity names in content (ONCE per entity)
        modified_content = content
        import re
        for entity in sorted_entities:
            # Replace full entity name with @entity (using word boundaries)
            # This will add @ before the FULL name, not each word
            pattern = r'\b' + re.escape(entity) + r'\b'
            modified_content = re.sub(pattern, f'@{entity}', modified_content, count=1, flags=re.IGNORECASE)
        
        print(f"      📝 Modified: {modified_content[:80]}...")
        
        # Type character by character to allow tag suggestions
        try:
            editor.click()
            self.random_delay(0.3, 0.5)
            
            # Process character by character, detecting @ tags
            i = 0
            while i < len(modified_content):
                char = modified_content[i]
                
                # Check if we're starting an @ tag
                if char == '@':
                    # Find which entity this @ belongs to
                    entity_found = None
                    entity_end_pos = None
                    
                    for entity in sorted_entities:
                        tag_text = f"@{entity}"
                        if modified_content[i:i+len(tag_text)].lower() == tag_text.lower():
                            entity_found = entity
                            entity_end_pos = i + len(tag_text)
                            break
                    
                    if entity_found:
                        # Type the full @Entity name
                        tag_text = f"@{entity_found}"
                        print(f"      🏷️  Typing entity tag: '{tag_text}'")
                        editor.type(tag_text, delay=50)
                        
                        # Wait for dropdown
                        print(f"      ⏸️  Waiting for dropdown...")
                        self.page.wait_for_timeout(2000)  # 2 seconds
                        
                        # Check if dropdown appeared and click first option
                        try:
                            # Look for dropdown
                            dropdown_selectors = [
                                "[role='listbox']",
                                "[role='menu']",
                                ".mentions-typeahead-results",
                                "[data-test-mentions-typeahead]",
                                ".mentions-entity-list"
                            ]
                            
                            dropdown_found = False
                            for selector in dropdown_selectors:
                                try:
                                    dropdown = self.page.locator(selector).first
                                    if dropdown.is_visible(timeout=300):
                                        print(f"      ✅ Dropdown detected with {selector}!")
                                        dropdown_found = True
                                        break
                                except:
                                    continue
                            
                            if dropdown_found:
                                # Try to click first option
                                self.page.wait_for_timeout(500)
                                option_selectors = [
                                    "[role='option']:visible",
                                    "[data-test-mention-suggestion]:visible",
                                    ".mentions-entity-list-item:visible"
                                ]
                                
                                for opt_selector in option_selectors:
                                    try:
                                        first_option = self.page.locator(opt_selector).first
                                        if first_option.is_visible(timeout=300):
                                            print(f"      👆 Clicking first suggestion...")
                                            first_option.click()
                                            self.page.wait_for_timeout(500)
                                            print(f"      ✅ Tag suggestion clicked!")
                                            break
                                    except:
                                        continue
                            else:
                                print(f"      ⚠️  No dropdown appeared")
                                
                        except Exception as e:
                            print(f"      ⚠️  Dropdown click failed: {e}")
                        
                        # Move index past the entity
                        i = entity_end_pos
                        continue
                    else:
                        # Just a regular @ symbol
                        editor.type(char, delay=50)
                        i += 1
                else:
                    # Regular character
                    editor.type(char, delay=50)
                    i += 1
                    
                    # Add small delay for spaces
                    if char == ' ':
                        self.random_delay(0.05, 0.1)
            
            return True
            
        except Exception as e:
            print(f"      ⚠️ Tag-aware typing failed: {e}, falling back to fill()")
            editor.fill(content)
            return True
    
    def find_and_type_in_editor(self, content, entities=None):
        """Find editor and type content with tag support."""
        print("\n📝 Finding and typing in editor...")
        
        if entities is None:
            entities = {"people": [], "companies": []}
        
        # Strategy 1: Direct CSS selectors
        print("   Strategy 1: Direct CSS selectors...")
        selectors = [
            "div[data-test-ql-editor-contenteditable='true']",
            "div[aria-label='Text editor for creating content']",
            "div.ql-editor[contenteditable='true']",
            "div[role='textbox'][contenteditable='true']",
            "[data-placeholder*='What do you want to talk about']",
            "[contenteditable='true']",
        ]
        
        for selector in selectors:
            try:
                print(f"   Trying: {selector[:60]}...")
                editors = self.page.locator(selector).all()
                print(f"      Found {len(editors)} elements")
                
                for idx, editor in enumerate(editors):
                    try:
                        if editor.is_visible():
                            print(f"      Element {idx}: visible!")
                            
                            # Use tag-aware typing
                            if self.type_with_tag_support(editor, content, entities):
                                self.random_delay(1, 2)
                                
                                # Verify
                                actual_text = editor.text_content()
                                if content[:30] in actual_text or len(actual_text) > 50:
                                    print(f"      ✓ Content typed successfully!")
                                    screenshot_path = SCREENSHOT_DIR / "03_content_typed.png"
                                    self.page.screenshot(path=str(screenshot_path), full_page=False)
                                    print(f"   📸 Screenshot: {screenshot_path}")
                                    return True
                    except Exception as e:
                        print(f"      Element {idx} failed: {e}")
                        continue
            except Exception as e:
                print(f"   Selector failed: {e}")
                continue
        
        # Strategy 2: Find contenteditable and use tag-aware typing
        print("   Strategy 2: Find contenteditable with tag support...")
        try:
            all_editors = self.page.locator("[contenteditable='true']").all()
            print(f"   Found {len(all_editors)} contenteditable elements")
            
            for idx, editor in enumerate(all_editors):
                try:
                    if editor.is_visible():
                        print(f"   Trying editor {idx} with tag support...")
                        if self.type_with_tag_support(editor, content, entities):
                            self.random_delay(1, 2)
                            actual = editor.text_content()
                            if len(actual) > 30:
                                print(f"   ✓ Typed with tag support!")
                                screenshot_path = SCREENSHOT_DIR / "03_content_typed.png"
                                self.page.screenshot(path=str(screenshot_path), full_page=False)
                                print(f"   📸 Screenshot: {screenshot_path}")
                                return True
                except Exception as e:
                    print(f"   Editor {idx} failed: {e}")
                    continue
        except Exception as e:
            print(f"   Strategy 2 failed: {e}")
        
        # Strategy 3: Look for modal and use tag-aware typing
        print("   Strategy 3: Modal editor with tag support...")
        try:
            modal = self.page.locator("[role='dialog']").first
            if modal.is_visible():
                print("   Modal is visible, searching for editor inside...")
                
                # Try to find contenteditable inside modal
                modal_editors = modal.locator("[contenteditable='true']").all()
                print(f"   Found {len(modal_editors)} contenteditable in modal")
                
                for idx, editor in enumerate(modal_editors):
                    try:
                        if editor.is_visible():
                            print(f"   Trying modal editor {idx} with tag support...")
                            if self.type_with_tag_support(editor, content, entities):
                                self.random_delay(1, 2)
                                actual = editor.text_content()
                                if len(actual) > 30:
                                    print(f"   ✓ Typed into modal editor {idx}!")
                                    screenshot_path = SCREENSHOT_DIR / "03_content_typed.png"
                                    self.page.screenshot(path=str(screenshot_path), full_page=False)
                                    print(f"   📸 Screenshot: {screenshot_path}")
                                    return True
                    except Exception as e:
                        print(f"   Modal editor {idx} failed: {e}")
                        continue
        except Exception as e:
            print(f"   Modal strategy failed: {e}")
        
        # Strategy 4: Wait and retry with tag support
        print("   Strategy 4: Wait longer and retry with tag support...")
        try:
            print("   Waiting 2-3 seconds for editor to load...")
            self.random_delay(2, 3)
            
            all_editors = self.page.locator("[contenteditable='true']").all()
            for idx, editor in enumerate(all_editors):
                try:
                    if editor.is_visible():
                        print(f"   Trying editor {idx} after wait...")
                        if self.type_with_tag_support(editor, content, entities):
                            self.random_delay(1, 2)
                            actual = editor.text_content()
                            if len(actual) > 30:
                                print(f"   ✓ Typed after waiting!")
                                screenshot_path = SCREENSHOT_DIR / "03_content_typed.png"
                                self.page.screenshot(path=str(screenshot_path), full_page=False)
                                print(f"   📸 Screenshot: {screenshot_path}")
                                return True
                except Exception as e:
                    print(f"   Editor {idx} after wait failed: {e}")
                    continue
        except Exception as e:
            print(f"   Wait strategy failed: {e}")
        
        # Strategy 5: Final fallback with tag support
        print("   Strategy 5: Final fallback with tag support...")
        try:
            self.random_delay(3, 5)
            print("   Waited 3-5 seconds, final attempt...")
            
            # Try the simplest approach but with tag support
            editor = self.page.locator("[contenteditable='true']").first
            if editor.is_visible():
                print("   Found editor, using tag-aware typing...")
                if self.type_with_tag_support(editor, content, entities):
                    self.random_delay(1, 2)
                    print("   ✓ Typed with final fallback!")
                    screenshot_path = SCREENSHOT_DIR / "03_content_typed.png"
                    self.page.screenshot(path=str(screenshot_path), full_page=False)
                    print(f"   📸 Screenshot: {screenshot_path}")
                    return True
        except Exception as e:
            print(f"   Final fallback failed: {e}")
        
        print("   ❌ Could not find editor or type content")
        return False
    
    def find_and_click_post_button(self):
        """Find and click Post button."""
        print("\n🖱️  Finding Post button...")
        
        # Strategy 1: Use your exact HTML structure!
        print("   Strategy 1: Exact button structure from your HTML...")
        try:
            # Look for the exact structure you provided
            exact_selectors = [
                "button.share-actions__primary-action",
                "button.artdeco-button--primary:has-text('Post')",
                "#ember91",  # Try the ID if it's stable
                "button[class*='share-actions__primary-action']",
            ]
            
            for selector in exact_selectors:
                try:
                    print(f"   Trying: {selector}...")
                    button = self.page.locator(selector).first
                    
                    if button.is_visible(timeout=2000):
                        print(f"   ✓ Found button with {selector}!")
                        # Force click (bypass Shadow DOM blocking)
                        button.click(force=True)
                        self.random_delay(3, 5)
                        
                        screenshot_path = SCREENSHOT_DIR / "04_posted.png"
                        self.page.screenshot(path=str(screenshot_path), full_page=False)
                        print(f"   📸 Screenshot: {screenshot_path}")
                        print(f"   ✅ Post button clicked with force!")
                        return True
                except Exception as e:
                    print(f"   {selector} failed: {e}")
                    continue
        except Exception as e:
            print(f"   Strategy 1 failed: {e}")
        
        # Strategy 2: JavaScript click (bypass Shadow DOM completely!)
        print("   Strategy 2: JavaScript click to bypass Shadow DOM...")
        try:
            js_click = """
            () => {
                // Find Post button by text
                const buttons = document.querySelectorAll('button');
                for (let btn of buttons) {
                    const text = (btn.textContent || '').trim();
                    if (text === 'Post' && 
                        (btn.className.includes('primary') || 
                         btn.className.includes('share-actions'))) {
                        console.log('Found Post button, clicking...');
                        btn.click();
                        return true;
                    }
                }
                return false;
            }
            """
            
            if self.page.evaluate(js_click):
                print("   ✓ Post button clicked via JavaScript!")
                self.random_delay(3, 5)
                screenshot_path = SCREENSHOT_DIR / "04_posted.png"
                self.page.screenshot(path=str(screenshot_path), full_page=False)
                print(f"   📸 Screenshot: {screenshot_path}")
                return True
        except Exception as e:
            print(f"   JavaScript click failed: {e}")
        
        # Strategy 3: Find by text and force click
        print("   Strategy 3: Text selector with force click...")
        try:
            selectors = [
                "button:has-text('Post')",
                "button >> text=Post",
                "button:text-is('Post')",
            ]
            
            for selector in selectors:
                try:
                    print(f"   Trying: {selector}...")
                    buttons = self.page.locator(selector).all()
                    print(f"   Found {len(buttons)} buttons with 'Post' text")
                    
                    for idx, button in enumerate(buttons):
                        try:
                            if button.is_visible():
                                # Check if it's the primary button
                                class_name = button.get_attribute('class') or ''
                                if 'primary' in class_name or 'share-actions' in class_name:
                                    print(f"   ✓ Found primary Post button (#{idx})!")
                                    button.click(force=True)
                                    self.random_delay(3, 5)
                                    screenshot_path = SCREENSHOT_DIR / "04_posted.png"
                                    self.page.screenshot(path=str(screenshot_path), full_page=False)
                                    print(f"   📸 Screenshot: {screenshot_path}")
                                    print(f"   ✅ Clicked!")
                                    return True
                        except Exception as e:
                            print(f"   Button {idx} failed: {e}")
                            continue
                except Exception as e:
                    print(f"   {selector} failed: {e}")
                    continue
        except Exception as e:
            print(f"   Strategy 3 failed: {e}")
        
        # Strategy 4: Aggressive JavaScript - click ANY primary button
        print("   Strategy 4: Aggressive JavaScript - click primary button...")
        try:
            js_aggressive = """
            () => {
                // Find all buttons
                const allButtons = document.querySelectorAll('button');
                
                // Find primary button with "Post" text
                for (let btn of allButtons) {
                    const text = (btn.textContent || '').trim();
                    const classes = btn.className || '';
                    
                    if (text.includes('Post') && 
                        (classes.includes('primary') || 
                         classes.includes('share-actions') ||
                         classes.includes('artdeco-button--primary'))) {
                        
                        console.log('Clicking primary Post button');
                        console.log('Classes: ' + classes);
                        
                        // Direct click
                        btn.click();
                        return true;
                    }
                }
                
                // Fallback: just click first button with "Post"
                for (let btn of allButtons) {
                    const text = (btn.textContent || '').trim();
                    if (text === 'Post') {
                        console.log('Clicking fallback Post button');
                        btn.click();
                        return true;
                    }
                }
                
                return false;
            }
            """
            
            if self.page.evaluate(js_aggressive):
                print("   ✓ Post button clicked via aggressive JavaScript!")
                self.random_delay(3, 5)
                screenshot_path = SCREENSHOT_DIR / "04_posted.png"
                self.page.screenshot(path=str(screenshot_path), full_page=False)
                print(f"   📸 Screenshot: {screenshot_path}")
                return True
        except Exception as e:
            print(f"   Aggressive JavaScript failed: {e}")
        
        # Strategy 5: dispatch_event as last resort
        print("   Strategy 5: Dispatch click event...")
        try:
            button = self.page.locator("button:has-text('Post')").first
            if button.is_visible(timeout=2000):
                print("   Dispatching click event...")
                button.dispatch_event('click')
                self.random_delay(3, 5)
                screenshot_path = SCREENSHOT_DIR / "04_posted.png"
                self.page.screenshot(path=str(screenshot_path), full_page=False)
                print(f"   📸 Screenshot: {screenshot_path}")
                print("   ✓ Event dispatched!")
                return True
        except Exception as e:
            print(f"   Dispatch event failed: {e}")
        
        print("   ❌ Could not click Post button")
        return False
    
    def post_to_linkedin(self, content, entities=None):
        """Main posting flow with automatic login and entity tag support."""
        try:
            if entities is None:
                entities = {"people": [], "companies": []}
            
            # Navigate
            if not self.navigate_to_linkedin():
                return False
            
            # Check if logged in
            if not self.is_logged_in():
                print("\n🔐 Not logged in, attempting automatic login...")
                if not self.auto_login():
                    return False
                
                # Navigate to feed after login
                self.page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded")
                self.random_delay(2, 3)
            
            # Take fresh screenshot
            screenshot_path = SCREENSHOT_DIR / "01_after_login.png"
            self.page.screenshot(path=str(screenshot_path), full_page=False)
            print(f"📸 Screenshot: {screenshot_path}")
            
            # Find and click "Start a post"
            if not self.find_and_click_start_post():
                return False
            
            # Type content with entity support
            if not self.find_and_type_in_editor(content, entities):
                return False
            
            # Click Post
            if not self.find_and_click_post_button():
                return False
            
            print("\n✅ POST SUCCESSFUL!")
            print(f"📁 Screenshots saved to: {SCREENSHOT_DIR}")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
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


def main():
    import sys
    
    if len(sys.argv) < 2:
        topic = input("Enter post topic: ").strip()
        if not topic:
            print("No topic provided.")
            return
    else:
        topic = " ".join(sys.argv[1:])
    
    # Generate content with entity extraction
    generator = LinkedInContentGenerator()
    content, entities = generator.generate_post(topic, tone="professional", length="short")
    
    if not content:
        print("Failed to generate content.")
        return
    
    # Confirm
    confirm = input("\nType 'yes' to post: ").strip().lower()
    if confirm != 'yes':
        print("Cancelled.")
        return
    
    # Initialize bot
    bot = LinkedInPlaywrightBot()
    
    try:
        if not bot.setup_browser():
            print("Failed to setup Playwright.")
            return
        
        # Post with entity tagging support
        success = bot.post_to_linkedin(content, entities)
        
        if success:
            print("\n🎉🎉🎉 SUCCESS! 🎉🎉🎉")
        else:
            print("\n❌ Posting failed. Check screenshots for details.")
        
        input("\nPress ENTER to close browser...")
        
    finally:
        bot.cleanup()


if __name__ == "__main__":
    main()

