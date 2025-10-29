"""
Chart Visualizer Service
Generates charts and visualizations for newsletters
"""

import os
from datetime import datetime, timedelta
from typing import List, Optional
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from collections import Counter

from app.models import Article, Keyword, TopicSnapshot, session_scope
from app.utils import get_logger, get_config

logger = get_logger()
Config = get_config()


class ChartVisualizer:
    """Generates charts for newsletters"""

    def __init__(self):
        # Set matplotlib style
        plt.style.use('seaborn-v0_8-darkgrid')

    def generate_trend_chart(self, keyword: Keyword, days: int = 30) -> Optional[str]:
        """
        Generate trend chart showing article volume over time

        Args:
            keyword: Keyword to chart
            days: Number of days to show

        Returns:
            Path to saved chart image
        """
        logger.info(f"Generating trend chart for: {keyword.text}")

        try:
            date_end = datetime.now()
            date_start = date_end - timedelta(days=days)

            with session_scope() as session:
                # Get articles
                articles = session.query(Article).filter(
                    Article.keyword_id == keyword.id,
                    Article.published_at >= date_start,
                    Article.published_at <= date_end
                ).all()

                if not articles:
                    logger.warning("No articles found for chart")
                    return None

                # Count articles by date
                date_counts = Counter()
                for article in articles:
                    if article.published_at:
                        date_key = article.published_at.date()
                        date_counts[date_key] += 1

                # Sort dates
                dates = sorted(date_counts.keys())
                counts = [date_counts[d] for d in dates]

                # Create plot
                fig, ax = plt.subplots(figsize=(10, 5))

                ax.plot(dates, counts, marker='o', linestyle='-', linewidth=2, markersize=6)
                ax.set_xlabel('날짜', fontsize=12)
                ax.set_ylabel('기사 수', fontsize=12)
                ax.set_title(f'[{keyword.text}] 언급량 추이 (최근 {days}일)', fontsize=14, fontweight='bold')

                # Format x-axis
                ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
                ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, days // 10)))
                plt.xticks(rotation=45)

                ax.grid(True, alpha=0.3)
                plt.tight_layout()

                # Save chart
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"trend_{keyword.id}_{timestamp}.png"
                filepath = os.path.join(Config.get_images_dir(), filename)

                plt.savefig(filepath, dpi=150, bbox_inches='tight')
                plt.close()

                logger.info(f"Chart saved: {filepath}")

                return filepath

        except Exception as e:
            logger.error(f"Error generating trend chart: {e}")
            return None

    def generate_asset_card_simple(self, assets: List[dict], keyword_text: str) -> Optional[str]:
        """
        Generate a simple asset card visualization

        Args:
            assets: List of asset dictionaries
            keyword_text: Keyword text for title

        Returns:
            Path to saved image
        """
        logger.info(f"Generating asset card for {len(assets)} assets")

        try:
            if not assets:
                return None

            # Create figure
            fig, ax = plt.subplots(figsize=(10, 2 * len(assets)))
            ax.axis('off')

            # Title
            title_text = f"[{keyword_text}] 관련 종목/ETF"
            ax.text(0.5, 0.95, title_text, ha='center', va='top',
                   fontsize=16, fontweight='bold', transform=ax.transAxes)

            # Asset cards
            y_pos = 0.85
            for asset in assets:
                # Asset name and ticker
                name_text = f"{asset['name']} ({asset['ticker']})"
                ax.text(0.05, y_pos, name_text, ha='left', va='top',
                       fontsize=12, fontweight='bold', transform=ax.transAxes)

                # Metrics
                metrics = asset.get('metrics', {})
                metrics_text = f"1M: {metrics.get('1M', 'N/A')} | 3M: {metrics.get('3M', 'N/A')} | 1Y: {metrics.get('1Y', 'N/A')}"
                ax.text(0.05, y_pos - 0.05, metrics_text, ha='left', va='top',
                       fontsize=10, transform=ax.transAxes)

                # Sector and type
                info_text = f"유형: {asset.get('type', 'N/A')} | 섹터: {asset.get('sector', 'N/A')}"
                ax.text(0.05, y_pos - 0.09, info_text, ha='left', va='top',
                       fontsize=9, color='gray', transform=ax.transAxes)

                y_pos -= 0.2

            plt.tight_layout()

            # Save
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"assets_{timestamp}.png"
            filepath = os.path.join(Config.get_images_dir(), filename)

            plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close()

            logger.info(f"Asset card saved: {filepath}")

            return filepath

        except Exception as e:
            logger.error(f"Error generating asset card: {e}")
            return None


def test_visualizer():
    """Test the visualizer"""
    from app.models import init_db

    init_db()

    logger.info("Testing visualizer...")

    with session_scope() as session:
        keyword = session.query(Keyword).first()

        if not keyword:
            logger.error("No keywords found")
            return

        visualizer = ChartVisualizer()

        # Test trend chart
        chart_path = visualizer.generate_trend_chart(keyword, days=30)
        if chart_path:
            logger.info(f"Trend chart created: {chart_path}")

        # Test asset card
        test_assets = [
            {
                'ticker': 'AAPL',
                'name': 'Apple Inc.',
                'type': 'stock',
                'sector': 'Technology',
                'metrics': {'1M': '+5.2%', '3M': '+12.8%', '1Y': '+34.1%'}
            },
            {
                'ticker': 'QQQ',
                'name': 'Invesco QQQ ETF',
                'type': 'etf',
                'sector': 'Technology',
                'metrics': {'1M': '+7.1%', '3M': '+15.3%', '1Y': '+42.7%'}
            }
        ]

        asset_card_path = visualizer.generate_asset_card_simple(test_assets, keyword.text)
        if asset_card_path:
            logger.info(f"Asset card created: {asset_card_path}")


if __name__ == '__main__':
    test_visualizer()
