import scrapy
import json
from datetime import datetime
from typing import Generator, Dict, Any
import os

class TourismSpider(scrapy.Spider):
    name = 'tourism'
    allowed_domains = ['example-tourism.com']
    start_urls = ['https://example-tourism.com/attractions']

    custom_settings = {
        'DOWNLOAD_DELAY': 5,
        'CONCURRENT_REQUESTS': 1,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
        'COOKIES_ENABLED': False,
        'USER_AGENT': 'Mozilla/5.0 (compatible; TourismDataCrawler/1.0; +https://example.com/bot)',
        'FEED_FORMAT': 'json',
        'FEED_URI': f'data/raw/{datetime.now().strftime("%Y/%m/%d")}/attractions.json',
    }

    def parse(self, response):
        attraction_links = response.css('.attraction-card::attr(href)').getall()
        
        for link in attraction_links:
            yield response.follow(link, callback=self.parse_attraction)

    def parse_attraction(self, response):
        yield {
            'id': self._extract_id(response.url),
            'name': response.css('.attraction-name::text').get(),
            'location': {
                'city': response.css('.city::text').get(),
                'country': response.css('.country::text').get(),
                'coordinates': {
                    'lat': float(response.css('.latitude::text').get() or '0'),
                    'lng': float(response.css('.longitude::text').get() or '0'),
                }
            },
            'category': response.css('.category::text').get(),
            'rating': float(response.css('.rating::text').get() or '0'),
            'review_count': int(response.css('.review-count::text').get() or '0'),
            'description': response.css('.description::text').get(),
            'price_range': response.css('.price-range::text').get(),
            'opening_hours': response.css('.opening-hours::text').get(),
            'tags': response.css('.tag::text').getall(),
            'source': self.allowed_domains[0],
            'crawl_time': datetime.now().isoformat(),
        }

    def _extract_id(self, url: str) -> str:
        return url.split('/')[-1] if url else ''


class HotelSpider(scrapy.Spider):
    name = 'hotel'
    allowed_domains = ['example-hotels.com']
    start_urls = ['https://example-hotels.com/hotels']

    custom_settings = {
        'DOWNLOAD_DELAY': 5,
        'CONCURRENT_REQUESTS': 1,
        'FEED_FORMAT': 'json',
        'FEED_URI': f'data/raw/{datetime.now().strftime("%Y/%m/%d")}/hotels.json',
    }

    def parse(self, response):
        hotel_links = response.css('.hotel-card::attr(href)').getall()
        
        for link in hotel_links:
            yield response.follow(link, callback=self.parse_hotel)

    def parse_hotel(self, response):
        yield {
            'id': self._extract_id(response.url),
            'name': response.css('.hotel-name::text').get(),
            'location': {
                'city': response.css('.city::text').get(),
                'country': response.css('.country::text').get(),
                'address': response.css('.address::text').get(),
            },
            'star_rating': int(response.css('.star-rating::text').get() or '0'),
            'rating': float(response.css('.guest-rating::text').get() or '0'),
            'review_count': int(response.css('.review-count::text').get() or '0'),
            'amenities': response.css('.amenity::text').getall(),
            'price_per_night': {
                'currency': response.css('.currency::text').get(),
                'amount': float(response.css('.price::text').get() or '0'),
            },
            'source': self.allowed_domains[0],
            'crawl_time': datetime.now().isoformat(),
        }

    def _extract_id(self, url: str) -> str:
        return url.split('/')[-1] if url else ''
