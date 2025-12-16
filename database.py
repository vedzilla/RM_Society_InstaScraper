"""
Simple database to track processed posts and avoid duplicates
Uses SQLite (no setup needed) or can be upgraded to Postgres
"""
import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Optional, Dict
import logging
import hashlib
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PostDatabase:
    def __init__(self, db_path: str = "scraper.db"):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Create tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Table to track processed posts
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS processed_posts (
                post_id TEXT PRIMARY KEY,
                society_handle TEXT,
                processed_at TIMESTAMP,
                event_extracted BOOLEAN,
                sent_to_base44 BOOLEAN
            )
        """)
        
        # Table to track events sent (for debugging)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events_sent (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT,
                event_title TEXT,
                sent_at TIMESTAMP,
                base44_response TEXT
            )
        """)
        
        # Table to track unique events (for duplicate detection)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS unique_events (
                event_fingerprint TEXT PRIMARY KEY,
                society_handle TEXT,
                event_title TEXT,
                event_location TEXT,
                start_time TEXT,
                first_seen_at TIMESTAMP,
                post_ids TEXT
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized: {self.db_path}")
    
    def is_processed(self, post_id: str) -> bool:
        """Check if a post has already been processed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT 1 FROM processed_posts WHERE post_id = ?",
            (post_id,)
        )
        result = cursor.fetchone()
        conn.close()
        
        return result is not None
    
    def mark_processed(
        self, 
        post_id: str, 
        society_handle: str,
        event_extracted: bool = False,
        sent_to_base44: bool = False
    ):
        """Mark a post as processed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO processed_posts 
            (post_id, society_handle, processed_at, event_extracted, sent_to_base44)
            VALUES (?, ?, ?, ?, ?)
        """, (
            post_id,
            society_handle,
            datetime.utcnow().isoformat(),
            event_extracted,
            sent_to_base44
        ))
        
        conn.commit()
        conn.close()
    
    def log_event_sent(
        self,
        post_id: str,
        event_title: str,
        base44_response: Optional[str] = None
    ):
        """Log that an event was sent to Base44"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO events_sent (post_id, event_title, sent_at, base44_response)
            VALUES (?, ?, ?, ?)
        """, (
            post_id,
            event_title,
            datetime.utcnow().isoformat(),
            json.dumps(base44_response) if base44_response else None
        ))
        
        conn.commit()
        conn.close()
    
    def get_stats(self) -> dict:
        """Get statistics about processed posts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM processed_posts")
        total_processed = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM processed_posts WHERE event_extracted = 1")
        events_found = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM processed_posts WHERE sent_to_base44 = 1")
        events_sent = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM events_sent")
        total_events_logged = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_processed": total_processed,
            "events_found": events_found,
            "events_sent": events_sent,
            "total_events_logged": total_events_logged
        }
    
    def _normalize_title(self, title: str) -> str:
        """Normalize event title for comparison"""
        if not title:
            return ""
        # Lowercase, remove special chars, normalize spaces
        normalized = re.sub(r'[^\w\s]', '', title.lower())
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized
    
    def _normalize_location(self, location: str) -> str:
        """Normalize location for comparison"""
        if not location:
            return ""
        # Lowercase, remove special chars, normalize spaces
        normalized = re.sub(r'[^\w\s]', '', location.lower())
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized
    
    def _create_event_fingerprint(
        self, 
        society_handle: str,
        title: str,
        location: str,
        start_time: str
    ) -> str:
        """Create a unique fingerprint for an event"""
        # Normalize inputs
        norm_title = self._normalize_title(title)
        norm_location = self._normalize_location(location)
        
        # Extract date from start_time (ignore exact time for fingerprint)
        event_date = ""
        if start_time:
            try:
                # Parse ISO format datetime
                dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                event_date = dt.date().isoformat()  # Just the date
            except:
                # If parsing fails, use as-is (will be less accurate)
                event_date = start_time[:10] if len(start_time) >= 10 else start_time
        
        # Create fingerprint: society + normalized_title + normalized_location + date
        fingerprint_str = f"{society_handle}|{norm_title}|{norm_location}|{event_date}"
        
        # Hash it for storage
        return hashlib.md5(fingerprint_str.encode()).hexdigest()
    
    def is_duplicate_event(self, event_data: Dict) -> bool:
        """
        Check if this event is a duplicate of one we've already sent
        
        Duplicate criteria:
        - Same society handle
        - Same normalized title (fuzzy match)
        - Same normalized location
        - Same date (within 24 hours)
        
        Args:
            event_data: Event dict with society_handle, title, location, start_time
            
        Returns:
            True if duplicate, False if new event
        """
        society_handle = event_data.get("society_handle", "")
        title = event_data.get("title", "")
        location = event_data.get("location", "")
        start_time = event_data.get("start_time", "")
        
        if not society_handle or not title:
            return False  # Can't check duplicates without basic info
        
        # Create fingerprint
        fingerprint = self._create_event_fingerprint(
            society_handle, title, location, start_time
        )
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if we've seen this fingerprint before
        cursor.execute(
            "SELECT 1 FROM unique_events WHERE event_fingerprint = ?",
            (fingerprint,)
        )
        result = cursor.fetchone()
        conn.close()
        
        if result:
            logger.info(f"Duplicate event detected: {title} from @{society_handle}")
            return True
        
        return False
    
    def record_unique_event(
        self,
        event_data: Dict,
        post_id: str
    ):
        """Record a unique event (after sending to Base44)"""
        society_handle = event_data.get("society_handle", "")
        title = event_data.get("title", "")
        location = event_data.get("location", "")
        start_time = event_data.get("start_time", "")
        
        if not society_handle or not title:
            return
        
        fingerprint = self._create_event_fingerprint(
            society_handle, title, location, start_time
        )
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if already exists (shouldn't, but just in case)
        cursor.execute(
            "SELECT post_ids FROM unique_events WHERE event_fingerprint = ?",
            (fingerprint,)
        )
        existing = cursor.fetchone()
        
        if existing:
            # Update: add this post_id to the list
            existing_post_ids = json.loads(existing[0]) if existing[0] else []
            if post_id not in existing_post_ids:
                existing_post_ids.append(post_id)
            cursor.execute(
                "UPDATE unique_events SET post_ids = ? WHERE event_fingerprint = ?",
                (json.dumps(existing_post_ids), fingerprint)
            )
        else:
            # Insert new unique event
            cursor.execute("""
                INSERT INTO unique_events 
                (event_fingerprint, society_handle, event_title, event_location, start_time, first_seen_at, post_ids)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                fingerprint,
                society_handle,
                title,
                location or "",
                start_time or "",
                datetime.utcnow().isoformat(),
                json.dumps([post_id])
            ))
        
        conn.commit()
        conn.close()

