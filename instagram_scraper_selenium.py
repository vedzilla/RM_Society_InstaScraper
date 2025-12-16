"""
Instagram scraper using Selenium (browser automation)
Acts like a real user browsing Instagram to avoid rate limits
"""
import time
import random
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InstagramScraper:
    def __init__(self, username: str, password: str, headless: bool = False):
        """
        Initialize Instagram scraper using Selenium
        
        Args:
            username: Instagram account username
            password: Instagram account password
            headless: Run browser in headless mode (set True for production)
        """
        self.username = username
        self.password = password
        self.headless = headless
        self.driver = None
        self._setup_driver()
        self._login()
    
    def _setup_driver(self):
        """Setup Chrome driver with realistic browser settings"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless=new')
        
        # Make it look like a real browser
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.maximize_window()
        logger.info("Browser initialized")
    
    def _login(self):
        """Login to Instagram"""
        try:
            logger.info(f"Logging into Instagram as {self.username}...")
            self.driver.get("https://www.instagram.com/accounts/login/")
            time.sleep(3)
            
            # Wait for login form
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "username"))
            )
            
            # Enter username
            username_field = self.driver.find_element(By.NAME, "username")
            self._human_type(username_field, self.username)
            time.sleep(random.uniform(1, 2))
            
            # Enter password
            password_field = self.driver.find_element(By.NAME, "password")
            self._human_type(password_field, self.password)
            time.sleep(random.uniform(1, 2))
            
            # Click login button - use JavaScript to avoid interception
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            # Scroll button into view first
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", login_button)
            time.sleep(0.5)
            # Use JavaScript click to avoid element interception
            self.driver.execute_script("arguments[0].click();", login_button)
            
            # Wait for login to complete (check for home page or "Not Now" button)
            time.sleep(5)
            
            # Handle "Save Your Login Info?" popup
            try:
                not_now = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                )
                not_now.click()
                time.sleep(2)
            except:
                pass
            
            # Handle "Turn on Notifications" popup
            try:
                not_now = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                )
                not_now.click()
                time.sleep(2)
            except:
                pass
            
            logger.info("Successfully logged into Instagram")
            
        except Exception as e:
            logger.error(f"Login failed: {e}")
            raise
    
    def _human_type(self, element, text: str):
        """Type text character by character like a human"""
        element.clear()
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
    
    def _human_scroll(self, driver, scroll_pause_time: float = None):
        """Scroll like a human (smooth, with pauses)"""
        if scroll_pause_time is None:
            scroll_pause_time = random.uniform(0.5, 1.5)
        
        # Scroll down gradually
        driver.execute_script("window.scrollBy(0, 300);")
        time.sleep(scroll_pause_time)
    
    def get_latest_posts(
        self, 
        handle: str, 
        hours_back: int = 24,
        max_posts: int = 5
    ) -> List[Dict]:
        """
        Fetch latest posts from an Instagram account
        
        Args:
            handle: Instagram username (without @)
            hours_back: How many hours back to look
            max_posts: Maximum number of posts to fetch
            
        Returns:
            List of post dictionaries
        """
        posts = []
        cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
        
        try:
            logger.info(f"Navigating to @{handle} profile...")
            self.driver.get(f"https://www.instagram.com/{handle}/")
            time.sleep(random.uniform(3, 5))  # Wait for page load
            
            # Extract bio link from profile (we'll use it if posts mention "link in bio")
            # We're already on the profile page, so extract it now
            bio_link = None
            try:
                # Wait a bit for page to fully load
                time.sleep(2)
                
                # Try to find the bio link using Selenium (more reliable)
                try:
                    # Instagram bio link is usually in a specific area - look for external links
                    # that are visible and not Instagram internal links
                    all_links = self.driver.find_elements(By.CSS_SELECTOR, "a[href^='http']")
                    for elem in all_links:
                        try:
                            href = elem.get_attribute('href')
                            if not href:
                                continue
                            
                            # Skip Instagram links and common non-bio links
                            if 'instagram.com' in href or 'facebook.com' in href or 'meta.com' in href:
                                continue
                            
                            # Check if it's visible and in the profile header area
                            if elem.is_displayed():
                                # Get location to see if it's in the header/bio area
                                location = elem.location
                                # Bio link is usually in the top portion of the page
                                if location['y'] < 500:  # Top portion of page
                                    bio_link = href
                                    logger.info(f"Found bio link for @{handle}: {bio_link}")
                                    break
                        except:
                            continue
                except Exception as e:
                    logger.debug(f"Error finding bio link with Selenium: {e}")
                
            except Exception as e:
                logger.debug(f"Could not extract bio link: {e}")
            
            # Scroll to load posts (Instagram loads posts as you scroll)
            posts_found = 0
            scroll_attempts = 0
            last_post_count = 0
            
            while posts_found < max_posts and scroll_attempts < 20:
                # Get all post links on page - try multiple selectors
                post_links = []
                selectors = [
                    "article a[href*='/p/']",
                    "article a[href*='/reel/']",
                    "a[href*='/p/']",
                    "a[href*='/reel/']",
                    "[role='link'][href*='/p/']",
                    "[role='link'][href*='/reel/']",
                ]
                
                for selector in selectors:
                    try:
                        links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for link in links:
                            href = link.get_attribute('href')
                            if href and ('/p/' in href or '/reel/' in href):
                                if link not in post_links:
                                    post_links.append(link)
                    except:
                        continue
                
                current_count = len(post_links)
                
                if current_count == last_post_count and scroll_attempts > 3:
                    # No new posts loaded, we've seen all
                    break
                
                last_post_count = current_count
                
                # Scroll to load more posts
                self._human_scroll(self.driver)
                scroll_attempts += 1
                time.sleep(random.uniform(1, 2))
            
            # Now extract post data - use same multiple selectors
            post_links = []
            selectors = [
                "article a[href*='/p/']",
                "article a[href*='/reel/']",
                "a[href*='/p/']",
                "a[href*='/reel/']",
            ]
            
            for selector in selectors:
                try:
                    links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for link in links:
                        href = link.get_attribute('href')
                        if href and ('/p/' in href or '/reel/' in href):
                            if link not in post_links:
                                post_links.append(link)
                except:
                    continue
            
            logger.info(f"Found {len(post_links)} posts on profile")
            
            # Extract URLs first to avoid stale element errors
            post_urls = []
            for link in post_links[:max_posts]:
                try:
                    post_url = link.get_attribute('href')
                    if post_url and ('/p/' in post_url or '/reel/' in post_url):
                        post_urls.append(post_url)
                except:
                    continue
            
            # Visit each post to get details
            for post_url in post_urls:
                try:
                    # Extract post shortcode from URL
                    shortcode_match = re.search(r'/p/([^/]+)/|/reel/([^/]+)/', post_url)
                    if not shortcode_match:
                        continue
                    
                    shortcode = shortcode_match.group(1) or shortcode_match.group(2)
                    
                    # Navigate to post
                    self.driver.get(post_url)
                    time.sleep(random.uniform(2, 4))
                    
                    # Extract post data
                    post_data = self._extract_post_data(shortcode, handle, post_url, bio_link)
                    
                    if post_data:
                        # Check if post is within time range
                        try:
                            post_time = datetime.fromisoformat(post_data['posted_at'].replace('Z', '+00:00'))
                            if post_time < cutoff_time:
                                logger.info(f"Post {shortcode} is older than {hours_back} hours, stopping")
                                break
                        except:
                            pass
                        
                        posts.append(post_data)
                        posts_found += 1
                        
                        # More conservative delay between posts (3-6 seconds, optimized for timing)
                        time.sleep(random.uniform(3, 6))
                    
                except Exception as e:
                    logger.warning(f"Error extracting post {link.get_attribute('href')}: {e}")
                    continue
            
            logger.info(f"Found {len(posts)} posts from @{handle}")
            return posts
            
        except Exception as e:
            logger.error(f"Error fetching posts from @{handle}: {e}")
            return []
    
    def _extract_post_data(self, shortcode: str, handle: str, post_url: str, bio_link: Optional[str] = None) -> Optional[Dict]:
        """Extract post data from the post page"""
        try:
            # Wait for post content to load
            time.sleep(2)
            
            # Get page source and parse
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Extract caption
            caption = ""
            try:
                # Try multiple selectors for caption
                caption_selectors = [
                    'article span',
                    '[data-testid="post-caption"]',
                    'h1 + span',
                ]
                
                for selector in caption_selectors:
                    caption_elem = soup.select_one(selector)
                    if caption_elem:
                        caption = caption_elem.get_text().strip()
                        if len(caption) > 20:  # Make sure it's a real caption
                            break
                
                # Fallback: get from meta tag
                if not caption:
                    meta_desc = soup.find('meta', property='og:description')
                    if meta_desc:
                        caption = meta_desc.get('content', '')
            except:
                pass
            
            # Check if caption mentions "link in bio" and attach bio link if available
            signup_url = None
            caption_lower = caption.lower()
            link_in_bio_phrases = ['link in bio', 'linkinbio', 'link in my bio', 'check bio', 'link in profile']
            
            if any(phrase in caption_lower for phrase in link_in_bio_phrases) and bio_link:
                signup_url = bio_link
                logger.info(f"Post mentions 'link in bio', attaching bio link: {bio_link}")
            
            # Extract image URL
            image_url = None
            try:
                img = soup.find('img', {'srcset': True}) or soup.find('img', {'src': True})
                if img:
                    image_url = img.get('src') or (img.get('srcset', '').split(',')[0].strip().split()[0] if img.get('srcset') else None)
            except:
                pass
            
            # Extract timestamp (approximate - Instagram doesn't show exact time easily)
            # We'll use current time as fallback
            posted_at = datetime.utcnow().isoformat() + 'Z'
            
            # Try to find time element
            try:
                time_elem = soup.find('time')
                if time_elem and time_elem.get('datetime'):
                    posted_at = time_elem.get('datetime')
            except:
                pass
            
            post_data = {
                "post_id": shortcode,
                "handle": handle,
                "caption": caption,
                "post_url": post_url,
                "image_url": image_url,
                "video_url": None,  # Would need more complex extraction
                "posted_at": posted_at,
                "likes": 0,  # Would need more complex extraction
                "is_video": "/reel/" in post_url,
                "bio_link": bio_link,  # Store bio link for reference
            }
            
            # If caption mentions "link in bio" and we have a bio link, add it as signup_url
            if signup_url:
                post_data["signup_url"] = signup_url
            
            return post_data
            
        except Exception as e:
            logger.warning(f"Error extracting post data: {e}")
            return None
    
    def get_all_society_posts(
        self, 
        societies: List[Dict],
        hours_back: int = 24
    ) -> List[Dict]:
        """
        Fetch posts from multiple society accounts
        
        Args:
            societies: List of dicts with 'name' and 'handle'
            hours_back: How many hours back to look
            
        Returns:
            List of all posts from all societies
        """
        all_posts = []
        
        for idx, society in enumerate(societies, 1):
            handle = society.get("handle")
            if not handle:
                logger.warning(f"Society {society.get('name')} has no handle, skipping")
                continue
            
            logger.info(f"[{idx}/{len(societies)}] Processing @{handle}...")
            
            # More conservative: max 2 posts per account (safer)
            posts = self.get_latest_posts(handle, hours_back=hours_back, max_posts=2)
            
            # Add society name to each post
            for post in posts:
                post["society_name"] = society.get("name", "")
            
            all_posts.extend(posts)
            
            # More conservative delays between accounts (safer, prevents bans)
            if idx < len(societies):
                # Longer, more varied delays (18-30 seconds)
                # Occasionally longer pauses to mimic human behavior
                if idx % 50 == 0 and idx > 0:  # Every 50 accounts, take a longer break
                    delay = random.uniform(60, 90)  # 1-1.5 minute break
                    logger.info(f"Taking a longer break ({delay:.1f}s) to mimic human behavior...")
                else:
                    delay = random.uniform(18, 30)  # 18-30 seconds between accounts (optimized for 7h window)
                logger.info(f"Waiting {delay:.1f}s before next account (acting like human)...")
                time.sleep(delay)
        
        return all_posts
    
    def __del__(self):
        """Cleanup: close browser when done"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass

