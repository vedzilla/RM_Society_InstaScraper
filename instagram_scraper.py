"""
Instagram scraper using instaloader
Fetches latest posts from society accounts
"""
import instaloader
import time
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InstagramScraper:
    def __init__(self, username: str, password: str):
        """
        Initialize Instagram scraper
        
        Args:
            username: Instagram account username (use dedicated account)
            password: Instagram account password
        """
        self.loader = instaloader.Instaloader(
            download_pictures=False,
            download_videos=False,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False,
        )
        
        try:
            # Try to load session if exists
            self.loader.load_session_from_file(username)
            logger.info(f"Loaded existing session for {username}")
        except FileNotFoundError:
            # Login if no session exists
            logger.info(f"Logging in as {username}...")
            self.loader.login(username, password)
            self.loader.save_session_to_file()
            logger.info("Session saved")
    
    def get_latest_posts(
        self, 
        handle: str, 
        hours_back: int = 24,
        max_posts: int = 3  # Very conservative to minimize requests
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
        try:
            profile = instaloader.Profile.from_username(
                self.loader.context, 
                handle
            )
            
            posts = []
            cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
            
            logger.info(f"Fetching posts from @{handle}...")
            
            for post in profile.get_posts():
                if post.date_utc < cutoff_time:
                    break
                    
                if len(posts) >= max_posts:
                    break
                
                post_data = {
                    "post_id": post.shortcode,
                    "handle": handle,
                    "caption": post.caption or "",
                    "post_url": f"https://www.instagram.com/p/{post.shortcode}/",
                    "image_url": post.url if post.typename == "GraphImage" else None,
                    "video_url": post.video_url if post.typename == "GraphVideo" else None,
                    "posted_at": post.date_utc.isoformat(),
                    "likes": post.likes,
                    "is_video": post.is_video,
                }
                
                posts.append(post_data)
                
                # Rate limiting: random delay between posts (be conservative)
                time.sleep(random.uniform(3, 7))
            
            logger.info(f"Found {len(posts)} new posts from @{handle}")
            return posts
            
        except instaloader.exceptions.ProfileNotExistsException:
            logger.error(f"Profile @{handle} does not exist")
            return []
        except instaloader.exceptions.LoginRequiredException:
            logger.error("Login required - session may have expired")
            raise
        except Exception as e:
            logger.error(f"Error fetching posts from @{handle}: {e}")
            return []
    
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
        
        for society in societies:
            handle = society["handle"]
            posts = self.get_latest_posts(handle, hours_back=hours_back)
            
            # Add society name to each post
            for post in posts:
                post["society_name"] = society["name"]
            
            all_posts.extend(posts)
            
            # Rate limiting: delay between different accounts (extra conservative to avoid bans)
            if society != societies[-1]:  # Don't delay after last account
                delay = random.uniform(20, 35)
                logger.info(f"Waiting {delay:.1f}s before next account (rate limiting)...")
                time.sleep(delay)
        
        return all_posts

