"""
Scheduler to run scraper periodically
Can be used with cron or as a standalone service
"""
import schedule
import time
import logging
from main import run_scraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_scheduled():
    """Run scraper on schedule"""
    try:
        run_scraper()
    except Exception as e:
        logger.error(f"Error in scheduled run: {e}", exc_info=True)


if __name__ == "__main__":
    # Schedule to run once per day at 2:00 AM (while you sleep)
    # This is safer and more cost-effective:
    # - Runs during off-peak hours
    # - Reduces Instagram rate-limit / ban risk
    # - Keeps OpenAI costs lower (1x per day vs 3x)
    schedule.every().day.at("02:00").do(run_scheduled)
    
    # Also run once immediately (optional - comment out if you don't want this)
    # logger.info("Running initial scraper run...")
    # run_scheduled()
    
    logger.info("Scheduler started. Running daily at 2:00 AM.")
    logger.info("Each run processes 690 societies (~5.6 hours)")
    logger.info("Press Ctrl+C to stop.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        logger.info("Scheduler stopped.")

