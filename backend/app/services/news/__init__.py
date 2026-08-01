"""
News Services Package.
Exposes RSSFetcher, NewsParser, DuplicateChecker, NewsStorage, and NewsCollectorEngine.
"""

from app.services.news.duplicate_checker import DuplicateChecker
from app.services.news.news_collector import NewsCollectorEngine
from app.services.news.news_parser import NewsParser, ParsedNewsItem
from app.services.news.news_storage import NewsStorage
from app.services.news.rss_fetcher import RSSFetcher

__all__ = [
    "DuplicateChecker",
    "NewsCollectorEngine",
    "NewsParser",
    "ParsedNewsItem",
    "NewsStorage",
    "RSSFetcher",
]
