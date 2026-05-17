"""
News data collector using News API.
"""

from newsapi import NewsApiClient
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any

from src.utils.config import get_api_key, logger, config
from src.database import db_manager


class NewsCollector:
    """Collector for financial news articles."""
    
    def __init__(self):
        """Initialize News API client."""
        try:
            api_key = get_api_key('NEWS_API_KEY')
            self.newsapi = NewsApiClient(api_key=api_key)
            self.sources = config['news']['sources']
            self.keywords = config['news']['keywords']
            logger.info("NewsCollector initialized successfully")
        except ValueError as e:
            logger.warning(f"NewsCollector initialization failed: {e}")
            self.newsapi = None
    
    def get_latest_news(self, query: str = None, days_back: int = 1) -> List[Dict[str, Any]]:
        """
        Get latest news articles.
        
        Args:
            query: Search query. If None, uses configured keywords
            days_back: Number of days to look back
            
        Returns:
            List of news articles
        """
        if self.newsapi is None:
            logger.error("News API not initialized")
            return []
        
        if query is None:
            query = ' OR '.join(self.keywords)
        
        try:
            # Calculate date range
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days_back)
            
            # Fetch articles
            response = self.newsapi.get_everything(
                q=query,
                from_param=from_date.strftime('%Y-%m-%d'),
                to=to_date.strftime('%Y-%m-%d'),
                language='en',
                sort_by='publishedAt',
                page_size=config['news']['max_articles_per_fetch']
            )
            
            articles = response.get('articles', [])
            logger.info(f"Fetched {len(articles)} news articles")
            
            return articles
            
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return []
    
    def get_news_by_source(self, source: str, days_back: int = 1) -> List[Dict[str, Any]]:
        """
        Get news from specific source.
        
        Args:
            source: News source ID
            days_back: Number of days to look back
            
        Returns:
            List of news articles
        """
        if self.newsapi is None:
            return []
        
        try:
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days_back)
            
            response = self.newsapi.get_everything(
                sources=source,
                from_param=from_date.strftime('%Y-%m-%d'),
                to=to_date.strftime('%Y-%m-%d'),
                language='en',
                sort_by='publishedAt'
            )
            
            return response.get('articles', [])
            
        except Exception as e:
            logger.error(f"Error fetching news from {source}: {e}")
            return []
    
    def save_news_to_db(self, articles: List[Dict[str, Any]], related_assets: str = None):
        """
        Save news articles to database.
        
        Args:
            articles: List of news articles
            related_assets: Comma-separated list of related asset IDs
        """
        if not articles:
            logger.warning("No articles to save")
            return
        
        session = db_manager.get_session()
        saved_count = 0
        
        try:
            for article in articles:
                # Parse published date
                published_str = article.get('publishedAt')
                if published_str:
                    published_at = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
                else:
                    published_at = datetime.now()
                
                # Determine related assets from title/description
                if related_assets is None:
                    related_assets = self._extract_related_assets(
                        article.get('title', '') + ' ' + article.get('description', '')
                    )
                
                db_manager.add_news_data(
                    session=session,
                    title=article.get('title', 'No title'),
                    description=article.get('description'),
                    content=article.get('content'),
                    source=article.get('source', {}).get('name'),
                    author=article.get('author'),
                    url=article.get('url'),
                    published_at=published_at,
                    related_assets=related_assets
                )
                saved_count += 1
            
            db_manager.commit_session(session)
            logger.info(f"Saved {saved_count} news articles to database")
            
        except Exception as e:
            logger.error(f"Error saving news to database: {e}")
            session.rollback()
        finally:
            db_manager.close_session(session)
    
    def _extract_related_assets(self, text: str) -> str:
        """
        Extract related cryptocurrency/stock mentions from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Comma-separated list of asset IDs
        """
        if not text:
            return ''
        
        text_lower = text.lower()
        related = []
        
        # Check for cryptocurrency mentions
        crypto_keywords = {
            'bitcoin': 'bitcoin',
            'btc': 'bitcoin',
            'ethereum': 'ethereum',
            'eth': 'ethereum',
            'cardano': 'cardano',
            'ada': 'cardano',
            'solana': 'solana',
            'sol': 'solana',
            'ripple': 'ripple',
            'xrp': 'ripple'
        }
        
        for keyword, asset_id in crypto_keywords.items():
            if keyword in text_lower and asset_id not in related:
                related.append(asset_id)
        
        # Check for stock mentions
        stock_keywords = {
            'apple': 'AAPL',
            'aapl': 'AAPL',
            'tesla': 'TSLA',
            'tsla': 'TSLA',
            'microsoft': 'MSFT',
            'msft': 'MSFT',
            'google': 'GOOGL',
            'googl': 'GOOGL',
            'nvidia': 'NVDA',
            'nvda': 'NVDA'
        }
        
        for keyword, asset_id in stock_keywords.items():
            if keyword in text_lower and asset_id not in related:
                related.append(asset_id)
        
        return ','.join(related)
    
    def collect_and_save(self):
        """Collect latest news and save to database."""
        logger.info("Starting news collection...")
        
        # Collect news for each keyword
        for keyword in self.keywords:
            articles = self.get_latest_news(query=keyword, days_back=1)
            self.save_news_to_db(articles)
        
        logger.info("News collection completed")


if __name__ == "__main__":
    # Test the collector
    collector = NewsCollector()
    
    # Initialize database
    db_manager.create_tables()
    
    # Collect and save news
    collector.collect_and_save()
