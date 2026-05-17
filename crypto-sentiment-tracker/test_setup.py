"""
Simple test script to verify installation and configuration.
"""

print("=" * 60)
print("Testing Crypto Sentiment Tracker Setup")
print("=" * 60)

# Test 1: Check Python modules
print("\n[1/5] Testing Python modules...")
try:
    import pandas
    import numpy
    import requests
    print("✅ Core libraries installed")
except ImportError as e:
    print(f"❌ Missing library: {e}")
    exit(1)

# Test 2: Check project structure
print("\n[2/5] Testing project structure...")
try:
    from pathlib import Path
    project_root = Path(__file__).parent
    config_file = project_root / "config.yaml"
    
    if config_file.exists():
        print(f"✅ Config file found at: {config_file}")
    else:
        print(f"❌ Config file not found at: {config_file}")
        exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Test 3: Load configuration
print("\n[3/5] Testing configuration loading...")
try:
    import yaml
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    print(f"✅ Configuration loaded successfully")
    print(f"   - Tracking {len(config['assets']['cryptocurrencies'])} cryptocurrencies")
except Exception as e:
    print(f"❌ Error loading config: {e}")
    exit(1)

# Test 4: Check environment variables
print("\n[4/5] Testing environment variables...")
try:
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    env_file = project_root / ".env"
    if env_file.exists():
        print(f"✅ .env file found")
        
        news_api_key = os.getenv('NEWS_API_KEY')
        if news_api_key and not news_api_key.startswith('your_'):
            print(f"✅ NEWS_API_KEY is configured")
        else:
            print(f"⚠️  NEWS_API_KEY not configured (optional for testing)")
    else:
        print(f"⚠️  .env file not found (you can create it later)")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: Test CoinGecko API (no key needed!)
print("\n[5/5] Testing CoinGecko API connection...")
try:
    from pycoingecko import CoinGeckoAPI
    cg = CoinGeckoAPI()
    
    # Simple ping test
    ping = cg.ping()
    print(f"✅ CoinGecko API is accessible")
    
    # Try to get Bitcoin price
    btc_price = cg.get_price(ids='bitcoin', vs_currencies='usd')
    if btc_price:
        price = btc_price['bitcoin']['usd']
        print(f"✅ Bitcoin price: ${price:,.2f}")
    
except Exception as e:
    print(f"⚠️  CoinGecko API test failed: {e}")
    print("   (This might be due to rate limiting, try again in a minute)")

# Summary
print("\n" + "=" * 60)
print("Setup Test Complete!")
print("=" * 60)
print("\n✅ Your environment is ready!")
print("\nNext steps:")
print("1. Create .env file: copy .env.example .env")
print("2. Add your News API key to .env")
print("3. Run: python main.py")
print("4. Run dashboard: streamlit run dashboard/app.py")
print("\n" + "=" * 60)
