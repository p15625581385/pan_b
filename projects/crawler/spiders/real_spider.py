"""
真实旅游数据爬虫配置
支持以下网站：
1. 马蜂窝 (Mafengwo) - 中文旅游社区
2. 穷游网 (Qyer) - 中文旅游攻略
3. 携程 (Ctrip) - 中文旅游预订
4. TripAdvisor - 国际旅游点评
5. Booking.com - 国际酒店预订
"""

import scrapy
import json
from datetime import datetime
from typing import Dict, List
import requests


class BaseTourismSpider(scrapy.Spider):
    """基础爬虫类"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
        })
    
    def parse_attraction(self, response):
        """解析景点信息的通用方法"""
        pass
    
    def save_data(self, data: List[Dict], filename: str):
        """保存数据到文件"""
        today = datetime.now().strftime("%Y/%m/%d")
        filepath = f"data/raw/{today}/{filename}"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"数据已保存到 {filepath}")


class MafengwoSpider(BaseTourismSpider):
    """马蜂窝景点爬虫"""
    name = 'mafengwo'
    allowed_domains = ['mafengwo.cn']
    start_urls = [
        'https://www.mafengwo.cn/jd/',
        'https://www.mafengwo.cn/gonglve/',
    ]
    
    custom_settings = {
        'DOWNLOAD_DELAY': 3,
        'CONCURRENT_REQUESTS': 2,
        'ROBOTSTXT_OBEY': True,
    }
    
    def parse(self, response):
        """解析马蜂窝首页"""
        self.logger.info(f"正在解析马蜂窝: {response.url}")
        
        # 提取热门景点链接
        attraction_links = response.css('.tn-item a::attr(href)').getall()
        attraction_links = [link for link in attraction_links if link and 'jd' in link]
        
        for link in attraction_links[:20]:  # 限制爬取数量
            full_url = response.urljoin(link)
            yield response.follow(full_url, callback=self.parse_attraction_page)
    
    def parse_attraction_page(self, response):
        """解析单个景点页面"""
        try:
            attraction = {
                'id': response.url.split('/')[-1].replace('.html', ''),
                'name': self._safe_extract(response.css('.title::text').get()),
                'location': {
                    'city': self._safe_extract(response.css('.poi-header .city::text').get()),
                    'country': '中国',
                },
                'category': self._safe_extract(response.css('.tag::text').get()),
                'rating': self._extract_rating(response.css('.score::text').get()),
                'review_count': self._extract_number(response.css('.review-count::text').get()),
                'description': self._safe_extract(response.css('.summary::text').get()),
                'price_range': self._safe_extract(response.css('.price::text').get()),
                'tags': response.css('.tags .tag::text').getall(),
                'source': 'mafengwo',
                'crawl_time': datetime.now().isoformat(),
                'url': response.url,
            }
            
            yield attraction
            
        except Exception as e:
            self.logger.error(f"解析景点页面失败: {response.url}, 错误: {str(e)}")
    
    def _safe_extract(self, text):
        """安全提取文本"""
        return text.strip() if text else None
    
    def _extract_rating(self, text):
        """提取评分"""
        if not text:
            return 0.0
        try:
            return float(text.strip())
        except:
            return 0.0
    
    def _extract_number(self, text):
        """提取数字"""
        if not text:
            return 0
        import re
        numbers = re.findall(r'\d+', text)
        return int(numbers[0]) if numbers else 0


class QyerSpider(BaseTourismSpider):
    """穷游网景点爬虫"""
    name = 'qyer'
    allowed_domains = ['qyer.com']
    start_urls = ['https://place.qyer.com/']
    
    custom_settings = {
        'DOWNLOAD_DELAY': 3,
        'CONCURRENT_REQUESTS': 2,
        'ROBOTSTXT_OBEY': True,
    }
    
    def parse(self, response):
        self.logger.info(f"正在解析穷游网: {response.url}")
        
        # 提取热门目的地
        destination_links = response.css('.poi-item a::attr(href)').getall()
        
        for link in destination_links[:20]:
            full_url = response.urljoin(link)
            yield response.follow(full_url, callback=self.parse_destination)
    
    def parse_destination(self, response):
        """解析目的地页面"""
        try:
            attraction = {
                'id': response.url.split('/')[-1],
                'name': self._safe_extract(response.css('h1::text').get()),
                'location': {
                    'city': self._safe_extract(response.css('.breadcrumb .last::text').get()),
                    'country': '中国',
                },
                'category': '景点',
                'rating': self._extract_rating(response.css('.rating::text').get()),
                'review_count': self._extract_number(response.css('.review-num::text').get()),
                'description': self._safe_extract(response.css('.intro::text').get()),
                'source': 'qyer',
                'crawl_time': datetime.now().isoformat(),
                'url': response.url,
            }
            
            yield attraction
            
        except Exception as e:
            self.logger.error(f"解析穷游景点失败: {response.url}, 错误: {str(e)}")
    
    def _safe_extract(self, text):
        """安全提取文本"""
        return text.strip() if text else None
    
    def _extract_rating(self, text):
        """提取评分"""
        if not text:
            return 0.0
        try:
            return float(text.strip())
        except:
            return 0.0
    
    def _extract_number(self, text):
        """提取数字"""
        if not text:
            return 0
        import re
        numbers = re.findall(r'\d+', text)
        return int(numbers[0]) if numbers else 0


class TripAdvisorSpider(BaseTourismSpider):
    """TripAdvisor 景点爬虫"""
    name = 'tripadvisor'
    allowed_domains = ['tripadvisor.com']
    start_urls = [
        'https://www.tripadvisor.com.cn/Attractions-g186338-Activities-Beijing.html',
    ]
    
    custom_settings = {
        'DOWNLOAD_DELAY': 5,
        'CONCURRENT_REQUESTS': 1,
        'ROBOTSTXT_OBEY': True,
    }
    
    def parse(self, response):
        self.logger.info(f"正在解析 TripAdvisor: {response.url}")
        
        # 提取景点列表
        attraction_items = response.css('.listing_title a::attr(href)').getall()
        
        for link in attraction_items[:15]:
            full_url = response.urljoin(link)
            yield response.follow(full_url, callback=self.parse_attraction_page)
    
    def parse_attraction_page(self, response):
        """解析景点详情页"""
        try:
            attraction = {
                'id': response.url.split('-')[-1] if '-' in response.url else '',
                'name': self._safe_extract(response.css('h1::text').get()),
                'location': {
                    'city': self._safe_extract(response.css('.breadcrumb a:last-child::text').get()),
                    'country': self._safe_extract(response.css('.breadcrumb a:first-child::text').get()),
                },
                'category': self._safe_extract(response.css('.type::text').get()),
                'rating': self._extract_rating(response.css('.rating::text').get()),
                'review_count': self._extract_number(response.css('.review-count::text').get()),
                'description': self._safe_extract(response.css('.description::text').get()),
                'price_range': self._safe_extract(response.css('.price::text').get()),
                'source': 'tripadvisor',
                'crawl_time': datetime.now().isoformat(),
                'url': response.url,
            }
            
            yield attraction
            
        except Exception as e:
            self.logger.error(f"解析 TripAdvisor 景点失败: {response.url}, 错误: {str(e)}")
    
    def _safe_extract(self, text):
        """安全提取文本"""
        return text.strip() if text else None
    
    def _extract_rating(self, text):
        """提取评分"""
        if not text:
            return 0.0
        try:
            rating = text.strip().split(' ')[0]
            return float(rating)
        except:
            return 0.0
    
    def _extract_number(self, text):
        """提取数字"""
        if not text:
            return 0
        import re
        numbers = re.findall(r'[\d,]+', text)
        if numbers:
            return int(numbers[0].replace(',', ''))
        return 0


class PriceSpider(BaseTourismSpider):
    """价格爬虫 - 获取实时价格信息"""
    name = 'prices'
    allowed_domains = ['ctrip.com', 'qunar.com', 'elong.com']
    start_urls = []
    
    custom_settings = {
        'DOWNLOAD_DELAY': 2,
        'CONCURRENT_REQUESTS': 1,
        'ROBOTSTXT_OBEY': True,
    }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 常见景点城市列表
        self.cities = [
            {'name': '北京', 'id': 1},
            {'name': '上海', 'id': 2},
            {'name': '杭州', 'id': 3},
            {'name': '西安', 'id': 4},
            {'name': '成都', 'id': 5},
        ]
    
    def start_requests(self):
        """生成初始请求"""
        today = datetime.now()
        
        for city in self.cities:
            # 生成未来7天的价格查询
            for i in range(7):
                date = (today + datetime.timedelta(days=i)).strftime('%Y-%m-%d')
                
                # 携程酒店价格查询 (示例URL)
                url = f'https://hotels.ctrip.com/hotels/list?city={city["id"]}&checkin={date}'
                
                yield scrapy.Request(
                    url=url,
                    callback=self.parse_hotel_price,
                    meta={'city': city['name'], 'date': date}
                )
    
    def parse_hotel_price(self, response):
        """解析酒店价格"""
        try:
            city = response.meta['city']
            date = response.meta['date']
            
            # 这里使用示例数据，实际爬取需要根据网站结构调整选择器
            price_data = {
                'city': city,
                'date': date,
                'avg_price': self._extract_avg_price(response),
                'min_price': self._extract_min_price(response),
                'max_price': self._extract_max_price(response),
                'source': 'ctrip',
                'crawl_time': datetime.now().isoformat(),
            }
            
            yield price_data
            
        except Exception as e:
            self.logger.error(f"解析价格失败: {response.url}, 错误: {str(e)}")
    
    def _extract_avg_price(self, response):
        """提取平均价格"""
        # 实际实现需要根据网站结构调整
        prices = response.css('.price::text').getall()
        if prices:
            price_list = [float(p.replace('¥', '').replace(',', '')) for p in prices if p]
            if price_list:
                return sum(price_list) / len(price_list)
        return 0.0
    
    def _extract_min_price(self, response):
        """提取最低价格"""
        prices = response.css('.price::text').getall()
        if prices:
            price_list = [float(p.replace('¥', '').replace(',', '')) for p in prices if p]
            if price_list:
                return min(price_list)
        return 0.0
    
    def _extract_max_price(self, response):
        """提取最高价格"""
        prices = response.css('.price::text').getall()
        if prices:
            price_list = [float(p.replace('¥', '').replace(',', '')) for p in prices if p]
            if price_list:
                return max(price_list)
        return 0.0
