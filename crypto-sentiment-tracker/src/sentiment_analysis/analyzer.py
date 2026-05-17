"""
Sentiment analysis module using multiple NLP models.
"""

import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
import numpy as np
from typing import Dict, Tuple, Any

# Conditional import for transformers (optional dependency)
try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

from src.utils.config import logger, config
from src.utils.helpers import clean_text


class SentimentAnalyzer:
    """Multi-model sentiment analyzer for financial text."""
    
    def __init__(self):
        """Initialize sentiment analysis models."""
        self.models_config = config['sentiment']['models']
        self.weights = config['sentiment']['ensemble_weights']
        
        # Initialize VADER
        if 'vader' in self.models_config:
            try:
                nltk.download('vader_lexicon', quiet=True)
                self.vader = SentimentIntensityAnalyzer()
                logger.info("VADER sentiment analyzer initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize VADER: {e}")
                self.vader = None
        
        # TextBlob is initialized on-the-fly
        self.use_textblob = 'textblob' in self.models_config
        
        # Initialize FinBERT (optional, requires more resources)
        if 'finbert' in self.models_config:
            if not TRANSFORMERS_AVAILABLE:
                logger.warning("FinBERT requested but transformers library not installed. Skipping.")
                self.finbert = None
            else:
                try:
                    self.finbert = pipeline(
                        "sentiment-analysis",
                        model="ProsusAI/finbert",
                        device=-1  # Use CPU, change to 0 for GPU
                    )
                    logger.info("FinBERT sentiment analyzer initialized")
                except Exception as e:
                    logger.warning(f"Failed to initialize FinBERT: {e}")
                    self.finbert = None
        else:
            self.finbert = None
        
        logger.info("SentimentAnalyzer initialized")
    
    def analyze_vader(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment using VADER.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment scores
        """
        if self.vader is None:
            return {'compound': 0.0, 'pos': 0.0, 'neu': 0.0, 'neg': 0.0}
        
        scores = self.vader.polarity_scores(text)
        return scores
    
    def analyze_textblob(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment using TextBlob.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with polarity and subjectivity
        """
        try:
            blob = TextBlob(text)
            return {
                'polarity': blob.sentiment.polarity,  # -1 to 1
                'subjectivity': blob.sentiment.subjectivity  # 0 to 1
            }
        except Exception as e:
            logger.error(f"TextBlob analysis error: {e}")
            return {'polarity': 0.0, 'subjectivity': 0.0}
    
    def analyze_finbert(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment using FinBERT.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment label and score
        """
        if self.finbert is None:
            return {'label': 'neutral', 'score': 0.0}
        
        try:
            # FinBERT has max length of 512 tokens
            text = text[:512]
            result = self.finbert(text)[0]
            
            # Convert label to score (-1 to 1)
            label = result['label'].lower()
            confidence = result['score']
            
            if label == 'positive':
                score = confidence
            elif label == 'negative':
                score = -confidence
            else:  # neutral
                score = 0.0
            
            return {'label': label, 'score': score, 'confidence': confidence}
            
        except Exception as e:
            logger.error(f"FinBERT analysis error: {e}")
            return {'label': 'neutral', 'score': 0.0}
    
    def analyze(self, text: str, clean: bool = True) -> Dict[str, Any]:
        """
        Analyze sentiment using all available models.
        
        Args:
            text: Text to analyze
            clean: Whether to clean text before analysis
            
        Returns:
            Dictionary with all sentiment scores and ensemble score
        """
        if not text:
            return self._empty_result()
        
        # Clean text if requested
        if clean:
            text = clean_text(text)
        
        if not text:
            return self._empty_result()
        
        results = {}
        
        # VADER analysis
        if self.vader:
            vader_scores = self.analyze_vader(text)
            results['vader'] = vader_scores['compound']
        
        # TextBlob analysis
        if self.use_textblob:
            textblob_scores = self.analyze_textblob(text)
            results['textblob'] = textblob_scores['polarity']
        
        # FinBERT analysis
        if self.finbert:
            finbert_scores = self.analyze_finbert(text)
            results['finbert'] = finbert_scores['score']
        
        # Calculate ensemble score
        ensemble_score = self._calculate_ensemble(results)
        
        # Determine sentiment label
        sentiment_label = self._get_sentiment_label(ensemble_score)
        
        return {
            'scores': results,
            'ensemble_score': ensemble_score,
            'sentiment_label': sentiment_label,
            'original_text_length': len(text)
        }
    
    def _calculate_ensemble(self, scores: Dict[str, float]) -> float:
        """
        Calculate weighted ensemble score.
        
        Args:
            scores: Dictionary of model scores
            
        Returns:
            Ensemble score (-1 to 1)
        """
        if not scores:
            return 0.0
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for model, score in scores.items():
            weight = self.weights.get(model, 0.0)
            weighted_sum += score * weight
            total_weight += weight
        
        if total_weight == 0:
            return 0.0
        
        return weighted_sum / total_weight
    
    def _get_sentiment_label(self, score: float) -> str:
        """
        Convert sentiment score to label.
        
        Args:
            score: Sentiment score (-1 to 1)
            
        Returns:
            Sentiment label ('positive', 'negative', or 'neutral')
        """
        thresholds = config['sentiment']['sentiment_threshold']
        
        if score >= thresholds['positive']:
            return 'positive'
        elif score <= thresholds['negative']:
            return 'negative'
        else:
            return 'neutral'
    
    def _empty_result(self) -> Dict[str, Any]:
        """Return empty result structure."""
        return {
            'scores': {},
            'ensemble_score': 0.0,
            'sentiment_label': 'neutral',
            'original_text_length': 0
        }
    
    def batch_analyze(self, texts: list) -> list:
        """
        Analyze sentiment for multiple texts.
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            List of sentiment results
        """
        return [self.analyze(text) for text in texts]


if __name__ == "__main__":
    # Test the analyzer
    analyzer = SentimentAnalyzer()
    
    test_texts = [
        "Bitcoin surges to new all-time high! Investors are extremely bullish.",
        "Market crash! Cryptocurrency prices plummet as investors panic sell.",
        "The stock market remained relatively stable today with mixed signals."
    ]
    
    for text in test_texts:
        result = analyzer.analyze(text)
        print(f"\nText: {text}")
        print(f"Sentiment: {result['sentiment_label']}")
        print(f"Score: {result['ensemble_score']:.3f}")
        print(f"Details: {result['scores']}")
