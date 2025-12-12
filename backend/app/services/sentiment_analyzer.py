"""
Sentiment analysis service using Hugging Face transformers
"""

import logging
from typing import Dict, Any, List, Optional
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Service for analyzing sentiment of text content"""
    
    def __init__(self, model_name: str = "distilbert-base-uncased-finetuned-sst-2-english"):
        """
        Initialize the sentiment analyzer
        
        Args:
            model_name: Name of the Hugging Face model to use
        """
        self.model_name = model_name
        self.pipeline = None
        self.device = 0 if torch.cuda.is_available() else -1
        logger.info(f"Sentiment analyzer initialized with model: {model_name}")
        logger.info(f"Using device: {'GPU' if self.device == 0 else 'CPU'}")
    
    def _load_model(self):
        """Lazy load the sentiment analysis model"""
        if self.pipeline is None:
            try:
                logger.info(f"Loading sentiment analysis model: {self.model_name}")
                self.pipeline = pipeline(
                    "sentiment-analysis",
                    model=self.model_name,
                    device=self.device,
                    truncation=True,
                    max_length=512
                )
                logger.info("Sentiment analysis model loaded successfully")
            except Exception as e:
                logger.error(f"Error loading sentiment model: {str(e)}")
                raise
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of a single text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment label and score
        """
        try:
            # Load model if not already loaded
            self._load_model()
            
            # Skip empty text
            if not text or not text.strip():
                return {
                    "label": "NEUTRAL",
                    "score": 0.5,
                    "confidence": "low"
                }
            
            # Truncate very long text
            text = text[:512]
            
            # Run sentiment analysis
            result = self.pipeline(text)[0]
            
            # Normalize label to uppercase
            label = result["label"].upper()
            score = result["score"]
            
            # Map to our sentiment categories
            sentiment = self._map_sentiment(label, score)
            
            return {
                "label": sentiment["label"],
                "score": sentiment["score"],
                "confidence": sentiment["confidence"],
                "raw_label": label,
                "raw_score": score
            }
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {str(e)}")
            # Return neutral sentiment on error
            return {
                "label": "NEUTRAL",
                "score": 0.5,
                "confidence": "low",
                "error": str(e)
            }
    
    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze sentiment of multiple texts
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            List of sentiment dictionaries
        """
        try:
            # Load model if not already loaded
            self._load_model()
            
            # Filter and truncate texts
            processed_texts = []
            for text in texts:
                if text and text.strip():
                    processed_texts.append(text[:512])
                else:
                    processed_texts.append("")
            
            # Run batch sentiment analysis
            results = self.pipeline(processed_texts)
            
            # Process results
            sentiments = []
            for i, result in enumerate(results):
                if not processed_texts[i]:
                    sentiments.append({
                        "label": "NEUTRAL",
                        "score": 0.5,
                        "confidence": "low"
                    })
                else:
                    label = result["label"].upper()
                    score = result["score"]
                    sentiment = self._map_sentiment(label, score)
                    sentiments.append({
                        "label": sentiment["label"],
                        "score": sentiment["score"],
                        "confidence": sentiment["confidence"],
                        "raw_label": label,
                        "raw_score": score
                    })
            
            return sentiments
            
        except Exception as e:
            logger.error(f"Error analyzing batch sentiment: {str(e)}")
            # Return neutral sentiments on error
            return [
                {
                    "label": "NEUTRAL",
                    "score": 0.5,
                    "confidence": "low",
                    "error": str(e)
                }
                for _ in texts
            ]
    
    def _map_sentiment(self, label: str, score: float) -> Dict[str, Any]:
        """
        Map model output to our sentiment categories
        
        Args:
            label: Model's sentiment label
            score: Model's confidence score
            
        Returns:
            Mapped sentiment dictionary
        """
        # Determine confidence level
        if score >= 0.9:
            confidence = "high"
        elif score >= 0.7:
            confidence = "medium"
        else:
            confidence = "low"
        
        # Map label to our categories
        if label in ["POSITIVE", "POS"]:
            sentiment_label = "POSITIVE"
            sentiment_score = score
        elif label in ["NEGATIVE", "NEG"]:
            sentiment_label = "NEGATIVE"
            sentiment_score = -score  # Negative score for negative sentiment
        else:
            sentiment_label = "NEUTRAL"
            sentiment_score = 0.0
        
        return {
            "label": sentiment_label,
            "score": sentiment_score,
            "confidence": confidence
        }
    
    def get_sentiment_summary(self, sentiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics for a list of sentiments
        
        Args:
            sentiments: List of sentiment dictionaries
            
        Returns:
            Summary statistics
        """
        if not sentiments:
            return {
                "total": 0,
                "positive": 0,
                "negative": 0,
                "neutral": 0,
                "average_score": 0.0,
                "sentiment_ratio": 0.0
            }
        
        positive = sum(1 for s in sentiments if s["label"] == "POSITIVE")
        negative = sum(1 for s in sentiments if s["label"] == "NEGATIVE")
        neutral = sum(1 for s in sentiments if s["label"] == "NEUTRAL")
        
        # Calculate average score
        scores = [s["score"] for s in sentiments if "score" in s]
        average_score = sum(scores) / len(scores) if scores else 0.0
        
        # Calculate sentiment ratio (positive - negative) / total
        total = len(sentiments)
        sentiment_ratio = (positive - negative) / total if total > 0 else 0.0
        
        return {
            "total": total,
            "positive": positive,
            "negative": negative,
            "neutral": neutral,
            "positive_pct": (positive / total * 100) if total > 0 else 0.0,
            "negative_pct": (negative / total * 100) if total > 0 else 0.0,
            "neutral_pct": (neutral / total * 100) if total > 0 else 0.0,
            "average_score": average_score,
            "sentiment_ratio": sentiment_ratio
        }


# Singleton instance
sentiment_analyzer = SentimentAnalyzer()