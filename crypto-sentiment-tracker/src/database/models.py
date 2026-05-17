"""
Database models and operations using SQLAlchemy.
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

from src.utils.config import PROJECT_ROOT, logger

Base = declarative_base()


class PriceData(Base):
    """Model for storing cryptocurrency and stock price data."""
    
    __tablename__ = 'price_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(String(50), nullable=False, index=True)  # e.g., 'bitcoin', 'AAPL'
    asset_type = Column(String(20), nullable=False)  # 'crypto' or 'stock'
    timestamp = Column(DateTime, nullable=False, index=True)
    price = Column(Float, nullable=False)
    volume = Column(Float)
    market_cap = Column(Float)
    price_change_24h = Column(Float)
    price_change_percentage_24h = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<PriceData(asset={self.asset_id}, price={self.price}, time={self.timestamp})>"


class NewsData(Base):
    """Model for storing news articles."""
    
    __tablename__ = 'news_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    content = Column(Text)
    source = Column(String(100))
    author = Column(String(200))
    url = Column(String(500), unique=True)
    published_at = Column(DateTime, index=True)
    sentiment_score = Column(Float)  # -1 to 1
    sentiment_label = Column(String(20))  # 'positive', 'negative', 'neutral'
    related_assets = Column(String(200))  # Comma-separated asset IDs
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<NewsData(title={self.title[:50]}, sentiment={self.sentiment_score})>"


class SocialMediaData(Base):
    """Model for storing social media posts (Reddit, Twitter)."""
    
    __tablename__ = 'social_media_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(String(20), nullable=False)  # 'reddit', 'twitter'
    post_id = Column(String(100), unique=True, nullable=False)
    author = Column(String(100))
    title = Column(String(500))
    text = Column(Text)
    url = Column(String(500))
    score = Column(Integer)  # upvotes, likes, etc.
    num_comments = Column(Integer)
    posted_at = Column(DateTime, index=True)
    sentiment_score = Column(Float)
    sentiment_label = Column(String(20))
    related_assets = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SocialMediaData(platform={self.platform}, post_id={self.post_id})>"


class SentimentAggregate(Base):
    """Model for storing aggregated sentiment scores."""
    
    __tablename__ = 'sentiment_aggregate'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(String(50), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    time_window = Column(String(20))  # '1h', '4h', '24h', etc.
    news_sentiment = Column(Float)
    social_sentiment = Column(Float)
    combined_sentiment = Column(Float)
    news_count = Column(Integer)
    social_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SentimentAggregate(asset={self.asset_id}, sentiment={self.combined_sentiment})>"


class Prediction(Base):
    """Model for storing price predictions."""
    
    __tablename__ = 'predictions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(String(50), nullable=False, index=True)
    model_name = Column(String(50), nullable=False)
    prediction_time = Column(DateTime, nullable=False)
    target_time = Column(DateTime, nullable=False, index=True)
    predicted_price = Column(Float, nullable=False)
    actual_price = Column(Float)
    confidence_lower = Column(Float)
    confidence_upper = Column(Float)
    features_used = Column(Text)  # JSON string of features
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Prediction(asset={self.asset_id}, model={self.model_name}, price={self.predicted_price})>"


class DatabaseManager:
    """Manager class for database operations."""
    
    def __init__(self, db_url: str = None):
        """
        Initialize database manager.
        
        Args:
            db_url: Database URL. If None, uses SQLite in data directory
        """
        if db_url is None:
            db_path = PROJECT_ROOT / "data" / "crypto_sentiment.db"
            db_url = f"sqlite:///{db_path}"
        
        self.engine = create_engine(db_url, echo=False)
        self.Session = sessionmaker(bind=self.engine)
        
        logger.info(f"Database initialized at: {db_url}")
    
    def create_tables(self):
        """Create all tables in the database."""
        Base.metadata.create_all(self.engine)
        logger.info("Database tables created successfully")
    
    def drop_tables(self):
        """Drop all tables from the database."""
        Base.metadata.drop_all(self.engine)
        logger.warning("All database tables dropped")
    
    def get_session(self):
        """Get a new database session."""
        return self.Session()
    
    def add_price_data(self, session, asset_id: str, asset_type: str, timestamp: datetime,
                      price: float, **kwargs):
        """Add price data to database."""
        price_data = PriceData(
            asset_id=asset_id,
            asset_type=asset_type,
            timestamp=timestamp,
            price=price,
            **kwargs
        )
        session.add(price_data)
    
    def add_news_data(self, session, title: str, url: str, published_at: datetime, **kwargs):
        """Add news data to database."""
        # Check if URL already exists
        existing = session.query(NewsData).filter_by(url=url).first()
        if existing:
            logger.debug(f"News article already exists: {url}")
            return
        
        news_data = NewsData(
            title=title,
            url=url,
            published_at=published_at,
            **kwargs
        )
        session.add(news_data)
    
    def add_social_data(self, session, platform: str, post_id: str, posted_at: datetime, **kwargs):
        """Add social media data to database."""
        # Check if post already exists
        existing = session.query(SocialMediaData).filter_by(post_id=post_id).first()
        if existing:
            logger.debug(f"Social media post already exists: {post_id}")
            return
        
        social_data = SocialMediaData(
            platform=platform,
            post_id=post_id,
            posted_at=posted_at,
            **kwargs
        )
        session.add(social_data)
    
    def commit_session(self, session):
        """Commit session changes."""
        try:
            session.commit()
            logger.debug("Database changes committed")
        except Exception as e:
            session.rollback()
            logger.error(f"Error committing to database: {e}")
            raise
    
    def close_session(self, session):
        """Close database session."""
        session.close()


# Create global database manager instance
db_manager = DatabaseManager()
