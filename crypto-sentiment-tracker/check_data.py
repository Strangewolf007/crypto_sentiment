"""
Script to check database contents and collect more data if needed.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.database import db_manager, PriceData, NewsData
from src.data_collection import CryptoDataCollector
from datetime import datetime, timedelta

print("=" * 60)
print("Database Status Check")
print("=" * 60)

# Check database contents
session = db_manager.get_session()

try:
    # Count price records
    price_count = session.query(PriceData).count()
    print(f"\n📊 Price Records: {price_count}")
    
    if price_count > 0:
        # Show date range
        oldest = session.query(PriceData).order_by(PriceData.timestamp).first()
        newest = session.query(PriceData).order_by(PriceData.timestamp.desc()).first()
        print(f"   Oldest: {oldest.timestamp}")
        print(f"   Newest: {newest.timestamp}")
        
        # Count by asset
        from sqlalchemy import func
        asset_counts = session.query(
            PriceData.asset_id, 
            func.count(PriceData.id)
        ).group_by(PriceData.asset_id).all()
        
        print("\n   Records per asset:")
        for asset, count in asset_counts:
            print(f"   - {asset}: {count} records")
    
    # Count news records
    news_count = session.query(NewsData).count()
    print(f"\n📰 News Articles: {news_count}")
    
    if news_count > 0:
        news_with_sentiment = session.query(NewsData).filter(
            NewsData.sentiment_score != None
        ).count()
        print(f"   With sentiment: {news_with_sentiment}")
    
finally:
    db_manager.close_session(session)

print("\n" + "=" * 60)

# Offer to collect more data
if price_count < 100:
    print("\n⚠️  You have very few price records!")
    print("This is why you're seeing a straight line.")
    print("\nOptions:")
    print("1. Collect historical data (recommended)")
    print("2. Wait and let it collect data over time")
    
    choice = input("\nCollect 7 days of historical data now? (y/n): ")
    
    if choice.lower() == 'y':
        print("\n🔄 Collecting historical data...")
        print("This will take 2-3 minutes...\n")
        
        collector = CryptoDataCollector()
        collector.save_historical_prices_to_db(days=7)
        
        print("\n✅ Historical data collection complete!")
        print("Refresh your dashboard to see the updated charts!")
    else:
        print("\n💡 Tip: The dashboard will collect new data every 5 minutes.")
        print("Come back in an hour to see a better chart!")
else:
    print("\n✅ You have enough data for good charts!")
    print("If you're still seeing a straight line, try:")
    print("1. Refresh the dashboard (Ctrl+R in browser)")
    print("2. Click 'Refresh Data Now' in the sidebar")
    print("3. Select a different time range")

print("\n" + "=" * 60)
