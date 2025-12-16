"""
LLM-based event extractor
Uses OpenAI to extract structured event data from Instagram captions
"""
import openai
from typing import Dict, Optional
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EventExtractor:
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        """
        Initialize LLM event extractor
        
        Args:
            api_key: OpenAI API key
            model: Model to use (gpt-4o-mini is cheaper, gpt-4o is more accurate)
        """
        # Initialize OpenAI client properly
        self.client = openai.OpenAI(api_key=api_key)
        self.model = model
    
    def extract_event_details(self, post: Dict) -> Optional[Dict]:
        """
        Extract event details from Instagram post using LLM
        
        Args:
            post: Instagram post dict with caption, image_url, etc.
            
        Returns:
            Structured event data or None if not an event
        """
        caption = post.get("caption", "")
        
        if not caption or len(caption.strip()) < 10:
            return None
        
        prompt = f"""You are analyzing an Instagram post from a University of Manchester society to extract event information.

Post caption:
{caption}

Extract event details and return ONLY valid JSON in this exact format:
{{
  "is_event": true/false,
  "title": "Event name (max 100 chars)",
  "description": "Clean, engaging description for students (2-3 sentences, max 300 chars)",
  "start_time": "ISO 8601 datetime if found, else null",
  "end_time": "ISO 8601 datetime if found, else null",
  "location": "Location if mentioned, else null",
  "signup_url": "URL from caption if found, else null",
  "confidence": 0.0-1.0
}}

Rules:
- Set is_event to false if this is NOT about an event (e.g., general post, announcement, photo dump)
- Only extract if there's a clear event (social, talk, workshop, mixer, etc.)
- Parse dates carefully (UK format: dd/mm/yyyy or "Monday 15th January")
- Extract signup links (forms.gle, eventbrite, etc.)
- If location is mentioned, extract it
- Keep description friendly and student-focused
- If confidence < 0.7, set is_event to false

Return ONLY the JSON, no other text."""

        try:
            # Use client instance
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that extracts event information from social media posts. Always return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=500,
            )
            
            content = response.choices[0].message.content.strip()
            
            # Remove markdown code blocks if present
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            
            event_data = json.loads(content)
            
            # Log analysis for all posts (even if not events)
            is_event = event_data.get("is_event", False)
            confidence = event_data.get("confidence", 0)
            title = event_data.get("title", "N/A")
            
            logger.info("=" * 60)
            logger.info(f"LLM Analysis for post: {post.get('post_id', 'unknown')}")
            logger.info(f"Caption preview: {caption[:100]}...")
            logger.info(f"Is Event: {is_event}")
            logger.info(f"Confidence: {confidence:.2f}")
            logger.info(f"Title: {title}")
            if is_event:
                logger.info(f"Start Time: {event_data.get('start_time', 'N/A')}")
                logger.info(f"Location: {event_data.get('location', 'N/A')}")
                logger.info(f"Signup URL: {event_data.get('signup_url', 'N/A')}")
            logger.info("=" * 60)
            
            # Only return if it's actually an event
            if is_event and confidence >= 0.7:
                # Add metadata from post
                event_data["instagram_post_url"] = post.get("post_url")
                event_data["instagram_image_url"] = post.get("image_url")
                event_data["society_name"] = post.get("society_name")
                event_data["society_handle"] = post.get("handle")
                event_data["raw_caption"] = caption
                
                # If post has a signup_url (from bio link), use it if LLM didn't find one
                if post.get("signup_url") and not event_data.get("signup_url"):
                    event_data["signup_url"] = post.get("signup_url")
                    logger.info(f"Using bio link as signup URL: {post.get('signup_url')}")
                
                logger.info(f"✅ EVENT DETECTED: {event_data.get('title')}")
                return event_data
            else:
                reason = "Not an event" if not is_event else f"Confidence too low ({confidence:.2f} < 0.7)"
                logger.info(f"❌ Not processing: {reason}")
                return None
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.error(f"Response was: {content[:200]}")
            return None
        except Exception as e:
            logger.error(f"Error extracting event details: {e}")
            return None

