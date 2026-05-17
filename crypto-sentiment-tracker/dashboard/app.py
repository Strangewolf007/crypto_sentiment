"""
Streamlit Dashboard for Crypto & Stock Sentiment Tracker
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh

from src.database import db_manager, PriceData, NewsData
from src.data_collection import CryptoDataCollector
from src.sentiment_analysis import SentimentAnalyzer
from src.utils.config import config, logger

# Page configuration
st.set_page_config(
    page_title="Crypto & Stock Sentiment Tracker",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better aesthetics
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .stMetric {
        background-color: rgba(255, 255, 255, 0.1);
        padding: 15px;
        border-radius: 10px;
        backdrop-filter: blur(10px);
    }
    h1, h2, h3 {
        color: #ffffff;
        font-family: 'Inter', sans-serif;
    }
    .sentiment-positive {
        color: #00ff00;
        font-weight: bold;
    }
    .sentiment-negative {
        color: #ff0000;
        font-weight: bold;
    }
    .sentiment-neutral {
        color: #ffff00;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize components
@st.cache_resource
def init_components():
    """Initialize database and collectors."""
    db_manager.create_tables()
    crypto_collector = CryptoDataCollector()
    sentiment_analyzer = SentimentAnalyzer()
    return crypto_collector, sentiment_analyzer

crypto_collector, sentiment_analyzer = init_components()

# Auto-refresh every 60 seconds
refresh_interval = config['dashboard']['refresh_interval']
st_autorefresh(interval=refresh_interval * 1000, key="data_refresh")

# Title
st.title("📈 Crypto & Stock Sentiment Tracker")
st.markdown("### Real-time price tracking with AI-powered sentiment analysis")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Asset selection
    crypto_list = config['assets']['cryptocurrencies']
    selected_asset = st.selectbox(
        "Select Asset",
        crypto_list,
        index=crypto_list.index(config['dashboard']['default_asset'])
    )
    
    # Time range selection
    time_range = st.selectbox(
        "Time Range",
        ["24 Hours", "7 Days", "30 Days", "90 Days"],
        index=1
    )
    
    time_range_map = {
        "24 Hours": 1,
        "7 Days": 7,
        "30 Days": 30,
        "90 Days": 90
    }
    days_back = time_range_map[time_range]
    
    st.markdown("---")
    
    # Refresh button
    if st.button("🔄 Refresh Data Now"):
        with st.spinner("Fetching latest data..."):
            crypto_collector.save_current_prices_to_db()
            st.success("Data refreshed!")
    
    st.markdown("---")
    st.info(f"Auto-refresh: {refresh_interval}s")

# Main content
col1, col2, col3, col4 = st.columns(4)

# Fetch latest price data
session = db_manager.get_session()
try:
    latest_price = session.query(PriceData).filter(
        PriceData.asset_id == selected_asset
    ).order_by(PriceData.timestamp.desc()).first()
    
    if latest_price:
        with col1:
            st.metric(
                "Current Price",
                f"${latest_price.price:,.2f}",
                delta=f"{latest_price.price_change_percentage_24h:.2f}%" if latest_price.price_change_percentage_24h else None
            )
        
        with col2:
            st.metric(
                "24h Volume",
                f"${latest_price.volume / 1e9:.2f}B" if latest_price.volume else "N/A"
            )
        
        with col3:
            st.metric(
                "Market Cap",
                f"${latest_price.market_cap / 1e9:.2f}B" if latest_price.market_cap else "N/A"
            )
        
        with col4:
            # Calculate sentiment (placeholder for now)
            sentiment_score = 0.0  # Will be calculated from news
            sentiment_label = "Neutral"
            st.metric(
                "Sentiment",
                sentiment_label,
                delta=f"{sentiment_score:.2f}"
            )
    else:
        st.warning(f"No price data available for {selected_asset}. Click 'Refresh Data Now' to fetch.")
    
    # Price chart
    st.markdown("### 📊 Price History")
    
    start_date = datetime.now() - timedelta(days=days_back)
    price_history = session.query(PriceData).filter(
        PriceData.asset_id == selected_asset,
        PriceData.timestamp >= start_date
    ).order_by(PriceData.timestamp).all()
    
    if price_history:
        df_price = pd.DataFrame([{
            'timestamp': p.timestamp,
            'price': p.price,
            'volume': p.volume
        } for p in price_history])
        
        # Create price chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df_price['timestamp'],
            y=df_price['price'],
            mode='lines',
            name='Price',
            line=dict(color='#00ff00', width=2),
            fill='tozeroy',
            fillcolor='rgba(0, 255, 0, 0.1)'
        ))
        
        fig.update_layout(
            title=f"{selected_asset.capitalize()} Price Chart",
            xaxis_title="Date",
            yaxis_title="Price (USD)",
            template="plotly_dark",
            height=400,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No historical price data available yet.")
    
    # News section
    st.markdown("### 📰 Latest News & Sentiment")
    
    news_items = session.query(NewsData).filter(
        NewsData.related_assets.contains(selected_asset)
    ).order_by(NewsData.published_at.desc()).limit(10).all()
    
    if news_items:
        for news in news_items:
            with st.expander(f"📄 {news.title}"):
                st.write(f"**Source:** {news.source}")
                st.write(f"**Published:** {news.published_at.strftime('%Y-%m-%d %H:%M')}")
                st.write(f"**Description:** {news.description}")
                
                # Analyze sentiment if not already done
                if news.sentiment_score is None and news.description:
                    sentiment_result = sentiment_analyzer.analyze(news.description)
                    news.sentiment_score = sentiment_result['ensemble_score']
                    news.sentiment_label = sentiment_result['sentiment_label']
                    session.commit()
                
                if news.sentiment_score is not None:
                    sentiment_class = f"sentiment-{news.sentiment_label}"
                    st.markdown(
                        f"**Sentiment:** <span class='{sentiment_class}'>{news.sentiment_label.upper()} ({news.sentiment_score:.2f})</span>",
                        unsafe_allow_html=True
                    )
                
                if news.url:
                    st.markdown(f"[Read more]({news.url})")
    else:
        st.info(f"No news articles found for {selected_asset}. News collection may not be configured yet.")
    
finally:
    db_manager.close_session(session)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: rgba(255,255,255,0.7);'>
        <p>Built with ❤️ using Streamlit | Data from CoinGecko & News API</p>
        <p>⚠️ This is for educational purposes only. Not financial advice.</p>
    </div>
    """,
    unsafe_allow_html=True
)
