"""
Database models for Keynopsis MVP
Using SQLAlchemy ORM with SQLite
"""

import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from contextlib import contextmanager

# Base class for all models
Base = declarative_base()


class Keyword(Base):
    """Keywords to track (e.g., '양자컴퓨터', 'AI 반도체')"""
    __tablename__ = 'keywords'

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String(255), nullable=False, unique=True)
    lang = Column(String(2), default='ko')  # 'ko' or 'en'
    priority = Column(Integer, default=2)  # 1=high, 2=medium, 3=low
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    articles = relationship('Article', back_populates='keyword')
    topic_snapshots = relationship('TopicSnapshot', back_populates='keyword')
    newsletter_issues = relationship('NewsletterIssue', back_populates='keyword')

    def __repr__(self):
        return f"<Keyword(id={self.id}, text='{self.text}', priority={self.priority})>"


class Article(Base):
    """Collected news articles"""
    __tablename__ = 'articles'

    id = Column(Integer, primary_key=True, autoincrement=True)
    url = Column(Text, nullable=False, unique=True)
    url_hash = Column(String(64), nullable=False, index=True)
    title = Column(Text, nullable=False)
    publisher = Column(String(255))
    published_at = Column(DateTime)
    content_excerpt = Column(Text)  # First 500 chars
    lang = Column(String(2), default='ko')
    source_type = Column(String(50), default='rss')  # 'rss' or 'search'
    source_credibility = Column(Float, default=0.5)
    keyword_id = Column(Integer, ForeignKey('keywords.id'))
    collected_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    keyword = relationship('Keyword', back_populates='articles')

    def __repr__(self):
        return f"<Article(id={self.id}, title='{self.title[:50]}...')>"


class TopicSnapshot(Base):
    """Daily/periodic topic scoring snapshots"""
    __tablename__ = 'topic_snapshots'

    id = Column(Integer, primary_key=True, autoincrement=True)
    keyword_id = Column(Integer, ForeignKey('keywords.id'))
    date_range_start = Column(DateTime)
    date_range_end = Column(DateTime)
    volume = Column(Integer, default=0)  # Number of articles
    freshness_score = Column(Float, default=0.0)
    total_score = Column(Float, default=0.0)
    top_terms = Column(Text)  # JSON array of top co-occurring terms
    top_article_ids = Column(Text)  # JSON array of article IDs
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    keyword = relationship('Keyword', back_populates='topic_snapshots')

    def get_top_terms(self):
        """Parse JSON top_terms"""
        if self.top_terms:
            return json.loads(self.top_terms)
        return []

    def get_top_article_ids(self):
        """Parse JSON top_article_ids"""
        if self.top_article_ids:
            return json.loads(self.top_article_ids)
        return []

    def __repr__(self):
        return f"<TopicSnapshot(id={self.id}, keyword_id={self.keyword_id}, score={self.total_score})>"


class NewsletterIssue(Base):
    """Generated newsletter issues"""
    __tablename__ = 'newsletter_issues'

    id = Column(Integer, primary_key=True, autoincrement=True)
    keyword_id = Column(Integer, ForeignKey('keywords.id'))
    status = Column(String(20), default='draft')  # 'draft', 'approved', 'sent'
    subject = Column(Text)
    summary_6lines = Column(Text)
    risk_note = Column(Text)
    links = Column(Text)  # JSON array of {title, url, publisher}
    assets = Column(Text)  # JSON array of {ticker, name, metrics}
    chart_image_path = Column(String(500))
    scheduled_send_at = Column(DateTime)
    sent_at = Column(DateTime)
    recipient_emails = Column(Text)  # JSON array
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    keyword = relationship('Keyword', back_populates='newsletter_issues')

    def get_links(self):
        """Parse JSON links"""
        if self.links:
            return json.loads(self.links)
        return []

    def get_assets(self):
        """Parse JSON assets"""
        if self.assets:
            return json.loads(self.assets)
        return []

    def get_recipient_emails(self):
        """Parse JSON recipient emails"""
        if self.recipient_emails:
            return json.loads(self.recipient_emails)
        return []

    def __repr__(self):
        return f"<NewsletterIssue(id={self.id}, status='{self.status}', keyword_id={self.keyword_id})>"


class TickerDictionary(Base):
    """Dictionary of stock tickers and ETFs"""
    __tablename__ = 'ticker_dictionary'

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(20), nullable=False, unique=True, index=True)
    name = Column(String(255), nullable=False)
    name_kr = Column(String(255))
    type = Column(String(10), default='stock')  # 'stock' or 'etf'
    country = Column(String(2), default='US')  # 'US', 'KR'
    sector = Column(String(100))
    themes = Column(Text)  # JSON array
    keywords = Column(Text)  # JSON array for matching
    last_updated = Column(DateTime, default=datetime.utcnow)

    def get_themes(self):
        """Parse JSON themes"""
        if self.themes:
            return json.loads(self.themes)
        return []

    def get_keywords(self):
        """Parse JSON keywords"""
        if self.keywords:
            return json.loads(self.keywords)
        return []

    def __repr__(self):
        return f"<TickerDictionary(ticker='{self.ticker}', name='{self.name}')>"


# Database setup
def get_engine(database_url=None):
    """Create database engine"""
    if database_url is None:
        # Default to SQLite in data directory
        db_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'keynopsis.db')
        database_url = f'sqlite:///{db_path}'

    engine = create_engine(database_url, echo=False)
    return engine


def init_db(database_url=None):
    """Initialize database - create all tables"""
    engine = get_engine(database_url)
    Base.metadata.create_all(engine)
    print(f"✅ Database initialized: {engine.url}")
    return engine


def get_session(database_url=None):
    """Get database session"""
    engine = get_engine(database_url)
    Session = sessionmaker(bind=engine)
    return Session()


@contextmanager
def session_scope(database_url=None):
    """Provide a transactional scope for database operations"""
    session = get_session(database_url)
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


if __name__ == '__main__':
    # Test database creation
    print("Creating database...")
    init_db()
    print("Database created successfully!")

    # Test adding a keyword
    from sqlalchemy.orm import Session
    session = get_session()

    # Add sample keyword
    keyword = Keyword(text='양자컴퓨터', lang='ko', priority=1)
    session.add(keyword)
    session.commit()

    print(f"Added keyword: {keyword}")

    # Query
    all_keywords = session.query(Keyword).all()
    print(f"All keywords: {all_keywords}")

    session.close()
    print("✅ Database test completed!")
