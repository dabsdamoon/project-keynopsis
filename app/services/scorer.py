"""
Topic Scorer Service
Scores and ranks topics based on volume, freshness, and other metrics
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import Counter

from app.models import TopicSnapshot, Article, Keyword, session_scope
from app.utils import get_logger

logger = get_logger()


class TopicScorer:
    """Scores topics based on collected articles"""

    def __init__(self):
        self.scores = {}

    def score_keyword(self, keyword: Keyword, days_back: int = 7) -> Optional[TopicSnapshot]:
        """
        Score a keyword based on recent articles

        Args:
            keyword: Keyword to score
            days_back: Number of days to look back

        Returns:
            TopicSnapshot object or None
        """
        logger.info(f"Scoring keyword: {keyword.text}")

        date_end = datetime.now()
        date_start = date_end - timedelta(days=days_back)

        with session_scope() as session:
            # Get articles for this keyword in the date range
            articles = session.query(Article).filter(
                Article.keyword_id == keyword.id,
                Article.published_at >= date_start,
                Article.published_at <= date_end
            ).all()

            if not articles:
                logger.warning(f"No articles found for keyword: {keyword.text}")
                return None

            # Calculate metrics
            volume = len(articles)
            freshness_score = self._calculate_freshness(articles)
            total_score = self._calculate_total_score(volume, freshness_score)

            # Extract top terms
            top_terms = self._extract_top_terms(articles)

            # Get top article IDs
            top_article_ids = [str(a.id) for a in articles[:10]]

            # Create snapshot
            snapshot = TopicSnapshot(
                keyword_id=keyword.id,
                date_range_start=date_start,
                date_range_end=date_end,
                volume=volume,
                freshness_score=freshness_score,
                total_score=total_score,
                top_terms=json.dumps(top_terms, ensure_ascii=False),
                top_article_ids=json.dumps(top_article_ids)
            )

            session.add(snapshot)
            session.commit()

            logger.info(f"Scored {keyword.text}: volume={volume}, freshness={freshness_score:.2f}, total={total_score:.2f}")

            return snapshot

    def _calculate_freshness(self, articles: List[Article]) -> float:
        """Calculate freshness score (0-1) based on recency"""
        if not articles:
            return 0.0

        now = datetime.now()
        scores = []

        for article in articles:
            if not article.published_at:
                continue

            # Days since publication
            days_ago = (now - article.published_at).days

            # Exponential decay: score = 1 / (1 + days_ago)
            score = 1 / (1 + days_ago)
            scores.append(score)

        return sum(scores) / len(scores) if scores else 0.0

    def _calculate_total_score(self, volume: int, freshness_score: float) -> float:
        """Calculate total score using weighted formula"""
        # Simple formula: 70% volume, 30% freshness
        # Normalize volume (assume max 100 articles)
        volume_norm = min(volume / 100.0, 1.0)

        total = (0.7 * volume_norm) + (0.3 * freshness_score)
        return total * 100  # Scale to 0-100

    def _extract_top_terms(self, articles: List[Article], top_n: int = 10) -> List[str]:
        """Extract top co-occurring terms from articles"""
        # Simple implementation: extract words from titles
        all_words = []

        for article in articles:
            title_words = article.title.split()
            # Filter out common words and keep substantive words
            filtered_words = [
                word for word in title_words
                if len(word) > 2 and not self._is_common_word(word)
            ]
            all_words.extend(filtered_words)

        # Count frequencies
        counter = Counter(all_words)
        top_terms = [word for word, count in counter.most_common(top_n)]

        return top_terms

    def _is_common_word(self, word: str) -> bool:
        """Check if word is a common stop word"""
        common_words = {
            '있는', '하는', '되는', '대한', '위한', '있다', '한다', '된다',
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'
        }
        return word.lower() in common_words

    def score_all_active_keywords(self) -> List[TopicSnapshot]:
        """Score all active keywords"""
        snapshots = []

        with session_scope() as session:
            keywords = session.query(Keyword).filter_by(active=True).all()

            for keyword in keywords:
                snapshot = self.score_keyword(keyword)
                if snapshot:
                    snapshots.append(snapshot)

        logger.info(f"Scored {len(snapshots)} keywords")
        return snapshots

    def get_top_topics(self, limit: int = 5) -> List[TopicSnapshot]:
        """Get top topics by score"""
        with session_scope() as session:
            snapshots = session.query(TopicSnapshot).order_by(
                TopicSnapshot.total_score.desc()
            ).limit(limit).all()

            return snapshots


def test_scorer():
    """Test the scorer"""
    from app.models import init_db

    init_db()

    logger.info("Testing scorer...")

    scorer = TopicScorer()
    snapshots = scorer.score_all_active_keywords()

    logger.info(f"Scored {len(snapshots)} topics")

    for snapshot in snapshots:
        logger.info(f"  - Keyword ID {snapshot.keyword_id}: score={snapshot.total_score:.2f}, volume={snapshot.volume}")


if __name__ == '__main__':
    test_scorer()
