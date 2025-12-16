"""
Export filtered events to Base44
Filters events that:
- Start after December 7th, 2024
- Have not ended yet (end_time > now, or start_time > now if no end_time)
"""
import sqlite3
import json
import logging
from datetime import datetime, timezone
from typing import List, Dict, Optional
from base44_client import Base44Client
from config import BASE44_WEBHOOK_URL, BASE44_API_KEY
from societies_instagram import SOCIETIES as ALL_SOCIETIES

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# December 7th, 2024 cutoff date
CUTOFF_DATE = datetime(2024, 12, 7, 0, 0, 0, tzinfo=timezone.utc)


def get_society_name(handle: str) -> str:
    """Get society name from handle"""
    for society in ALL_SOCIETIES:
        if society.get("handle") == handle:
            return society.get("name", handle)
    return handle


def parse_datetime(dt_str: Optional[str]) -> Optional[datetime]:
    """Parse ISO datetime string"""
    if not dt_str:
        return None
    try:
        # Handle various ISO formats
        dt_str = dt_str.replace('Z', '+00:00')
        if '+' not in dt_str and dt_str.count(':') == 2:
            dt_str += '+00:00'
        return datetime.fromisoformat(dt_str)
    except Exception as e:
        logger.warning(f"Failed to parse datetime '{dt_str}': {e}")
        return None


def get_all_events_from_db() -> List[Dict]:
    """Get all events from unique_events table"""
    conn = sqlite3.connect("scraper.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            event_fingerprint,
            society_handle,
            event_title,
            event_location,
            start_time,
            first_seen_at,
            post_ids
        FROM unique_events
        ORDER BY start_time ASC, first_seen_at ASC
    """)
    
    events = []
    for row in cursor.fetchall():
        fingerprint, society_handle, title, location, start_time, first_seen_at, post_ids_json = row
        post_ids = json.loads(post_ids_json) if post_ids_json else []
        
        # Try to get additional data from events_sent
        additional_data = {}
        if post_ids:
            cursor.execute("""
                SELECT base44_response
                FROM events_sent
                WHERE post_id = ?
                ORDER BY sent_at DESC
                LIMIT 1
            """, (post_ids[0],))
            sent_row = cursor.fetchone()
            if sent_row and sent_row[0]:
                try:
                    response_data = json.loads(sent_row[0])
                    # If Base44 returned the event data, we might have more info
                    # But typically it just returns success/event_id
                    pass
                except:
                    pass
        
        events.append({
            "event_fingerprint": fingerprint,
            "society_handle": society_handle,
            "society_name": get_society_name(society_handle),
            "title": title,
            "location": location or None,
            "start_time": start_time or None,
            "first_seen_at": first_seen_at,
            "post_ids": post_ids
        })
    
    conn.close()
    return events


def filter_events(events: List[Dict]) -> List[Dict]:
    """
    Filter events to only include:
    - Start after December 7th, 2024
    - Not ended yet
    """
    now = datetime.now(timezone.utc)
    filtered = []
    
    for event in events:
        start_time_str = event.get("start_time")
        if not start_time_str:
            # Events without start_time - skip them (can't filter by date)
            logger.info(f"Skipping event '{event['title']}' - no start_time")
            continue
        
        start_time = parse_datetime(start_time_str)
        if not start_time:
            logger.warning(f"Could not parse start_time for '{event['title']}': {start_time_str}")
            continue
        
        # Must start after December 7th, 2024
        if start_time < CUTOFF_DATE:
            logger.info(f"Skipping event '{event['title']}' - starts before Dec 7: {start_time}")
            continue
        
        # Must not have ended yet
        # If no end_time, check if start_time is in the future
        # If end_time exists, check if it's in the future
        if start_time < now:
            # Event has started, but might still be ongoing
            # For now, we'll include events that started recently (within last 24 hours)
            # as they might still be ongoing
            time_diff = now - start_time
            if time_diff.total_seconds() > 24 * 3600:  # More than 24 hours ago
                logger.info(f"Skipping event '{event['title']}' - started more than 24h ago: {start_time}")
                continue
        
        filtered.append(event)
    
    return filtered


def reconstruct_event_payload(event: Dict) -> Dict:
    """
    Reconstruct full event payload for Base44
    Note: We don't have all original data, so some fields will be minimal
    """
    # Get first post_id to try to get more data
    post_id = event.get("post_ids", [None])[0] if event.get("post_ids") else None
    
    # Try to get image_url and instagram_post_url from post_id
    # (We'd need to store this, but for now we'll construct what we can)
    instagram_post_url = None
    if post_id:
        # Post IDs are typically Instagram post shortcodes
        # Format: https://www.instagram.com/p/{shortcode}/
        if "/" in post_id:
            instagram_post_url = f"https://www.instagram.com/p/{post_id.split('/')[-1]}/"
        else:
            instagram_post_url = f"https://www.instagram.com/p/{post_id}/"
    
    payload = {
        "society_name": event.get("society_name", event.get("society_handle", "")),
        "society_handle": event.get("society_handle", ""),
        "title": event.get("title", ""),
        "description": f"Event from {event.get('society_name', event.get('society_handle', ''))}. Check Instagram for full details.",
        "start_time": event.get("start_time"),
        "end_time": None,  # We don't have this stored
        "location": event.get("location"),
        "signup_url": None,  # We don't have this stored
        "image_url": None,  # We don't have this stored
        "instagram_post_url": instagram_post_url,
        "raw_caption": None,  # We don't have this stored
        "status": "draft",
    }
    
    return payload


def export_events_to_base44(events: List[Dict], base44_client: Base44Client) -> Dict:
    """Export events to Base44 and return stats"""
    total = len(events)
    successful = 0
    failed = 0
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Exporting {total} events to Base44...")
    logger.info(f"{'='*60}\n")
    
    for i, event in enumerate(events, 1):
        payload = reconstruct_event_payload(event)
        
        logger.info(f"[{i}/{total}] Exporting: {payload['title']} ({payload['start_time']})")
        
        if base44_client.send_event(payload):
            successful += 1
            logger.info(f"✅ Success")
        else:
            failed += 1
            logger.error(f"❌ Failed")
        
        # Small delay to avoid rate limiting
        import time
        time.sleep(0.5)
    
    return {
        "total": total,
        "successful": successful,
        "failed": failed
    }


def main():
    """Main export function"""
    logger.info("=" * 60)
    logger.info("EVENT EXPORT SCRIPT")
    logger.info("=" * 60)
    logger.info(f"Cutoff date: {CUTOFF_DATE.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    logger.info(f"Current time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    logger.info("=" * 60)
    
    # Get all events from database
    logger.info("\n📥 Fetching all events from database...")
    all_events = get_all_events_from_db()
    logger.info(f"Found {len(all_events)} total events in database")
    
    # Filter events
    logger.info("\n🔍 Filtering events...")
    logger.info(f"  - Must start after: {CUTOFF_DATE.strftime('%Y-%m-%d')}")
    logger.info(f"  - Must not have ended (or started more than 24h ago)")
    
    filtered_events = filter_events(all_events)
    logger.info(f"\n✅ {len(filtered_events)} events pass the filter")
    
    if not filtered_events:
        logger.warning("No events to export!")
        return
    
    # Show preview
    logger.info("\n📋 Preview of events to export (first 10):")
    for i, event in enumerate(filtered_events[:10], 1):
        start_time = event.get("start_time", "N/A")
        logger.info(f"  {i}. {event['title']} - {start_time}")
    if len(filtered_events) > 10:
        logger.info(f"  ... and {len(filtered_events) - 10} more")
    
    # Confirm before exporting
    logger.info("\n" + "=" * 60)
    logger.info("READY TO EXPORT")
    logger.info("=" * 60)
    logger.info(f"Total events to export: {len(filtered_events)}")
    logger.info("\n⚠️  IMPORTANT: Make sure you have DELETED all current events in Base44!")
    logger.info("Press Enter to continue with export, or Ctrl+C to cancel...")
    
    try:
        input()
    except KeyboardInterrupt:
        logger.info("\n❌ Export cancelled by user")
        return
    
    # Initialize Base44 client
    base44_client = Base44Client(BASE44_WEBHOOK_URL, api_key=BASE44_API_KEY)
    
    # Export events
    stats = export_events_to_base44(filtered_events, base44_client)
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("EXPORT COMPLETE")
    logger.info("=" * 60)
    logger.info(f"Total events: {stats['total']}")
    logger.info(f"✅ Successful: {stats['successful']}")
    logger.info(f"❌ Failed: {stats['failed']}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()



