"""
Main scraper script
Runs periodically to fetch Instagram posts, extract events, and send to Base44
"""
import time
import logging
from datetime import datetime
# Use Selenium-based scraper (acts like real user, bypasses rate limits)
from instagram_scraper_selenium import InstagramScraper
# Alternative: from instagram_scraper import InstagramScraper  # Old Instaloader version
from llm_extractor import EventExtractor
from base44_client import Base44Client
from database import PostDatabase
from config import (
    INSTAGRAM_USERNAME,
    INSTAGRAM_PASSWORD,
    OPENAI_API_KEY,
    BASE44_WEBHOOK_URL,
    BASE44_API_KEY,
    SOCIETIES,
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_scraper():
    """Main scraper function"""
    logger.info("=" * 50)
    logger.info("Starting Instagram scraper run")
    logger.info("=" * 50)
    
    # Initialize components
    # headless=True for production (runs in background), False to see browser (for testing)
    scraper = InstagramScraper(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD, headless=True)
    extractor = EventExtractor(OPENAI_API_KEY)
    base44 = Base44Client(BASE44_WEBHOOK_URL, api_key=BASE44_API_KEY)
    db = PostDatabase()  # Track processed posts in database
    
    try:
        # Fetch posts from all societies
        all_posts = scraper.get_all_society_posts(SOCIETIES, hours_back=24)
        logger.info(f"Total posts fetched: {len(all_posts)}")
        
        events_found = 0
        events_sent = 0
        
        # Process each post
        for post in all_posts:
            post_id = post.get("post_id")
            society_handle = post.get("handle")
            
            # Skip if already processed
            if db.is_processed(post_id):
                logger.info(f"Skipping already processed post: {post_id}")
                continue
            
            # Extract event details using LLM
            event_data = extractor.extract_event_details(post)
            
            if event_data:
                events_found += 1
                logger.info(f"Event found: {event_data.get('title')}")
                
                # Check for duplicates (same society + title + location + time within 24h)
                if db.is_duplicate_event(event_data):
                    logger.info(f"⏭️  Skipping duplicate event: {event_data.get('title')} from @{society_handle}")
                    # Mark post as processed but don't send
                    db.mark_processed(post_id, society_handle, event_extracted=True, sent_to_base44=False)
                else:
                    # Send to Base44
                    if base44.send_event(event_data):
                        events_sent += 1
                        db.mark_processed(
                            post_id, 
                            society_handle,
                            event_extracted=True,
                            sent_to_base44=True
                        )
                        db.log_event_sent(post_id, event_data.get('title'))
                        # Record as unique event
                        db.record_unique_event(event_data, post_id)
                    else:
                        logger.warning(f"Failed to send event to Base44: {event_data.get('title')}")
                        db.mark_processed(post_id, society_handle, event_extracted=True)
            else:
                # Mark as processed even if not an event (to avoid re-checking)
                db.mark_processed(post_id, society_handle, event_extracted=False)
            
            # Rate limiting: small delay between LLM calls
            time.sleep(1)
        
        # Get database stats
        stats = db.get_stats()
        
        logger.info("=" * 50)
        logger.info(f"Scraper run complete:")
        logger.info(f"  Posts fetched this run: {len(all_posts)}")
        logger.info(f"  Events found this run: {events_found}")
        logger.info(f"  Events sent to Base44 this run: {events_sent}")
        logger.info("")
        logger.info(f"Database stats (all time):")
        logger.info(f"  Total posts processed: {stats['total_processed']}")
        logger.info(f"  Total events found: {stats['events_found']}")
        logger.info(f"  Total events sent: {stats['events_sent']}")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Error in scraper run: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    run_scraper()

