# 🔧 Troubleshooting Guide

## Common Issues and Solutions

### Installation Issues

#### Issue: `pip install` fails for TensorFlow or Transformers
**Symptoms:**
```
ERROR: Could not find a version that satisfies the requirement tensorflow
```

**Solutions:**
1. **Update pip first:**
   ```powershell
   python -m pip install --upgrade pip
   ```

2. **Install without FinBERT (lighter version):**
   - Edit `requirements.txt` and comment out these lines:
   ```
   # transformers==4.36.2
   # torch==2.1.2
   # sentencepiece==0.1.99
   ```
   - Edit `config.yaml` and remove `finbert` from models:
   ```yaml
   sentiment:
     models:
       - vader
       - textblob
       # - finbert  # Commented out
   ```

3. **Use Python 3.8-3.10** (TensorFlow may not support 3.11+)

---

#### Issue: `ModuleNotFoundError: No module named 'src'`
**Symptoms:**
```
ModuleNotFoundError: No module named 'src'
```

**Solutions:**
1. Make sure you're running from the project root directory
2. Activate your virtual environment:
   ```powershell
   .\venv\Scripts\Activate
   ```

---

### API Issues

#### Issue: "API key not found or not set"
**Symptoms:**
```
ValueError: API key 'NEWS_API_KEY' not found or not set
```

**Solutions:**
1. **Check if .env file exists:**
   ```powershell
   dir .env
   ```
   If not found, copy from example:
   ```powershell
   copy .env.example .env
   ```

2. **Edit .env and add real API keys:**
   ```powershell
   notepad .env
   ```
   Replace `your_news_api_key_here` with your actual key from newsapi.org

3. **Verify .env format** (no quotes needed):
   ```
   NEWS_API_KEY=abc123def456
   ```
   NOT:
   ```
   NEWS_API_KEY="abc123def456"  # Wrong!
   ```

---

#### Issue: News API returns no articles
**Symptoms:**
```
Fetched 0 news articles
```

**Solutions:**
1. **Check API key validity:**
   - Visit https://newsapi.org/account
   - Verify your key is active
   - Check usage limits (free tier: 100 requests/day)

2. **Check date range:**
   - Free tier only allows articles from last 30 days
   - Edit `config.yaml` to reduce `historical_days`

3. **Try different keywords:**
   - Edit `config.yaml` under `news.keywords`
   - Add more general terms like "crypto" or "market"

---

#### Issue: CoinGecko rate limiting
**Symptoms:**
```
Error fetching current crypto prices: 429 Too Many Requests
```

**Solutions:**
1. **Add delays between requests:**
   - Already implemented in code (2 second delay)
   - Don't run multiple instances simultaneously

2. **Reduce frequency:**
   - Edit `config.yaml`:
   ```yaml
   data_collection:
     price_update_interval: 600  # Increase from 300 to 600 seconds
   ```

3. **Free tier limits:**
   - CoinGecko allows 10-30 calls/minute
   - Wait a few minutes and try again

---

### Database Issues

#### Issue: "Database is locked"
**Symptoms:**
```
sqlite3.OperationalError: database is locked
```

**Solutions:**
1. **Close other connections:**
   - Stop the dashboard if running
   - Close any database browsers
   - Restart the application

2. **Delete and recreate database:**
   ```powershell
   del data\crypto_sentiment.db
   python main.py
   ```

---

#### Issue: No data showing in dashboard
**Symptoms:**
- Dashboard loads but shows "No price data available"

**Solutions:**
1. **Click "Refresh Data Now"** in the sidebar

2. **Run data collection manually:**
   ```powershell
   python -c "from src.data_collection import CryptoDataCollector; c = CryptoDataCollector(); c.save_current_prices_to_db()"
   ```

3. **Check database:**
   ```powershell
   python
   >>> from src.database import db_manager, PriceData
   >>> session = db_manager.get_session()
   >>> count = session.query(PriceData).count()
   >>> print(f"Records: {count}")
   >>> exit()
   ```

---

### Dashboard Issues

#### Issue: Streamlit won't start
**Symptoms:**
```
streamlit: command not found
```

**Solutions:**
1. **Verify installation:**
   ```powershell
   pip show streamlit
   ```

2. **Reinstall Streamlit:**
   ```powershell
   pip install --upgrade streamlit
   ```

3. **Use full path:**
   ```powershell
   python -m streamlit run dashboard/app.py
   ```

---

#### Issue: Dashboard shows errors about missing modules
**Symptoms:**
```
ModuleNotFoundError: No module named 'streamlit_autorefresh'
```

**Solutions:**
1. **Install missing package:**
   ```powershell
   pip install streamlit-autorefresh
   ```

2. **Reinstall all requirements:**
   ```powershell
   pip install -r requirements.txt --force-reinstall
   ```

---

#### Issue: Charts not displaying
**Symptoms:**
- Dashboard loads but charts are blank

**Solutions:**
1. **Install kaleido for static images:**
   ```powershell
   pip install kaleido
   ```

2. **Check browser console:**
   - Press F12 in browser
   - Look for JavaScript errors
   - Try a different browser (Chrome recommended)

---

### Sentiment Analysis Issues

#### Issue: FinBERT model download fails
**Symptoms:**
```
OSError: Can't load tokenizer for 'ProsusAI/finbert'
```

**Solutions:**
1. **Check internet connection**

2. **Disable FinBERT temporarily:**
   - Edit `config.yaml`:
   ```yaml
   sentiment:
     models:
       - vader
       - textblob
       # - finbert  # Commented out
   ```

3. **Manual download:**
   ```powershell
   python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='ProsusAI/finbert')"
   ```

---

#### Issue: VADER lexicon not found
**Symptoms:**
```
LookupError: Resource vader_lexicon not found
```

**Solutions:**
1. **Download NLTK data manually:**
   ```powershell
   python -c "import nltk; nltk.download('vader_lexicon')"
   ```

2. **Download all NLTK data:**
   ```powershell
   python -c "import nltk; nltk.download('all')"
   ```

---

### Performance Issues

#### Issue: Dashboard is slow to load
**Solutions:**
1. **Reduce data range:**
   - Select "24 Hours" instead of "90 Days"

2. **Limit news articles:**
   - Edit `config.yaml`:
   ```yaml
   news:
     max_articles_per_fetch: 50  # Reduce from 100
   ```

3. **Optimize database:**
   ```powershell
   python -c "from src.database import db_manager; import sqlite3; conn = sqlite3.connect('data/crypto_sentiment.db'); conn.execute('VACUUM'); conn.close()"
   ```

---

#### Issue: High memory usage
**Solutions:**
1. **Disable FinBERT** (uses ~500MB RAM)

2. **Reduce batch size:**
   - Edit `config.yaml`:
   ```yaml
   prediction:
     lstm:
       batch_size: 16  # Reduce from 32
   ```

3. **Clear old data:**
   ```powershell
   python
   >>> from src.database import db_manager, PriceData
   >>> from datetime import datetime, timedelta
   >>> session = db_manager.get_session()
   >>> old_date = datetime.now() - timedelta(days=90)
   >>> session.query(PriceData).filter(PriceData.timestamp < old_date).delete()
   >>> session.commit()
   >>> exit()
   ```

---

## Debugging Tips

### Enable Debug Logging
Edit `config.yaml`:
```yaml
logging:
  level: DEBUG  # Change from INFO to DEBUG
```

### Check Logs
```powershell
type logs\app.log
```

### Test Individual Components

**Test Crypto Collector:**
```powershell
python src/data_collection/crypto_collector.py
```

**Test News Collector:**
```powershell
python src/data_collection/news_collector.py
```

**Test Sentiment Analyzer:**
```powershell
python src/sentiment_analysis/analyzer.py
```

---

## Getting Help

### Check These First:
1. ✅ Virtual environment activated?
2. ✅ All dependencies installed?
3. ✅ .env file created with real API keys?
4. ✅ Running from project root directory?
5. ✅ Internet connection working?

### Log Files:
- Application logs: `logs/app.log`
- Streamlit logs: Check terminal output

### Useful Commands:

**Check Python version:**
```powershell
python --version
```

**Check installed packages:**
```powershell
pip list
```

**Verify project structure:**
```powershell
tree /F
```

**Test database connection:**
```powershell
python -c "from src.database import db_manager; db_manager.create_tables(); print('Database OK')"
```

---

## Reset Everything

If all else fails, start fresh:

```powershell
# 1. Deactivate virtual environment
deactivate

# 2. Delete virtual environment
rmdir /s /q venv

# 3. Delete database
del data\crypto_sentiment.db

# 4. Create new virtual environment
python -m venv venv

# 5. Activate it
.\venv\Scripts\Activate

# 6. Install dependencies
pip install -r requirements.txt

# 7. Run setup
python main.py
```

---

## Still Having Issues?

1. **Check the logs:** `logs/app.log`
2. **Review error messages carefully**
3. **Google the specific error message**
4. **Check API service status:**
   - CoinGecko: https://status.coingecko.com/
   - News API: https://newsapi.org/

---

*Remember: Most issues are related to API keys or missing dependencies!* 🔑
