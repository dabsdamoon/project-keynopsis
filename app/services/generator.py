"""
Newsletter Generator Service
Generates newsletter content using LLM
"""

import json
import yfinance as yf
from typing import List, Dict, Optional
from datetime import datetime
from openai import OpenAI

from app.models import NewsletterIssue, TopicSnapshot, Article, Keyword, TickerDictionary, session_scope
from app.utils import get_logger, get_config, get_summary_prompt, get_email_subject

logger = get_logger()
Config = get_config()


class NewsletterGenerator:
    """Generates newsletter content using LLM"""

    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)

    def generate_for_snapshot(self, snapshot: TopicSnapshot) -> Optional[NewsletterIssue]:
        """
        Generate newsletter for a topic snapshot

        Args:
            snapshot: TopicSnapshot to generate newsletter for

        Returns:
            NewsletterIssue object
        """
        with session_scope() as session:
            keyword = session.query(Keyword).get(snapshot.keyword_id)
            if not keyword:
                logger.error(f"Keyword not found for snapshot {snapshot.id}")
                return None

            logger.info(f"Generating newsletter for keyword: {keyword.text}")

            # Get articles
            article_ids = snapshot.get_top_article_ids()
            if not article_ids:
                logger.error("No articles in snapshot")
                return None

            articles = session.query(Article).filter(
                Article.id.in_([int(aid) for aid in article_ids])
            ).limit(10).all()

            if not articles:
                logger.error("Articles not found")
                return None

            # Generate summary with LLM
            summary_data = self._generate_summary(keyword, articles)

            if not summary_data:
                logger.error("Failed to generate summary")
                return None

            # Match tickers/ETFs
            assets = self._match_assets(keyword, articles)

            # Create newsletter issue
            issue = NewsletterIssue(
                keyword_id=keyword.id,
                status='draft',
                subject=get_email_subject(keyword.text, keyword.lang),
                summary_6lines="\n".join(summary_data['summary_lines']),
                risk_note=summary_data['risk_note'],
                links=json.dumps(summary_data['top_links'], ensure_ascii=False),
                assets=json.dumps(assets, ensure_ascii=False)
            )

            session.add(issue)
            session.commit()

            logger.info(f"Newsletter generated: ID={issue.id}")

            return issue

    def _generate_summary(self, keyword: Keyword, articles: List[Article]) -> Optional[Dict]:
        """Generate summary using OpenAI"""
        try:
            # Prepare articles text
            articles_text = ""
            for i, article in enumerate(articles[:5], 1):  # Limit to 5 articles
                articles_text += f"\n[기사 {i}]\n"
                articles_text += f"제목: {article.title}\n"
                articles_text += f"언론사: {article.publisher}\n"
                articles_text += f"URL: {article.url}\n"
                articles_text += f"내용: {article.content_excerpt}\n"

            # Generate prompt
            prompt = get_summary_prompt(keyword.text, articles_text)

            logger.info("Calling OpenAI API...")

            # Call OpenAI
            response = self.client.chat.completions.create(
                model=Config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "당신은 금융 뉴스 분석 전문가입니다. JSON 형식으로만 응답하세요."},
                    {"role": "user", "content": prompt}
                ],
                temperature=Config.LLM_TEMPERATURE,
                max_tokens=1000,
                response_format={"type": "json_object"}
            )

            # Parse response
            content = response.choices[0].message.content
            data = json.loads(content)

            logger.info("OpenAI summary generated successfully")

            return data

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return None

    def _match_assets(self, keyword: Keyword, articles: List[Article]) -> List[Dict]:
        """Match relevant tickers and ETFs"""
        assets = []

        with session_scope() as session:
            # Simple keyword matching in ticker dictionary
            tickers = session.query(TickerDictionary).filter(
                TickerDictionary.keywords.like(f'%{keyword.text}%')
            ).limit(4).all()

            for ticker in tickers:
                asset_data = self._get_asset_data(ticker.ticker, ticker.name, ticker.type)
                if asset_data:
                    assets.append(asset_data)

            # If no matches, try to find by themes
            if not assets:
                # Get popular ETFs as fallback
                fallback_tickers = ['SPY', 'QQQ', 'VOO']
                for ticker_symbol in fallback_tickers[:2]:
                    asset_data = self._get_asset_data_by_symbol(ticker_symbol)
                    if asset_data:
                        assets.append(asset_data)

        logger.info(f"Matched {len(assets)} assets")
        return assets

    def _get_asset_data(self, ticker: str, name: str, asset_type: str) -> Optional[Dict]:
        """Get asset data from Yahoo Finance"""
        try:
            yf_ticker = yf.Ticker(ticker)
            info = yf_ticker.info
            hist = yf_ticker.history(period="1y")

            if hist.empty:
                return None

            # Calculate returns
            current_price = hist['Close'].iloc[-1] if len(hist) > 0 else 0
            price_1m = hist['Close'].iloc[-22] if len(hist) >= 22 else current_price
            price_3m = hist['Close'].iloc[-66] if len(hist) >= 66 else current_price
            price_1y = hist['Close'].iloc[0] if len(hist) > 0 else current_price

            return_1m = ((current_price - price_1m) / price_1m * 100) if price_1m > 0 else 0
            return_3m = ((current_price - price_3m) / price_3m * 100) if price_3m > 0 else 0
            return_1y = ((current_price - price_1y) / price_1y * 100) if price_1y > 0 else 0

            return {
                'ticker': ticker,
                'name': name,
                'type': asset_type,
                'sector': info.get('sector', 'N/A'),
                'current_price': f"${current_price:.2f}",
                'metrics': {
                    '1M': f"{return_1m:+.1f}%",
                    '3M': f"{return_3m:+.1f}%",
                    '1Y': f"{return_1y:+.1f}%"
                },
                'market_cap': info.get('marketCap', 'N/A'),
                'expense_ratio': info.get('expenseRatio', 'N/A') if asset_type == 'etf' else 'N/A'
            }

        except Exception as e:
            logger.warning(f"Could not fetch data for {ticker}: {e}")
            return None

    def _get_asset_data_by_symbol(self, ticker: str) -> Optional[Dict]:
        """Get asset data by ticker symbol only"""
        try:
            yf_ticker = yf.Ticker(ticker)
            info = yf_ticker.info
            name = info.get('longName', ticker)
            asset_type = 'etf' if 'ETF' in name.upper() else 'stock'

            return self._get_asset_data(ticker, name, asset_type)

        except Exception as e:
            logger.warning(f"Could not fetch data for {ticker}: {e}")
            return None


def test_generator():
    """Test the generator"""
    from app.models import init_db

    init_db()

    logger.info("Testing generator...")

    # Get latest snapshot
    with session_scope() as session:
        snapshot = session.query(TopicSnapshot).order_by(
            TopicSnapshot.created_at.desc()
        ).first()

        if not snapshot:
            logger.error("No snapshots found. Run scorer first.")
            return

        generator = NewsletterGenerator()
        issue = generator.generate_for_snapshot(snapshot)

        if issue:
            logger.info(f"Generated newsletter issue: ID={issue.id}")
            logger.info(f"Subject: {issue.subject}")
            logger.info(f"Summary: {issue.summary_6lines[:100]}...")
        else:
            logger.error("Failed to generate newsletter")


if __name__ == '__main__':
    test_generator()
