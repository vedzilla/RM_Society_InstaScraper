from base44_client import Base44Client
from config import BASE44_WEBHOOK_URL, BASE44_API_KEY

def main():
    client = Base44Client(BASE44_WEBHOOK_URL, BASE44_API_KEY)

    test_event = {
        "society_name": "Test Society",
        "society_handle": "test_handle",
        "title": "Test Event from Python",
        "description": "Quick sanity check from test_base44.py",
        "start_time": "2025-01-01T18:00:00Z",
        "end_time": "2025-01-01T20:00:00Z",
        "location": "Manchester",
        "signup_url": "https://example.com/signup",
        "instagram_image_url": "https://example.com/image.jpg",
        "instagram_post_url": "https://instagram.com/p/test",
        "raw_caption": "Test caption",
    }

    ok = client.send_event(test_event)
    print("Send OK?", ok)

if __name__ == "__main__":
    main()