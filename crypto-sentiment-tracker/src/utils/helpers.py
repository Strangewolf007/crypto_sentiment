"""
Helper functions for data processing and analysis.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any


def clean_text(text: str) -> str:
    """
    Clean and preprocess text data.
    
    Args:
        text: Raw text string
        
    Returns:
        Cleaned text string
    """
    if not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove URLs
    import re
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    
    # Remove mentions and hashtags (keep the word)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'#', '', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    return text.strip()


def calculate_percentage_change(current: float, previous: float) -> float:
    """
    Calculate percentage change between two values.
    
    Args:
        current: Current value
        previous: Previous value
        
    Returns:
        Percentage change
    """
    if previous == 0:
        return 0.0
    return ((current - previous) / previous) * 100


def calculate_moving_average(data: pd.Series, window: int) -> pd.Series:
    """
    Calculate moving average.
    
    Args:
        data: Time series data
        window: Window size for moving average
        
    Returns:
        Moving average series
    """
    return data.rolling(window=window, min_periods=1).mean()


def calculate_volatility(data: pd.Series, window: int = 20) -> pd.Series:
    """
    Calculate rolling volatility (standard deviation).
    
    Args:
        data: Time series data
        window: Window size for volatility calculation
        
    Returns:
        Volatility series
    """
    returns = data.pct_change()
    return returns.rolling(window=window).std() * np.sqrt(window)


def resample_data(df: pd.DataFrame, freq: str, agg_dict: Dict[str, str]) -> pd.DataFrame:
    """
    Resample time series data to different frequency.
    
    Args:
        df: DataFrame with datetime index
        freq: Frequency string ('1H', '1D', etc.)
        agg_dict: Dictionary mapping columns to aggregation functions
        
    Returns:
        Resampled DataFrame
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("DataFrame must have DatetimeIndex")
    
    return df.resample(freq).agg(agg_dict)


def get_date_range(days_back: int = 30) -> tuple:
    """
    Get start and end dates for data fetching.
    
    Args:
        days_back: Number of days to go back from today
        
    Returns:
        Tuple of (start_date, end_date) as datetime objects
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    return start_date, end_date


def normalize_data(data: pd.Series, method: str = 'minmax') -> pd.Series:
    """
    Normalize data using specified method.
    
    Args:
        data: Series to normalize
        method: Normalization method ('minmax' or 'zscore')
        
    Returns:
        Normalized series
    """
    if method == 'minmax':
        return (data - data.min()) / (data.max() - data.min())
    elif method == 'zscore':
        return (data - data.mean()) / data.std()
    else:
        raise ValueError(f"Unknown normalization method: {method}")


def create_lag_features(df: pd.DataFrame, columns: List[str], lags: List[int]) -> pd.DataFrame:
    """
    Create lagged features for time series prediction.
    
    Args:
        df: Input DataFrame
        columns: Columns to create lags for
        lags: List of lag periods
        
    Returns:
        DataFrame with lag features added
    """
    df_lagged = df.copy()
    
    for col in columns:
        for lag in lags:
            df_lagged[f'{col}_lag_{lag}'] = df[col].shift(lag)
    
    return df_lagged


def detect_outliers(data: pd.Series, method: str = 'iqr', threshold: float = 1.5) -> pd.Series:
    """
    Detect outliers in data.
    
    Args:
        data: Series to check for outliers
        method: Detection method ('iqr' or 'zscore')
        threshold: Threshold for outlier detection
        
    Returns:
        Boolean series indicating outliers
    """
    if method == 'iqr':
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        return (data < lower_bound) | (data > upper_bound)
    
    elif method == 'zscore':
        z_scores = np.abs((data - data.mean()) / data.std())
        return z_scores > threshold
    
    else:
        raise ValueError(f"Unknown outlier detection method: {method}")


def format_currency(value: float, currency: str = 'USD') -> str:
    """
    Format number as currency string.
    
    Args:
        value: Numeric value
        currency: Currency code
        
    Returns:
        Formatted currency string
    """
    if currency == 'USD':
        return f"${value:,.2f}"
    elif currency == 'EUR':
        return f"€{value:,.2f}"
    else:
        return f"{value:,.2f} {currency}"


def calculate_correlation_with_lag(series1: pd.Series, series2: pd.Series, max_lag: int = 10) -> Dict[int, float]:
    """
    Calculate correlation between two series at different lags.
    
    Args:
        series1: First time series
        series2: Second time series
        max_lag: Maximum lag to test
        
    Returns:
        Dictionary mapping lag to correlation coefficient
    """
    correlations = {}
    
    for lag in range(-max_lag, max_lag + 1):
        if lag < 0:
            corr = series1.iloc[:lag].corr(series2.iloc[-lag:])
        elif lag > 0:
            corr = series1.iloc[lag:].corr(series2.iloc[:-lag])
        else:
            corr = series1.corr(series2)
        
        correlations[lag] = corr
    
    return correlations
