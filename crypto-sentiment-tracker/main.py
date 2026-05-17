"""
Main script to initialize database and collect initial data.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.database import db_manager
from src.data_collection import CryptoDataCollector, NewsCollector
from src.sentiment_analysis import SentimentAnalyzer
from src.utils.config import logger


def initialize_database():
    """Create database tables."""
    logger.info("Initializing database...")
    db_manager.create_tables()
    logger.info("Database initialized successfully!")


def collect_initial_data():
    """Collect initial historical and current data."""
    logger.info("Starting initial data collection...")
    
    # Initialize collectors
    crypto_collector = CryptoDataCollector()
    news_collector = NewsCollector()
    
    # Collect crypto prices
    logger.info("Collecting current cryptocurrency prices...")
    crypto_collector.save_current_prices_to_db()
    
    # Collect historical crypto data (optional - takes time)
    collect_historical = input("\nDo you want to collect 30 days of historical price data? (y/n): ")
    if collect_historical.lower() == 'y':
        logger.info("Collecting historical cryptocurrency data (this may take a few minutes)...")
        crypto_collector.save_historical_prices_to_db(days=30)
    
    # Collect news
    logger.info("Collecting latest news articles...")
    news_collector.collect_and_save()
    
    logger.info("Initial data collection completed!")


def analyze_existing_news():
    """Analyze sentiment for existing news articles."""
    logger.info("Analyzing sentiment for existing news...")
    
    from src.database import NewsData
    
    analyzer = SentimentAnalyzer()
    session = db_manager.get_session()
    
    try:
        # Get news without sentiment scores
        news_items = session.query(NewsData).filter(
            NewsData.sentiment_score == None
        ).all()
        
        logger.info(f"Found {len(news_items)} news articles to analyze")
        
        for news in news_items:
            text = news.title + " " + (news.description or "")
            result = analyzer.analyze(text)
            
            news.sentiment_score = result['ensemble_score']
            news.sentiment_label = result['sentiment_label']
        
        session.commit()
        logger.info(f"Sentiment analysis completed for {len(news_items)} articles")
        
    except Exception as e:
        logger.error(f"Error analyzing news sentiment: {e}")
        session.rollback()
    finally:
        db_manager.close_session(session)


def main():
    """Main setup function."""
    print("=" * 60)
    print("Crypto & Stock Sentiment Tracker - Setup")
    print("=" * 60)
    
    # Step 1: Initialize database
    print("\n[1/3] Initializing database...")
    initialize_database()
    
    # Step 2: Collect initial data
    print("\n[2/3] Collecting initial data...")
    collect_initial_data()
    
    # Step 3: Analyze sentiment
    print("\n[3/3] Analyzing sentiment...")
    analyze_existing_news()
    
    print("\n" + "=" * 60)
    print("Setup completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Copy .env.example to .env and add your API keys")
    print("2. Run the dashboard: streamlit run dashboard/app.py")
    print("3. Visit http://localhost:8501 in your browser")
    print("\nEnjoy your Crypto Sentiment Tracker! 📈")


if __name__ == "__main__":
    main()
