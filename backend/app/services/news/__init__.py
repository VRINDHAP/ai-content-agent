"""
News Services Package.
Exposes RSSFetcher, NewsParser, DuplicateChecker, NewsStorage, NewsCollectorEngine, and load_rss_sources.
"""

from app.services.news.duplicate_checker import DuplicateChecker
from app.services.news.news_collector import NewsCollectorEngine
from app.services.news.news_parser import NewsParser, ParsedNewsItem
from app.services.news.news_storage import NewsStorage
from app.services.news.rss_fetcher import RSSFetcher
from app.services.news.rss_sources import DEFAULT_RSS_SOURCES, load_rss_sources

__all__ = [
    "DEFAULT_RSS_SOURCES",
    "DuplicateChecker",
    "NewsCollectorEngine",
    "NewsParser",
    "ParsedNewsItem",
    "NewsStorage",
    "RSSFetcher",
    "load_rss_sources",
]
