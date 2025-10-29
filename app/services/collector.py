"""
Article Collector Service
Collects news articles from RSS feeds and web search
"""

import hashlib
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import feedparser
import requests
from bs4 import BeautifulSoup
from newspaper import Article as NewspaperArticle
from urllib.parse import urlparse

from app.models import Article, Keyword, session_scope
from app.utils import get_logger, get_config

logger = get_logger()
Config = get_config()


class ArticleCollector:
    """Collects articles from various sources"""

    # Korean news RSS feeds
    RSS_FEEDS = [
        {
            'name': '한국경제',
            'url': 'https://www.hankyung.com/feed/economy',
            'lang': 'ko'
        },
        {
            'name': '매일경제',
            'url': 'https://www.mk.co.kr/rss/30300001/',
            'lang': 'ko'
        },
        {
            'name': '연합뉴스',
            'url': 'https://www.yonhapnewsagency.co.kr/rss/economy.xml',
            'lang': 'ko'
        },
        {
            'name': 'Bloomberg',
            'url': 'https://feeds.bloomberg.com/markets/news.rss',
            'lang': 'en'
        },
        {
            'name': 'Reuters Business',
            'url': 'https://www.reutersagency.com/feed/?taxonomy=best-topics&post_type=best',
            'lang': 'en'
        }
    ]

    def __init__(self):
        self.collected_count = 0
        self.duplicate_count = 0
        self.error_count = 0

    def collect_for_keyword(self, keyword: Keyword, days_back: int = None) -> List[Article]:
        """
        Collect articles for a specific keyword

        Args:
            keyword: Keyword object to collect for
            days_back: How many days back to collect (default from config)

        Returns:
            List of collected Article objects
        """
        logger.info(f"Starting collection for keyword: {keyword.text}")

        if days_back is None:
            days_back = Config.COLLECTION_DAYS_BACK

        cutoff_date = datetime.now() - timedelta(days=days_back)
        articles = []

        # 1. Collect from RSS feeds
        rss_articles = self._collect_from_rss(keyword, cutoff_date)
        articles.extend(rss_articles)

        # 2. Collect from web search (optional, simple implementation)
        # search_articles = self._collect_from_search(keyword, cutoff_date)
        # articles.extend(search_articles)

        logger.info(f"Collection complete: {self.collected_count} collected, {self.duplicate_count} duplicates, {self.error_count} errors")

        return articles

    def _collect_from_rss(self, keyword: Keyword, cutoff_date: datetime) -> List[Article]:
        """Collect articles from RSS feeds"""
        articles = []

        for feed_config in self.RSS_FEEDS:
            try:
                logger.info(f"Fetching RSS feed: {feed_config['name']}")
                feed = feedparser.parse(feed_config['url'])

                for entry in feed.entries[:20]:  # Limit to 20 per feed
                    # Check if article matches keyword
                    if not self._matches_keyword(entry, keyword):
                        continue

                    # Parse article
                    article = self._parse_rss_entry(entry, keyword, feed_config)

                    if article and article.published_at and article.published_at >= cutoff_date:
                        # Check for duplicates
                        if not self._is_duplicate(article.url_hash):
                            articles.append(article)
                            self.collected_count += 1
                        else:
                            self.duplicate_count += 1

                # Respect rate limits
                time.sleep(Config.REQUEST_DELAY_SECONDS)

            except Exception as e:
                logger.error(f"Error fetching RSS feed {feed_config['name']}: {e}")
                self.error_count += 1

        return articles

    def _matches_keyword(self, entry, keyword: Keyword) -> bool:
        """Check if RSS entry matches keyword"""
        keyword_lower = keyword.text.lower()

        # Check in title
        title = entry.get('title', '').lower()
        if keyword_lower in title:
            return True

        # Check in summary/description
        summary = entry.get('summary', '').lower()
        if keyword_lower in summary:
            return True

        return False

    def _parse_rss_entry(self, entry, keyword: Keyword, feed_config: Dict) -> Optional[Article]:
        """Parse RSS entry into Article object"""
        try:
            url = entry.get('link', '')
            if not url:
                return None

            # Generate URL hash for deduplication
            url_hash = hashlib.sha256(url.encode()).hexdigest()

            # Parse published date
            published_at = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                published_at = datetime(*entry.published_parsed[:6])

            # Get title
            title = entry.get('title', 'No Title')

            # Get summary/description
            summary = entry.get('summary', '')
            # Clean HTML tags from summary
            summary_clean = BeautifulSoup(summary, 'html.parser').get_text()
            content_excerpt = summary_clean[:500] if summary_clean else ''

            # Create Article object
            article = Article(
                url=url,
                url_hash=url_hash,
                title=title,
                publisher=feed_config['name'],
                published_at=published_at or datetime.now(),
                content_excerpt=content_excerpt,
                lang=feed_config['lang'],
                source_type='rss',
                source_credibility=0.8,  # RSS feeds are generally credible
                keyword_id=keyword.id
            )

            return article

        except Exception as e:
            logger.error(f"Error parsing RSS entry: {e}")
            return None

    def _is_duplicate(self, url_hash: str) -> bool:
        """Check if article with this URL hash already exists"""
        with session_scope() as session:
            existing = session.query(Article).filter_by(url_hash=url_hash).first()
            return existing is not None

    def save_articles(self, articles: List[Article]) -> int:
        """
        Save articles to database

        Returns:
            Number of articles saved
        """
        if not articles:
            return 0

        with session_scope() as session:
            for article in articles:
                try:
                    session.add(article)
                except Exception as e:
                    logger.error(f"Error saving article {article.url}: {e}")

        logger.info(f"Saved {len(articles)} articles to database")
        return len(articles)

    def collect_and_save(self, keyword: Keyword) -> int:
        """
        Convenience method: collect and save in one step

        Returns:
            Number of articles saved
        """
        articles = self.collect_for_keyword(keyword)
        saved = self.save_articles(articles)
        return saved

    def get_collection_stats(self) -> Dict:
        """Get collection statistics"""
        return {
            'collected': self.collected_count,
            'duplicates': self.duplicate_count,
            'errors': self.error_count
        }


def test_collector():
    """Test the collector"""
    from app.models import init_db

    # Initialize database
    init_db()

    # Create test keyword
    with session_scope() as session:
        # Check if keyword exists
        keyword = session.query(Keyword).filter_by(text='AI').first()

        if not keyword:
            keyword = Keyword(text='AI', lang='en', priority=1)
            session.add(keyword)
            session.commit()
            session.refresh(keyword)

        logger.info(f"Testing collector for keyword: {keyword.text}")

        # Collect articles
        collector = ArticleCollector()
        saved = collector.collect_and_save(keyword)

        logger.info(f"Test complete: {saved} articles collected and saved")
        logger.info(f"Stats: {collector.get_collection_stats()}")


if __name__ == '__main__':
    test_collector()
