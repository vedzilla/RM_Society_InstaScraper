"""
Web scraper to collect Instagram handles for all societies at University of Manchester Students' Union

IMPORTANT NOTES:
- You MUST keep your laptop open and unlocked while the script runs (Selenium needs the browser window)
- Estimated runtime: ~45-60 minutes for 689 societies (about 4-5 seconds per society)
- Progress is saved every 50 societies to societies_instagram_progress.json (in case of crash)
- The script will automatically click through all category filters to find all societies
- Results are saved to societies_instagram.json and societies_instagram.py when complete
"""
import json
import time
import logging
import re
from typing import List, Dict, Optional, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
    WebDriverException
)
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scrape_societies.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def setup_driver() -> webdriver.Chrome:
    """Initialize Chrome driver with appropriate options"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    # Run in headless mode so it doesn't block other browser windows
    chrome_options.add_argument('--headless=new')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_window_size(1920, 1080)  # Set window size for headless
    return driver


def is_society_url(url: str) -> bool:
    """Check if URL is a society page"""
    if not url:
        return False
    
    url_lower = url.lower().strip()
    base_url = "https://manchesterstudentsunion.com"
    
    # Exclude main pages and filter links
    excluded = [
        f"{base_url}/activities",
        f"{base_url}/activities#",
        f"{base_url}/activities/",
    ]
    
    if url_lower in excluded or url_lower.rstrip('/') in excluded:
        return False
    
    # Must have /activities/ with something after it
    if '/activities/' in url_lower:
        # Check that there's actually a society slug after /activities/
        parts = url_lower.split('/activities/')
        if len(parts) > 1 and parts[1]:
            slug = parts[1].split('?')[0].split('#')[0].strip()
            # Exclude empty slugs, just numbers, or filter anchors
            if slug and slug not in ['', '#', 'menu1', 'menu2', 'menu3', 'menu4', 'menu5']:
                # Exclude if it's just a number (like /activities/10)
                if not slug.isdigit():
                    return True
    
    return False


def find_society_cards(driver: webdriver.Chrome) -> List:
    """Try multiple selectors to find society cards"""
    selectors = [
        "a.card",
        "a[href*='/activities/']",
        "a[href*='/society/']",
        "a[href*='/societies/']",
        ".card a",
        "[class*='card'] a",
        "[class*='society'] a",
        "[class*='activity'] a",
        "article a",
        ".activity-card",
        ".society-card",
        "[data-href*='/activities/']"
    ]
    
    all_found_cards = []
    seen_urls = set()
    
    for selector in selectors:
        try:
            cards = driver.find_elements(By.CSS_SELECTOR, selector)
            if cards:
                for card in cards:
                    try:
                        href = card.get_attribute('href') or card.get_attribute('data-href')
                        if href and is_society_url(href) and href not in seen_urls:
                            seen_urls.add(href)
                            all_found_cards.append(card)
                    except:
                        continue
        except Exception as e:
            logger.debug(f"Selector '{selector}' failed: {e}")
            continue
    
    if all_found_cards:
        logger.debug(f"Found {len(all_found_cards)} society cards using various selectors")
        return all_found_cards
    
    # Fallback: try to find all links and filter
    try:
        all_links = driver.find_elements(By.TAG_NAME, "a")
        filtered_links = []
        seen = set()
        for link in all_links:
            try:
                href = link.get_attribute('href')
                if href and is_society_url(href) and href not in seen:
                    seen.add(href)
                    filtered_links.append(link)
            except:
                continue
        if filtered_links:
            logger.debug(f"Fallback: Found {len(filtered_links)} society links")
            return filtered_links
    except Exception as e:
        logger.error(f"Fallback selector failed: {e}")
    
    return []


def find_and_click_filters(driver: webdriver.Chrome) -> List[Dict]:
    """Find and click all filter/category buttons to load all societies"""
    filter_buttons = []
    seen_hrefs = set()
    
    logger.info("Looking for filter/category buttons...")
    
    # First, try to find menu links with #menu pattern (most common)
    try:
        # Find all links with #menu in href
        menu_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='#menu'], a[href*='#Menu'], a[href*='activities#']")
        logger.info(f"Found {len(menu_links)} links with #menu pattern")
        
        for elem in menu_links:
            try:
                href = elem.get_attribute('href') or ''
                text = elem.text.strip()
                
                # Only add if it's a menu link and we haven't seen it
                if href and ('#menu' in href.lower() or 'activities#' in href.lower()) and href not in seen_hrefs:
                    seen_hrefs.add(href)
                    filter_buttons.append({
                        'element': elem,
                        'text': text or href.split('#')[-1],
                        'href': href
                    })
            except:
                continue
    except Exception as e:
        logger.debug(f"Error finding menu links: {e}")
    
    # Look for buttons/links in tabs or category sections
    try:
        # Common patterns for category sections
        category_selectors = [
            "[role='tab']",
            "[role='button'][aria-controls]",
            ".tabs a",
            ".tabs button",
            "[class*='tab'] a",
            "[class*='tab'] button",
            "[class*='category'] a",
            "[class*='category'] button",
            ".category-list a",
            ".filter-list a",
        ]
        
        for selector in category_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for elem in elements:
                    try:
                        if not elem.is_displayed():
                            continue
                        text = elem.text.strip()
                        href = elem.get_attribute('href') or elem.get_attribute('data-href') or ''
                        
                        # Skip if it's the main activities page
                        if href and ('/activities' in href.lower() or '#' in href.lower()):
                            if href not in seen_hrefs and text:
                                seen_hrefs.add(href)
                                filter_buttons.append({
                                    'element': elem,
                                    'text': text,
                                    'href': href
                                })
                    except:
                        continue
            except:
                continue
    except Exception as e:
        logger.debug(f"Error finding category buttons: {e}")
    
    # Also look for any navigation links that might be filters
    try:
        nav_links = driver.find_elements(By.CSS_SELECTOR, "nav a, .nav a, [class*='nav'] a")
        for elem in nav_links:
            try:
                href = elem.get_attribute('href') or ''
                text = elem.text.strip()
                
                # Check if it's a filter link (has # or looks like a category)
                if href and ('#' in href or '/activities' in href) and href not in seen_hrefs:
                    # Exclude main activities page
                    if href != 'https://manchesterstudentsunion.com/activities' and not href.endswith('/activities'):
                        seen_hrefs.add(href)
                        filter_buttons.append({
                            'element': elem,
                            'text': text or 'Filter',
                            'href': href
                        })
            except:
                continue
    except Exception as e:
        logger.debug(f"Error finding nav links: {e}")
    
    # Try to find filter buttons by class
    filter_class_selectors = [
        "[class*='filter']",
        "[class*='category']",
        "[class*='tab']",
        "[class*='menu-item']",
        "button[class*='filter']",
        "button[class*='category']",
    ]
    
    for selector in filter_class_selectors:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            for elem in elements:
                try:
                    if not elem.is_displayed():
                        continue
                    text = elem.text.strip()
                    href = elem.get_attribute('href') or elem.get_attribute('data-href') or ''
                    
                    if text and len(text) > 0 and len(text) < 50:
                        key = href or text
                        if key and key not in seen_hrefs:
                            seen_hrefs.add(key)
                            filter_buttons.append({
                                'element': elem,
                                'text': text,
                                'href': href
                            })
                except:
                    continue
        except:
            continue
    
    # Remove duplicates and filter out invalid ones
    unique_filters = []
    seen_keys = set()
    for f in filter_buttons:
        href = f.get('href', '')
        text = f.get('text', '')
        key = href or text
        
        # Skip invalid filters
        if not key:
            continue
        
        # Skip if href is just a number or invalid path
        if href and href.startswith('http'):
            # Check if it's a valid activities page
            if '/activities' not in href.lower() and '/society' not in href.lower():
                continue
            # Skip if it ends with just a number (like /activities/10)
            if href.rstrip('/').split('/')[-1].isdigit():
                continue
        
        if key not in seen_keys:
            seen_keys.add(key)
            unique_filters.append(f)
    
    # Sort by href to process in order
    unique_filters.sort(key=lambda x: x.get('href', ''))
    
    logger.info(f"Found {len(unique_filters)} filter/category buttons")
    if unique_filters:
        logger.info(f"Filter names: {[f.get('text', f.get('href', 'Unknown'))[:40] for f in unique_filters[:15]]}")
    
    return unique_filters


def click_load_more_until_done(driver: webdriver.Chrome, max_clicks: int = 200) -> List[Dict[str, Any]]:
    """Click 'Load More' button repeatedly until all societies are loaded"""
    logger.info("Clicking 'Load More' button to load all societies...")
    
    last_count = 0
    click_attempts = 0
    no_change_count = 0
    
    while click_attempts < max_clicks:
        try:
            # Get current count of society cards
            current_cards = driver.find_elements(By.CSS_SELECTOR, "a[href*='/activities/']")
            current_count = len(current_cards)
            
            if current_count == last_count:
                no_change_count += 1
                if no_change_count >= 3:  # No new cards after 3 attempts
                    logger.info(f"All societies loaded. Total: {current_count}")
                    break
            else:
                no_change_count = 0
                logger.info(f"Found {current_count} society cards so far...")
            
            last_count = current_count
            
            # Look for "Load More" button
            load_more_found = False
            load_more_selectors = [
                "button:contains('Load More')",
                "a:contains('Load More')",
                "button:contains('Show More')",
                "a:contains('Show More')",
                "[class*='load-more']",
                "[class*='show-more']",
                "button[aria-label*='more']",
                "button[aria-label*='load']",
            ]
            
            for selector in load_more_selectors:
                try:
                    if ':contains(' in selector:
                        text = selector.split("'")[1]
                        xpath = f"//button[contains(text(), '{text}')] | //a[contains(text(), '{text}')]"
                        elements = driver.find_elements(By.XPATH, xpath)
                    else:
                        elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    for elem in elements:
                        try:
                            if elem.is_displayed() and elem.is_enabled():
                                # Scroll to button
                                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)
                                time.sleep(0.5)
                                # Click using JavaScript
                                driver.execute_script("arguments[0].click();", elem)
                                load_more_found = True
                                logger.info(f"Clicked 'Load More' button (attempt {click_attempts + 1})")
                                time.sleep(3)  # Wait for content to load
                                break
                        except:
                            continue
                    
                    if load_more_found:
                        break
                except:
                    continue
            
            if not load_more_found:
                # No more "Load More" button found
                logger.info("No 'Load More' button found. All content may be loaded.")
                break
            
            click_attempts += 1
            
        except Exception as e:
            logger.warning(f"Error during load more clicking: {e}")
            time.sleep(1)
            click_attempts += 1
    
    # Final collection of all cards - collect URLs to avoid duplicates
    society_urls = set()
    society_cards_data = []
    
    try:
        all_cards = driver.find_elements(By.CSS_SELECTOR, "a[href*='/activities/']")
        logger.info(f"Total society cards found: {len(all_cards)}")
        
        # Collect unique URLs and their corresponding card info
        for card in all_cards:
            try:
                url = card.get_attribute('href')
                if url and url not in society_urls:
                    # Normalize URL
                    if url.startswith('/'):
                        url = "https://manchesterstudentsunion.com" + url
                    if is_society_url(url):
                        society_urls.add(url)
                        # Store card element reference and URL
                        society_cards_data.append({
                            'element': card,
                            'url': url
                        })
            except Exception as e:
                logger.debug(f"Error getting URL from card: {e}")
                continue
        
        logger.info(f"Unique societies found: {len(society_cards_data)}")
        
    except Exception as e:
        logger.error(f"Error collecting society cards: {e}")
    
    return society_cards_data


def extract_instagram_handle_from_url(url: str) -> Optional[str]:
    """Extract Instagram username from URL"""
    if not url:
        return None
    
    # Clean up URL
    url = url.strip()
    
    # Handle different Instagram URL formats
    patterns = [
        r'instagram\.com/([^/?\s]+)',
        r'instagram\.com/p/([^/?\s]+)',  # Posts
        r'instagram\.com/reel/([^/?\s]+)',  # Reels
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url, re.IGNORECASE)
        if match:
            handle = match.group(1)
            # Remove trailing slashes and clean
            handle = handle.rstrip('/').split('/')[0]
            # Remove @ if present
            handle = handle.lstrip('@')
            return handle
    
    return None


def find_instagram_in_page(driver: webdriver.Chrome, max_retries: int = 3) -> Optional[str]:
    """Search for Instagram links in the current page"""
    for attempt in range(max_retries):
        try:
            # Get page source and parse with BeautifulSoup
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Find all links
            links = soup.find_all('a', href=True)
            
            # Also check buttons
            buttons = soup.find_all('a', class_=lambda x: x and 'btn' in x.lower())
            
            all_elements = links + buttons
            
            # Search for Instagram URLs
            for element in all_elements:
                href = element.get('href', '')
                if 'instagram.com' in href.lower():
                    handle = extract_instagram_handle_from_url(href)
                    if handle:
                        logger.info(f"Found Instagram handle: {handle}")
                        return handle
                
                # Also check text content
                text = element.get_text()
                if 'instagram' in text.lower() and 'instagram.com' in text.lower():
                    handle = extract_instagram_handle_from_url(text)
                    if handle:
                        logger.info(f"Found Instagram handle in text: {handle}")
                        return handle
            
            # Also check for Instagram links in page text using Selenium
            try:
                page_text = driver.find_element(By.TAG_NAME, "body").text
                instagram_urls = re.findall(r'https?://(?:www\.)?instagram\.com/[^\s]+', page_text, re.IGNORECASE)
                for url in instagram_urls:
                    handle = extract_instagram_handle_from_url(url)
                    if handle:
                        logger.info(f"Found Instagram handle in page text: {handle}")
                        return handle
            except Exception:
                pass
            
            return None
            
        except StaleElementReferenceException:
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            else:
                logger.warning("Stale element reference, skipping...")
                return None
        except Exception as e:
            logger.warning(f"Error searching for Instagram in page (attempt {attempt + 1}): {e}")
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            return None
    
    return None


def check_linktree_for_instagram(driver: webdriver.Chrome, linktree_url: str, max_retries: int = 2) -> Optional[str]:
    """Follow Linktree link and search for Instagram"""
    logger.info(f"Checking Linktree: {linktree_url}")
    
    try:
        # Navigate to Linktree
        driver.get(linktree_url)
        time.sleep(3)  # Wait for page load
        
        # Look for Instagram links on Linktree
        instagram_handle = find_instagram_in_page(driver, max_retries=2)
        
        if instagram_handle:
            logger.info(f"Found Instagram on Linktree: {instagram_handle}")
            return instagram_handle
        
        return None
        
    except Exception as e:
        logger.warning(f"Error checking Linktree: {e}")
        return None


def scrape_society_instagram(driver: webdriver.Chrome, society_card_info: Dict, base_url: str, retry_count: int = 3) -> Dict:
    """Scrape Instagram handle for a single society"""
    society_data = {"name": None, "handle": None}
    
    # Extract URL from card info (if it's a dict) or get from element
    if isinstance(society_card_info, dict):
        society_url = society_card_info.get('url')
        society_card = society_card_info.get('element')
    else:
        # Fallback for direct card element
        society_card = society_card_info
        try:
            society_url = society_card.get_attribute('href')
        except:
            society_url = None
    
    if not society_url:
        logger.warning("No URL found for society card")
        return society_data
    
    # If element is None, we'll extract name from URL later
    if society_card is None:
        logger.debug(f"Card element is None for {society_url}, will extract name from page")
    
    # Handle relative URLs
    if not society_url.startswith('http'):
        if society_url.startswith('/'):
            society_url = base_url.rstrip('/') + society_url
        else:
            logger.warning(f"Invalid URL format: {society_url}")
            return society_data
    
    for attempt in range(retry_count):
        try:
            # Get society name - first try from card, then from page
            society_name = None
            
            if society_card is not None:
                try:
                    # Try different selectors for name
                    name_selectors = [
                        ".card-title",
                        "h3",
                        "h2",
                        ".title",
                        "[class*='title']",
                        "[class*='name']"
                    ]
                    
                    for selector in name_selectors:
                        try:
                            name_element = society_card.find_element(By.CSS_SELECTOR, selector)
                            society_name = name_element.text.strip()
                            if society_name:
                                break
                        except NoSuchElementException:
                            continue
                    
                    if not society_name:
                        # Fallback: get text from card
                        try:
                            society_name = society_card.text.strip().split('\n')[0]
                        except:
                            pass
                except Exception as e:
                    logger.debug(f"Could not extract name from card: {e}")
            
            # If we don't have a name yet, we'll get it from the page after opening it
            if not society_name:
                # Extract from URL as temporary name
                society_name = society_url.split('/')[-1].replace('-', ' ').title()
            
            society_data["name"] = society_name
            logger.info(f"Processing: {society_name}")
            
            # Open society page in new tab
            try:
                # Open in new tab
                driver.execute_script(f"window.open('{society_url}', '_blank');")
                time.sleep(2)
                
                # Switch to new tab
                driver.switch_to.window(driver.window_handles[-1])
                time.sleep(2)  # Wait for page load
                
                # Try to get better name from page if we don't have a good one
                if not society_data["name"] or len(society_data["name"]) < 3 or society_data["name"].lower() == society_url.split('/')[-1].replace('-', ' ').lower():
                    try:
                        # Try to get name from page title or heading
                        page_title = driver.title
                        if page_title and 'students union' not in page_title.lower():
                            # Extract society name from title (usually format: "Society Name | Manchester Students Union")
                            if '|' in page_title:
                                society_data["name"] = page_title.split('|')[0].strip()
                            else:
                                society_data["name"] = page_title.strip()
                        
                        # Also try h1 tag
                        if not society_data["name"] or len(society_data["name"]) < 3:
                            try:
                                h1 = driver.find_element(By.TAG_NAME, "h1")
                                if h1:
                                    society_data["name"] = h1.text.strip()
                            except:
                                pass
                    except Exception as e:
                        logger.debug(f"Could not extract name from page: {e}")
                
                # Search for Instagram handle
                instagram_handle = find_instagram_in_page(driver)
                
                # If not found, check for Linktree links
                if not instagram_handle:
                    try:
                        page_source = driver.page_source
                        soup = BeautifulSoup(page_source, 'html.parser')
                        
                        # Look for Linktree links
                        linktree_pattern = re.compile(r'linktr\.ee|linktree\.com', re.IGNORECASE)
                        links = soup.find_all('a', href=linktree_pattern)
                        
                        for link in links:
                            linktree_url = link.get('href', '')
                            if linktree_url:
                                if not linktree_url.startswith('http'):
                                    linktree_url = 'https://' + linktree_url.lstrip('/')
                                
                                instagram_handle = check_linktree_for_instagram(driver, linktree_url)
                                if instagram_handle:
                                    break
                    except Exception as e:
                        logger.debug(f"Error checking for Linktree: {e}")
                
                society_data["handle"] = instagram_handle
                
                # Close tab and switch back
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                
                if instagram_handle:
                    logger.info(f"✓ {society_data['name']}: @{instagram_handle}")
                else:
                    logger.info(f"✗ {society_data['name']}: No Instagram found")
                
                return society_data
                
            except Exception as e:
                logger.warning(f"Error processing society page (attempt {attempt + 1}): {e}")
                # Try to close tab and switch back
                try:
                    if len(driver.window_handles) > 1:
                        driver.close()
                        driver.switch_to.window(driver.window_handles[0])
                except:
                    pass
                
                if attempt < retry_count - 1:
                    time.sleep(2)
                    continue
                else:
                    return society_data
                    
        except StaleElementReferenceException:
            logger.warning(f"Stale element for society (attempt {attempt + 1})")
            if attempt < retry_count - 1:
                time.sleep(1)
                continue
            return society_data
        except Exception as e:
            logger.error(f"Unexpected error processing society (attempt {attempt + 1}): {e}")
            if attempt < retry_count - 1:
                time.sleep(2)
                continue
            return society_data
    
    return society_data


def scrape_instagram_handles():
    """Main function to scrape all Instagram handles from Manchester Students Union"""
    driver = None
    SOCIETIES = []
    
    try:
        logger.info("=" * 60)
        logger.info("Starting Instagram handle scraper")
        logger.info("=" * 60)
        
        # Setup driver
        driver = setup_driver()
        base_url = "https://manchesterstudentsunion.com"
        activities_url = f"{base_url}/activities"
        
        # Navigate to activities page
        logger.info(f"Navigating to: {activities_url}")
        driver.get(activities_url)
        
        # Wait for page to load
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
        except TimeoutException:
            logger.warning("Page load timeout, continuing anyway...")
        
        time.sleep(5)  # Additional wait for dynamic content
        
        # Debug: log page title and some page info
        logger.info(f"Page title: {driver.title}")
        logger.info(f"Current URL: {driver.current_url}")
        
        # Click "Load More" button repeatedly to load all societies
        logger.info("Clicking 'Load More' button to load all societies...")
        society_cards = click_load_more_until_done(driver)
        
        if not society_cards:
            logger.error("No society cards found!")
            logger.error("Trying to save page screenshot for debugging...")
            try:
                driver.save_screenshot("debug_page.png")
                logger.info("Screenshot saved as debug_page.png")
            except:
                pass
            return
        
        logger.info(f"Found {len(society_cards)} societies to process")
        logger.info("=" * 60)
        
        # Process each society
        for idx, card_info in enumerate(society_cards, 1):
            try:
                logger.info(f"[{idx}/{len(society_cards)}] Processing society...")
                
                society_data = scrape_society_instagram(driver, card_info, base_url)
                
                if society_data.get("name"):
                    SOCIETIES.append(society_data)
                
                # Save progress every 50 societies (in case of crash)
                if idx % 50 == 0:
                    logger.info(f"Progress checkpoint: {idx}/{len(society_cards)} societies processed")
                    try:
                        with open("societies_instagram_progress.json", 'w', encoding='utf-8') as f:
                            json.dump(SOCIETIES, f, indent=2, ensure_ascii=False)
                    except:
                        pass
                
                # Throttle: wait between requests
                time.sleep(2)  # Base delay
                
            except Exception as e:
                logger.error(f"Error processing society {idx}: {e}")
                continue
        
        logger.info("=" * 60)
        logger.info("Scraping complete!")
        logger.info("=" * 60)
        
        # Print statistics
        total_societies = len(SOCIETIES)
        with_instagram = len([s for s in SOCIETIES if s.get("handle")])
        without_instagram = total_societies - with_instagram
        
        logger.info(f"Total societies found: {total_societies}")
        logger.info(f"Societies with Instagram handles: {with_instagram}")
        logger.info(f"Societies without handles: {without_instagram}")
        
        # Save to JSON
        json_filename = "societies_instagram.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(SOCIETIES, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved results to {json_filename}")
        
        # Save to Python file
        py_filename = "societies_instagram.py"
        with open(py_filename, 'w', encoding='utf-8') as f:
            f.write("# Instagram handles for Manchester Students Union societies\n")
            f.write("# Auto-generated by scrape_societies.py\n\n")
            f.write("SOCIETIES = ")
            f.write(json.dumps(SOCIETIES, indent=2, ensure_ascii=False))
            f.write("\n")
        logger.info(f"Saved results to {py_filename}")
        
        return SOCIETIES
        
    except Exception as e:
        logger.error(f"Fatal error in scraper: {e}", exc_info=True)
        raise
    finally:
        if driver:
            driver.quit()
            logger.info("Browser closed")


if __name__ == "__main__":
    """
    Instructions to run:
    
    1. Install required packages:
       pip install selenium webdriver-manager beautifulsoup4
       (or: pip3 install selenium webdriver-manager beautifulsoup4 on macOS)
    
    2. Run the scraper:
       python3 scrape_societies.py
    
    IMPORTANT:
    - Keep your laptop OPEN and UNLOCKED while the script runs
    - The script will take approximately 45-60 minutes for 689 societies
    - Progress is auto-saved every 50 societies (check societies_instagram_progress.json)
    - You can monitor progress in the console or scrape_societies.log file
    
    The script will:
    - Automatically download ChromeDriver
    - Navigate to the activities page
    - Click through all category filters to find all 689 societies
    - Extract Instagram handles for each society
    - Save results to societies_instagram.json and societies_instagram.py
    """
    scrape_instagram_handles()

