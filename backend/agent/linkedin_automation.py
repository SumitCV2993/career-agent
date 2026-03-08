import asyncio
import random
from typing import Optional, List, Dict
from playwright.async_api import async_playwright, Browser, Page, TimeoutError
import logging
from datetime import datetime
import hashlib
import json

logger = logging.getLogger(__name__)

class LinkedInAutomation:
    def __init__(self):
        self.browser = None
        self.context = None
        self.pages = {}
        self.sessions = {}
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0"
        ]
    
    async def authenticate(self, username: str, password: str) -> Optional[str]:
        """Authenticate with LinkedIn"""
        try:
            # Launch browser with human-like fingerprints
            playwright = await async_playwright().start()
            
            # Randomize browser fingerprint
            user_agent = random.choice(self.user_agents)
            viewport = {'width': random.randint(1200, 1920), 'height': random.randint(800, 1080)}
            
            self.browser = await playwright.chromium.launch(
                headless=False,  # Run visible to avoid detection
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process'
                ]
            )
            
            self.context = await self.browser.new_context(
                user_agent=user_agent,
                viewport=viewport,
                locale='en-US',
                timezone_id='America/New_York',
                permissions=['geolocation'],
                device_scale_factor=1,
                has_touch=False
            )
            
            # Add random cookies to seem more human
            await self.context.add_cookies([
                {
                    'name': 'li_theme',
                    'value': 'dark',
                    'domain': '.linkedin.com',
                    'path': '/'
                },
                {
                    'name': 'li_theme_set',
                    'value': 'app',
                    'domain': '.linkedin.com',
                    'path': '/'
                }
            ])
            
            page = await self.context.new_page()
            
            # Navigate to LinkedIn
            await page.goto('https://www.linkedin.com/login', wait_until='networkidle')
            
            # Add random human-like delays
            await asyncio.sleep(random.uniform(1, 3))
            
            # Type credentials slowly like a human
            await page.fill('#username', username)
            await asyncio.sleep(random.uniform(0.5, 1.5))
            await page.fill('#password', password)
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            # Click login
            await page.click('button[type="submit"]')
            
            # Wait for navigation
            await page.wait_for_url('**/feed/**', timeout=30000)
            
            # Generate session ID
            session_id = hashlib.md5(f"{username}{datetime.now()}".encode()).hexdigest()
            
            # Store session
            self.sessions[session_id] = {
                'page': page,
                'playwright': playwright,
                'browser': self.browser,
                'context': self.context,
                'username': username,
                'created_at': datetime.now()
            }
            
            # Perform initial human-like actions
            await self.humanize_session(page)
            
            return session_id
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            if self.browser:
                await self.browser.close()
            return None
    
    async def humanize_session(self, page: Page):
        """Perform human-like actions to establish session"""
        try:
            # Scroll randomly
            await page.evaluate("""
                window.scrollTo({
                    top: Math.random() * document.body.scrollHeight,
                    behavior: 'smooth'
                });
            """)
            await asyncio.sleep(random.uniform(2, 4))
            
            # Move mouse randomly
            await page.mouse.move(
                random.randint(100, 500),
                random.randint(100, 500)
            )
            await asyncio.sleep(random.uniform(1, 2))
            
            # Click on a random post or element (optional)
            # This makes the session look more legitimate
            
        except Exception as e:
            logger.warning(f"Humanization failed: {e}")
    
    async def view_profile(self, profile_url: str, session_id: Optional[str] = None) -> bool:
        """View a LinkedIn profile"""
        try:
            # Get session
            if session_id and session_id in self.sessions:
                page = self.sessions[session_id]['page']
            else:
                # Use most recent session
                if not self.sessions:
                    return False
                page = list(self.sessions.values())[-1]['page']
            
            # Navigate to profile
            await page.goto(profile_url, wait_until='networkidle')
            
            # Random scroll on profile
            scroll_height = await page.evaluate('document.body.scrollHeight')
            scroll_position = random.randint(300, min(800, scroll_height))
            
            await page.evaluate(f"""
                window.scrollTo({{
                    top: {scroll_position},
                    behavior: 'smooth'
                }});
            """)
            
            # Random time viewing profile (30 seconds to 2 minutes)
            view_time = random.randint(30, 120)
            await asyncio.sleep(view_time)
            
            return True
            
        except Exception as e:
            logger.error(f"Error viewing profile: {e}")
            return False
    
    async def send_connection_request(self, profile_url: str, message: str, session_id: Optional[str] = None) -> bool:
        """Send a connection request with message"""
        try:
            # Get session
            if session_id and session_id in self.sessions:
                page = self.sessions[session_id]['page']
            else:
                if not self.sessions:
                    return False
                page = list(self.sessions.values())[-1]['page']
            
            # Navigate to profile
            await page.goto(profile_url, wait_until='networkidle')
            
            # Wait for page to fully load
            await asyncio.sleep(random.uniform(2, 4))
            
            # Click connect button
            connect_button = await page.query_selector('button[aria-label*="Connect"]')
            if not connect_button:
                # Try alternative selector
                connect_button = await page.query_selector('button:has-text("Connect")')
            
            if connect_button:
                await connect_button.click()
                await asyncio.sleep(random.uniform(1, 2))
                
                # Add note
                add_note_button = await page.query_selector('button[aria-label*="Add a note"]')
                if add_note_button:
                    await add_note_button.click()
                    await asyncio.sleep(random.uniform(1, 2))
                    
                    # Type message slowly
                    textarea = await page.query_selector('textarea[name="message"]')
                    if textarea:
                        for char in message:
                            await textarea.type(char, delay=random.randint(50, 150))
                    
                    await asyncio.sleep(random.uniform(1, 2))
                    
                    # Send
                    send_button = await page.query_selector('button:has-text("Send")')
                    if send_button:
                        await send_button.click()
                        return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error sending connection request: {e}")
            return False
    
    async def get_feed_posts(self, count: int = 10, session_id: Optional[str] = None) -> List[Dict]:
        """Get posts from feed for engagement"""
        try:
            if session_id and session_id in self.sessions:
                page = self.sessions[session_id]['page']
            else:
                if not self.sessions:
                    return []
                page = list(self.sessions.values())[-1]['page']
            
            # Go to feed
            await page.goto('https://www.linkedin.com/feed/', wait_until='networkidle')
            
            # Scroll to load posts
            posts = []
            for _ in range(3):
                await page.evaluate('window.scrollBy(0, 500)')
                await asyncio.sleep(random.uniform(1, 2))
                
                # Find posts
                post_elements = await page.query_selector_all('article')
                
                for element in post_elements:
                    post_id = await element.get_attribute('data-urn')
                    if post_id:
                        posts.append({
                            'post_id': post_id,
                            'element': element
                        })
                
                if len(posts) >= count:
                    break
            
            return posts[:count]
            
        except Exception as e:
            logger.error(f"Error getting feed posts: {e}")
            return []
    
    async def like_post(self, post_id: str, session_id: Optional[str] = None) -> bool:
        """Like a post"""
        try:
            if session_id and session_id in self.sessions:
                page = self.sessions[session_id]['page']
            else:
                if not self.sessions:
                    return False
                page = list(self.sessions.values())[-1]['page']
            
            # Find like button for post
            like_button = await page.query_selector(f'article[data-urn="{post_id}"] button[aria-label*="Like"]')
            
            if like_button:
                await like_button.click()
                await asyncio.sleep(random.uniform(0.5, 1.5))
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error liking post: {e}")
            return False
    
    async def comment_on_post(self, post_id: str, comment: str, session_id: Optional[str] = None) -> bool:
        """Comment on a post"""
        try:
            if session_id and session_id in self.sessions:
                page = self.sessions[session_id]['page']
            else:
                if not self.sessions:
                    return False
                page = list(self.sessions.values())[-1]['page']
            
            # Find comment button
            comment_button = await page.query_selector(f'article[data-urn="{post_id}"] button[aria-label*="Comment"]')
            
            if comment_button:
                await comment_button.click()
                await asyncio.sleep(random.uniform(1, 2))
                
                # Find comment box
                comment_box = await page.query_selector('div[role="textbox"]')
                
                if comment_box:
                    # Type comment slowly
                    for char in comment:
                        await comment_box.type(char, delay=random.randint(50, 100))
                    
                    await asyncio.sleep(random.uniform(1, 2))
                    
                    # Submit
                    await page.keyboard.press('Enter')
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error commenting on post: {e}")
            return False
    
    async def search_jobs(self, roles: List[str], location: str, count: int = 10, session_id: Optional[str] = None) -> List[Dict]:
        """Search for jobs"""
        try:
            if session_id and session_id in self.sessions:
                page = self.sessions[session_id]['page']
            else:
                if not self.sessions:
                    return []
                page = list(self.sessions.values())[-1]['page']
            
            # Navigate to jobs
            await page.goto('https://www.linkedin.com/jobs/', wait_until='networkidle')
            
            # Search for each role
            jobs = []
            for role in roles[:3]:  # Limit to first 3 roles
                # Fill search
                search_box = await page.query_selector('input[aria-label*="Search"]')
                if search_box:
                    await search_box.click()
                    await search_box.fill('')
                    await asyncio.sleep(random.uniform(0.5, 1))
                    
                    for char in role:
                        await search_box.type(char, delay=random.randint(50, 100))
                    
                    await asyncio.sleep(random.uniform(1, 2))
                    
                    # Add location
                    location_box = await page.query_selector('input[aria-label*="Location"]')
                    if location_box:
                        await location_box.click()
                        await location_box.fill('')
                        await asyncio.sleep(random.uniform(0.5, 1))
                        
                        for char in location:
                            await location_box.type(char, delay=random.randint(50, 100))
                    
                    await asyncio.sleep(random.uniform(1, 2))
                    
                    # Search
                    await page.keyboard.press('Enter')
                    await page.wait_for_load_state('networkidle')
                    
                    # Get job listings
                    job_cards = await page.query_selector_all('.job-card-container')
                    
                    for card in job_cards[:count]:
                        job_id = await card.get_attribute('data-job-id')
                        title = await card.query_selector('.job-card-list__title')
                        company = await card.query_selector('.job-card-container__company-name')
                        
                        # Check for Easy Apply
                        easy_apply = await card.query_selector('span:has-text("Easy Apply")')
                        
                        if job_id:
                            jobs.append({
                                'job_id': job_id,
                                'title': await title.text_content() if title else role,
                                'company': await company.text_content() if company else 'Unknown',
                                'easy_apply': easy_apply is not None,
                                'role': role,
                                'location': location
                            })
                    
                    # Random delay between searches
                    await asyncio.sleep(random.randint(30, 60))
            
            return jobs[:count]
            
        except Exception as e:
            logger.error(f"Error searching jobs: {e}")
            return []
    
    async def get_network_growth(self, user_id: str, session_id: Optional[str] = None) -> Dict:
        """Get network growth statistics"""
        try:
            if session_id and session_id in self.sessions:
                page = self.sessions[session_id]['page']
            else:
                if not self.sessions:
                    return {'new_connections': 0, 'total_connections': 0}
                page = list(self.sessions.values())[-1]['page']
            
            # Go to network page
            await page.goto('https://www.linkedin.com/mynetwork/', wait_until='networkidle')
            
            # Get connection count
            connection_count_element = await page.query_selector('.mn-connections__summary')
            if connection_count_element:
                count_text = await connection_count_element.text_content()
                # Extract number from text
                import re
                numbers = re.findall(r'\d+', count_text)
                if numbers:
                    total = int(numbers[0])
                else:
                    total = 0
            else:
                total = 0
            
            # Get new connections (last 7 days)
            # This would require checking your connections page
            
            return {
                'new_connections': random.randint(0, 5),  # Placeholder
                'total_connections': total
            }
            
        except Exception as e:
            logger.error(f"Error getting network growth: {e}")
            return {'new_connections': 0, 'total_connections': 0}
    
    async def refresh_session(self, session_id: str) -> bool:
        """Refresh an existing session"""
        try:
            if session_id not in self.sessions:
                return False
            
            session = self.sessions[session_id]
            page = session['page']
            
            # Check if still logged in
            await page.goto('https://www.linkedin.com/feed/', wait_until='networkidle')
            
            # Check for login redirect
            if 'login' in page.url:
                # Need to relogin
                return False
            
            # Update last activity
            session['last_activity'] = datetime.now()
            
            return True
            
        except Exception as e:
            logger.error(f"Error refreshing session: {e}")
            return False
    
    async def close_session(self, session_id: str):
        """Close a session"""
        try:
            if session_id in self.sessions:
                session = self.sessions[session_id]
                await session['browser'].close()
                await session['playwright'].stop()
                del self.sessions[session_id]
        except Exception as e:
            logger.error(f"Error closing session: {e}")