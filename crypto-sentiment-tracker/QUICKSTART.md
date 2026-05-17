# 🚀 Quick Start Guide

## Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

## Step 1: Set Up Environment

### Create Virtual Environment (Recommended)
```powershell
# Navigate to project directory
cd "C:\Users\ak977\OneDrive\Desktop\Data Analytics\crypto-sentiment-tracker"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate

# Verify activation (you should see (venv) in your prompt)
```

### Install Dependencies
```powershell
pip install -r requirements.txt
```

**Note:** This may take 5-10 minutes as it installs many packages including TensorFlow and Transformers.

## Step 2: Configure API Keys

### Get Free API Keys

1. **News API** (Required for news collection)
   - Visit: https://newsapi.org/
   - Sign up for free account
   - Copy your API key

2. **CoinGecko** (No API key needed!)
   - CoinGecko API is free and doesn't require authentication
   - We're using the free tier with rate limiting

3. **Reddit API** (Optional - for social media sentiment)
   - Visit: https://www.reddit.com/prefs/apps
   - Create a new app (script type)
   - Copy client ID and secret

### Configure Environment Variables

```powershell
# Copy the example file
copy .env.example .env

# Edit .env file and add your API keys
notepad .env
```

Replace the placeholder values with your actual API keys:
```
NEWS_API_KEY=your_actual_news_api_key_here
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_secret_here
```

## Step 3: Initialize the Project

```powershell
# Run the setup script
python main.py
```

This will:
- Create the database
- Fetch current cryptocurrency prices
- Collect latest news articles
- Analyze sentiment

**You'll be asked if you want to collect historical data. For first run, type 'n' to skip (faster).**

## Step 4: Launch the Dashboard

```powershell
streamlit run dashboard/app.py
```

The dashboard will automatically open in your browser at `http://localhost:8501`

## 🎉 You're Done!

The dashboard will show:
- ✅ Real-time cryptocurrency prices
- ✅ Price charts
- ✅ Latest news with sentiment analysis
- ✅ Auto-refresh every 60 seconds

## Common Issues & Solutions

### Issue: "ModuleNotFoundError"
**Solution:** Make sure you activated the virtual environment and installed all dependencies.

### Issue: "API key not found"
**Solution:** Check that you copied `.env.example` to `.env` and added your actual API keys.

### Issue: "No price data available"
**Solution:** Click the "Refresh Data Now" button in the dashboard sidebar.

### Issue: TensorFlow/FinBERT errors
**Solution:** FinBERT is optional. If it fails, the app will still work with VADER and TextBlob. To disable FinBERT, edit `config.yaml` and remove 'finbert' from the models list.

## Next Steps

1. **Collect Historical Data**
   ```powershell
   python -c "from src.data_collection import CryptoDataCollector; c = CryptoDataCollector(); c.save_historical_prices_to_db(30)"
   ```

2. **Set Up Automated Data Collection**
   - Create a scheduled task (Windows) or cron job (Linux/Mac)
   - Run `python main.py` every hour

3. **Customize the Dashboard**
   - Edit `dashboard/app.py` to add more features
   - Modify `config.yaml` to track different assets

4. **Add More Features**
   - Implement price prediction models
   - Add Reddit sentiment analysis
   - Create alert system

## 📚 Project Structure

```
crypto-sentiment-tracker/
├── src/                    # Source code
│   ├── data_collection/   # API collectors
│   ├── sentiment_analysis/# NLP models
│   ├── database/          # Database models
│   └── utils/             # Helper functions
├── dashboard/             # Streamlit app
├── data/                  # Database and data files
├── models/                # Saved ML models
├── notebooks/             # Jupyter notebooks
├── main.py               # Setup script
├── config.yaml           # Configuration
└── requirements.txt      # Dependencies
```

## 🆘 Need Help?

- Check the logs in `logs/app.log`
- Review the `IMPLEMENTATION_PLAN.md` for detailed information
- Make sure all API keys are correctly configured

Happy tracking! 📈🚀
