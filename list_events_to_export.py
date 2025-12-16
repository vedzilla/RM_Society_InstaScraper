"""
List all events that will be exported (for saving data before deletion)
"""
import sqlite3
import json
from datetime import datetime, timezone
from typing import List, Dict, Optional
from societies_instagram import SOCIETIES as ALL_SOCIETIES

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
        dt_str = dt_str.replace('Z', '+00:00')
        if '+' not in dt_str and dt_str.count(':') == 2:
            dt_str += '+00:00'
        return datetime.fromisoformat(dt_str)
    except Exception as e:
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
    """Filter events to only include those starting after Dec 7th and not ended"""
    now = datetime.now(timezone.utc)
    filtered = []
    
    for event in events:
        start_time_str = event.get("start_time")
        if not start_time_str:
            continue
        
        start_time = parse_datetime(start_time_str)
        if not start_time:
            continue
        
        # Must start after December 7th, 2024
        if start_time < CUTOFF_DATE:
            continue
        
        # Must not have ended yet
        if start_time < now:
            time_diff = now - start_time
            if time_diff.total_seconds() > 24 * 3600:  # More than 24 hours ago
                continue
        
        filtered.append(event)
    
    return filtered


def main():
    """List all events that will be exported"""
    print("=" * 80)
    print("EVENTS TO BE EXPORTED (44 total)")
    print("=" * 80)
    print(f"Filter: Start after {CUTOFF_DATE.strftime('%Y-%m-%d')} and not ended")
    print("=" * 80)
    print()
    
    all_events = get_all_events_from_db()
    filtered_events = filter_events(all_events)
    
    # Sort by start_time
    filtered_events.sort(key=lambda x: x.get("start_time") or "")
    
    print(f"Total events to export: {len(filtered_events)}\n")
    
    for i, event in enumerate(filtered_events, 1):
        print(f"{i}. {event['title']}")
        print(f"   Society: {event['society_name']} (@{event['society_handle']})")
        print(f"   Start Time: {event['start_time']}")
        if event.get('location'):
            print(f"   Location: {event['location']}")
        if event.get('post_ids'):
            print(f"   Post IDs: {', '.join(event['post_ids'][:3])}")
            if len(event['post_ids']) > 3:
                print(f"   ... and {len(event['post_ids']) - 3} more")
        print()
    
    # Also save to JSON file
    output_file = "events_to_export.json"
    with open(output_file, 'w') as f:
        json.dump(filtered_events, f, indent=2, default=str)
    
    print(f"\n✅ Event data saved to: {output_file}")
    print("=" * 80)


if __name__ == "__main__":
    main()



