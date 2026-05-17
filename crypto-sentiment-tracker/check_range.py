"""Quick data range checker"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.database import db_manager, PriceData
from datetime import datetime

session = db_manager.get_session()

# Get oldest and newest records
oldest = session.query(PriceData).order_by(PriceData.timestamp).first()
newest = session.query(PriceData).order_by(PriceData.timestamp.desc()).first()

if oldest and newest:
    time_span = newest.timestamp - oldest.timestamp
    print(f"📅 Data Time Range:")
    print(f"   From: {oldest.timestamp.strftime('%Y-%m-%d %H:%M')}")
    print(f"   To:   {newest.timestamp.strftime('%Y-%m-%d %H:%M')}")
    print(f"   Span: {time_span.days} days, {time_span.seconds//3600} hours")
    print(f"\n💡 Recommendation:")
    if time_span.days >= 7:
        print(f"   Select '7 Days' or '30 Days' in the dashboard")
    elif time_span.days >= 1:
        print(f"   Select '7 Days' in the dashboard")
    else:
        print(f"   Select '24 Hours' in the dashboard")
else:
    print("No data found!")

session.close()
