"""
Configuration for Instagram scraper
"""
import os
from dotenv import load_dotenv
from societies_instagram import SOCIETIES as SCRAPED_SOCIETIES

load_dotenv()

# Instagram credentials
INSTAGRAM_USERNAME = os.getenv("INSTAGRAM_USERNAME")
INSTAGRAM_PASSWORD = os.getenv("INSTAGRAM_PASSWORD")

# OpenAI API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Base44 webhook
BASE44_WEBHOOK_URL = os.getenv("BASE44_WEBHOOK_URL")
BASE44_API_KEY = os.getenv("BASE44_API_KEY")  # API key for webhook authentication

# Rate limiting (seconds)
REQUEST_DELAY_MIN = int(os.getenv("REQUEST_DELAY_MIN", "3"))
REQUEST_DELAY_MAX = int(os.getenv("REQUEST_DELAY_MAX", "10"))

# Societies to monitor (loaded from scraped data)
# Using all scraped societies from societies_instagram.py
SOCIETIES = SCRAPED_SOCIETIES

# Filter out societies without valid Instagram handles
# (Remove None handles and invalid placeholders like "instagram.com" or "manchester_su")
SOCIETIES = [
    s for s in SOCIETIES 
    if s.get("handle") 
    and s.get("handle") != "instagram.com" 
    and s.get("handle") != "manchester_su"
    and s.get("handle") is not None
]

# For testing with a subset, uncomment and modify:
# SOCIETIES = SOCIETIES[0:10]  # First 10 societies for testing


