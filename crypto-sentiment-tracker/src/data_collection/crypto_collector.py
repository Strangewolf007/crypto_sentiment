"""
Cryptocurrency price data collector using CoinGecko API.
"""

from pycoingecko import CoinGeckoAPI
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any
import time

from src.utils.config import logger, config
from src.database import db_manager


class CryptoDataCollector:
    """Collector for cryptocurrency price data from CoinGecko."""
    
    def __init__(self):
        """Initialize CoinGecko API client."""
        self.cg = CoinGeckoAPI()
        self.crypto_ids = config['assets']['cryptocurrencies']
        logger.info(f"CryptoDataCollector initialized for: {self.crypto_ids}")
    
    def get_current_prices(self) -> Dict[str, Dict[str, Any]]:
        """
        Get current prices for all configured cryptocurrencies.
        
        Returns:
            Dictionary mapping crypto IDs to price data
        """
        try:
            # Fetch data from CoinGecko
            data = self.cg.get_price(
                ids=','.join(self.crypto_ids),
                vs_currencies='usd',
                include_market_cap=True,
                include_24hr_vol=True,
                include_24hr_change=True,
                include_last_updated_at=True
            )
            
            logger.info(f"Fetched current prices for {len(data)} cryptocurrencies")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching current crypto prices: {e}")
            return {}
    
    def get_historical_prices(self, crypto_id: str, days: int = 90) -> pd.DataFrame:
        """
        Get historical price data for a cryptocurrency.
        
        Args:
            crypto_id: Cryptocurrency ID (e.g., 'bitcoin')
            days: Number of days of historical data
            
        Returns:
            DataFrame with historical price data
        """
        try:
            # Fetch historical data
            data = self.cg.get_coin_market_chart_by_id(
                id=crypto_id,
                vs_currency='usd',
                days=days
            )
            
            # Convert to DataFrame
            df = pd.DataFrame({
                'timestamp': [datetime.fromtimestamp(x[0] / 1000) for x in data['prices']],
                'price': [x[1] for x in data['prices']],
                'volume': [x[1] for x in data['total_volumes']],
                'market_cap': [x[1] for x in data['market_caps']]
            })
            
            df['asset_id'] = crypto_id
            df['asset_type'] = 'crypto'
            
            logger.info(f"Fetched {len(df)} historical records for {crypto_id}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {crypto_id}: {e}")
            return pd.DataFrame()
    
    def save_current_prices_to_db(self):
        """Fetch current prices and save to database."""
        prices = self.get_current_prices()
        
        if not prices:
            logger.warning("No price data to save")
            return
        
        session = db_manager.get_session()
        
        try:
            for crypto_id, data in prices.items():
                timestamp = datetime.fromtimestamp(data.get('last_updated_at', time.time()))
                
                db_manager.add_price_data(
                    session=session,
                    asset_id=crypto_id,
                    asset_type='crypto',
                    timestamp=timestamp,
                    price=data['usd'],
                    volume=data.get('usd_24h_vol'),
                    market_cap=data.get('usd_market_cap'),
                    price_change_percentage_24h=data.get('usd_24h_change')
                )
            
            db_manager.commit_session(session)
            logger.info(f"Saved {len(prices)} crypto prices to database")
            
        except Exception as e:
            logger.error(f"Error saving crypto prices to database: {e}")
            session.rollback()
        finally:
            db_manager.close_session(session)
    
    def save_historical_prices_to_db(self, days: int = 90):
        """
        Fetch and save historical prices for all cryptocurrencies.
        
        Args:
            days: Number of days of historical data to fetch
        """
        for crypto_id in self.crypto_ids:
            logger.info(f"Fetching historical data for {crypto_id}...")
            
            df = self.get_historical_prices(crypto_id, days)
            
            if df.empty:
                continue
            
            session = db_manager.get_session()
            
            try:
                for _, row in df.iterrows():
                    db_manager.add_price_data(
                        session=session,
                        asset_id=row['asset_id'],
                        asset_type=row['asset_type'],
                        timestamp=row['timestamp'],
                        price=row['price'],
                        volume=row['volume'],
                        market_cap=row['market_cap']
                    )
                
                db_manager.commit_session(session)
                logger.info(f"Saved {len(df)} historical records for {crypto_id}")
                
            except Exception as e:
                logger.error(f"Error saving historical data for {crypto_id}: {e}")
                session.rollback()
            finally:
                db_manager.close_session(session)
            
            # Rate limiting - CoinGecko free tier allows ~10-30 calls/minute
            time.sleep(2)
    
    def get_crypto_info(self, crypto_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a cryptocurrency.
        
        Args:
            crypto_id: Cryptocurrency ID
            
        Returns:
            Dictionary with crypto information
        """
        try:
            data = self.cg.get_coin_by_id(
                id=crypto_id,
                localization=False,
                tickers=False,
                community_data=False,
                developer_data=False
            )
            
            return {
                'id': data['id'],
                'symbol': data['symbol'],
                'name': data['name'],
                'description': data['description']['en'][:500] if data.get('description') else '',
                'categories': data.get('categories', []),
                'market_cap_rank': data.get('market_cap_rank')
            }
            
        except Exception as e:
            logger.error(f"Error fetching info for {crypto_id}: {e}")
            return {}


if __name__ == "__main__":
    # Test the collector
    collector = CryptoDataCollector()
    
    # Initialize database
    db_manager.create_tables()
    
    # Fetch and save current prices
    collector.save_current_prices_to_db()
    
    # Optionally fetch historical data (commented out to avoid long execution)
    # collector.save_historical_prices_to_db(days=30)
