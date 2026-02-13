from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class TourismScraper:
    def __init__(self):
        self.settings = get_project_settings()
        self.process = CrawlerProcess(self.settings)

    def start_crawl(self) -> bool:
        logger.info(f"Starting crawler at {datetime.now().isoformat()}")
        try:
            self.process.crawl('tourism')
            self.process.crawl('hotel')
            self.process.start()
            logger.info("Crawler completed successfully")
            return True
        except Exception as e:
            logger.error(f"Crawler failed: {str(e)}")
            return False

    def crawl_attractions(self, location: str, date_range):
        logger.info(f"Crawling attractions for {location}")
        pass

    def crawl_hotels(self, location: str, date_range):
        logger.info(f"Crawling hotels for {location}")
        pass


if __name__ == '__main__':
    scraper = TourismScraper()
    scraper.start_crawl()
