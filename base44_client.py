"""
Client to send events to Base44 webhook
"""
import requests
import logging
from typing import Dict, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Base44Client:
    def __init__(self, webhook_url: str, api_key: Optional[str] = None):
        """
        Initialize Base44 webhook client
        
        Args:
            webhook_url: Base44 webhook endpoint URL
            api_key: API key for webhook authentication (optional)
        """
        self.webhook_url = webhook_url
        self.api_key = api_key
    
    def send_event(self, event_data: Dict) -> bool:
        """
        Send event to Base44 webhook
        
        Args:
            event_data: Structured event data from LLM extractor
            
        Returns:
            True if successful, False otherwise
        """
        payload = {
            "society_name": event_data.get("society_name"),
            "society_handle": event_data.get("society_handle"),
            "title": event_data.get("title"),
            "description": event_data.get("description"),
            "start_time": event_data.get("start_time"),
            "end_time": event_data.get("end_time"),
            "location": event_data.get("location"),
            "signup_url": event_data.get("signup_url"),
            "image_url": event_data.get("instagram_image_url"),
            "instagram_post_url": event_data.get("instagram_post_url"),
            "raw_caption": event_data.get("raw_caption"),
            "status": "draft",  # You'll review and approve in Base44
        }
        
        try:
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["X-API-Key"] = self.api_key
                # Alternative header name if Base44 uses different convention
                # headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                logger.info(f"Successfully sent event to Base44: {event_data.get('title')}")
                return True
            else:
                logger.error(f"Base44 webhook returned {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error sending event to Base44: {e}")
            return False

