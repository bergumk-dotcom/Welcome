"""
Risk classification service for content analysis
"""

import logging
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class RiskClassifier:
    """Service for classifying content risk levels"""
    
    def __init__(self):
        """Initialize the risk classifier"""
        # Risk keywords and their severity weights
        self.risk_keywords = {
            "critical": [
                "lawsuit", "fraud", "scandal", "investigation", "criminal",
                "illegal", "violation", "breach", "hack", "data leak",
                "bankruptcy", "collapse", "shutdown", "layoff", "fired"
            ],
            "high": [
                "controversy", "criticism", "complaint", "dispute", "conflict",
                "warning", "concern", "issue", "problem", "failure",
                "decline", "loss", "negative", "poor", "weak"
            ],
            "medium": [
                "question", "doubt", "uncertainty", "challenge", "risk",
                "delay", "postpone", "change", "restructure", "review"
            ],
            "low": [
                "update", "announcement", "news", "report", "statement",
                "comment", "response", "clarification"
            ]
        }
        
        # Sentiment to risk mapping
        self.sentiment_risk_map = {
            "POSITIVE": -0.2,  # Reduces risk
            "NEUTRAL": 0.0,    # No impact
            "NEGATIVE": 0.3    # Increases risk
        }
    
    def classify(
        self,
        text: str,
        sentiment: Dict[str, Any] = None,
        entities: Dict[str, Any] = None,
        source_credibility: float = 0.5
    ) -> Dict[str, Any]:
        """
        Classify risk level of content
        
        Args:
            text: Text content to analyze
            sentiment: Sentiment analysis result
            entities: Entity extraction result
            source_credibility: Credibility score of the source (0-1)
            
        Returns:
            Risk classification dictionary
        """
        try:
            if not text or not text.strip():
                return self._default_risk()
            
            # Calculate base risk from keywords
            keyword_risk = self._calculate_keyword_risk(text.lower())
            
            # Adjust risk based on sentiment
            sentiment_adjustment = 0.0
            if sentiment:
                sentiment_label = sentiment.get("label", "NEUTRAL")
                sentiment_adjustment = self.sentiment_risk_map.get(sentiment_label, 0.0)
                
                # High confidence negative sentiment increases risk more
                if sentiment_label == "NEGATIVE" and sentiment.get("confidence") == "high":
                    sentiment_adjustment *= 1.5
            
            # Adjust risk based on entities
            entity_adjustment = 0.0
            if entities:
                # More organizations mentioned = potentially higher risk
                org_count = len(entities.get("organizations", []))
                if org_count > 3:
                    entity_adjustment += 0.1
            
            # Calculate final risk score
            base_score = keyword_risk + sentiment_adjustment + entity_adjustment
            
            # Adjust by source credibility (more credible = higher risk if negative)
            final_score = base_score * (0.5 + source_credibility * 0.5)
            
            # Clamp score between 0 and 1
            final_score = max(0.0, min(1.0, final_score))
            
            # Determine risk level
            risk_level = self._score_to_level(final_score)
            
            # Determine if this should create a Risk entry
            should_alert = final_score >= 0.6  # High or Critical risk
            
            return {
                "risk_score": round(final_score, 3),
                "risk_level": risk_level,
                "should_alert": should_alert,
                "keyword_risk": round(keyword_risk, 3),
                "sentiment_adjustment": round(sentiment_adjustment, 3),
                "entity_adjustment": round(entity_adjustment, 3),
                "source_credibility": source_credibility,
                "factors": self._get_risk_factors(text.lower(), sentiment, entities)
            }
            
        except Exception as e:
            logger.error(f"Error classifying risk: {str(e)}")
            return {
                **self._default_risk(),
                "error": str(e)
            }
    
    def classify_batch(
        self,
        texts: List[str],
        sentiments: List[Dict[str, Any]] = None,
        entities_list: List[Dict[str, Any]] = None,
        source_credibilities: List[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Classify risk for multiple texts
        
        Args:
            texts: List of texts to analyze
            sentiments: List of sentiment results
            entities_list: List of entity results
            source_credibilities: List of source credibility scores
            
        Returns:
            List of risk classifications
        """
        results = []
        
        for i, text in enumerate(texts):
            sentiment = sentiments[i] if sentiments and i < len(sentiments) else None
            entities = entities_list[i] if entities_list and i < len(entities_list) else None
            credibility = source_credibilities[i] if source_credibilities and i < len(source_credibilities) else 0.5
            
            result = self.classify(text, sentiment, entities, credibility)
            results.append(result)
        
        return results
    
    def _calculate_keyword_risk(self, text: str) -> float:
        """Calculate risk score based on keyword presence"""
        risk_score = 0.0
        
        # Check for critical keywords
        for keyword in self.risk_keywords["critical"]:
            if keyword in text:
                risk_score += 0.25
        
        # Check for high risk keywords
        for keyword in self.risk_keywords["high"]:
            if keyword in text:
                risk_score += 0.15
        
        # Check for medium risk keywords
        for keyword in self.risk_keywords["medium"]:
            if keyword in text:
                risk_score += 0.08
        
        # Check for low risk keywords
        for keyword in self.risk_keywords["low"]:
            if keyword in text:
                risk_score += 0.02
        
        return min(risk_score, 1.0)
    
    def _score_to_level(self, score: float) -> str:
        """Convert risk score to risk level"""
        if score >= 0.75:
            return "critical"
        elif score >= 0.6:
            return "high"
        elif score >= 0.4:
            return "medium"
        else:
            return "low"
    
    def _get_risk_factors(
        self,
        text: str,
        sentiment: Dict[str, Any] = None,
        entities: Dict[str, Any] = None
    ) -> List[str]:
        """Get list of risk factors found in the content"""
        factors = []
        
        # Check for keyword categories
        for level, keywords in self.risk_keywords.items():
            found_keywords = [kw for kw in keywords if kw in text]
            if found_keywords:
                factors.append(f"{level.capitalize()} risk keywords: {', '.join(found_keywords[:3])}")
        
        # Add sentiment factor
        if sentiment and sentiment.get("label") == "NEGATIVE":
            confidence = sentiment.get("confidence", "unknown")
            factors.append(f"Negative sentiment ({confidence} confidence)")
        
        # Add entity factor
        if entities:
            org_count = len(entities.get("organizations", []))
            if org_count > 0:
                factors.append(f"{org_count} organizations mentioned")
        
        return factors
    
    def _default_risk(self) -> Dict[str, Any]:
        """Return default low risk classification"""
        return {
            "risk_score": 0.1,
            "risk_level": "low",
            "should_alert": False,
            "keyword_risk": 0.0,
            "sentiment_adjustment": 0.0,
            "entity_adjustment": 0.0,
            "source_credibility": 0.5,
            "factors": []
        }
    
    def get_risk_summary(self, risk_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics for risk classifications
        
        Args:
            risk_results: List of risk classification results
            
        Returns:
            Summary statistics
        """
        if not risk_results:
            return {
                "total": 0,
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0,
                "average_score": 0.0,
                "alerts_needed": 0
            }
        
        critical = sum(1 for r in risk_results if r.get("risk_level") == "critical")
        high = sum(1 for r in risk_results if r.get("risk_level") == "high")
        medium = sum(1 for r in risk_results if r.get("risk_level") == "medium")
        low = sum(1 for r in risk_results if r.get("risk_level") == "low")
        
        scores = [r.get("risk_score", 0.0) for r in risk_results]
        average_score = sum(scores) / len(scores) if scores else 0.0
        
        alerts_needed = sum(1 for r in risk_results if r.get("should_alert", False))
        
        total = len(risk_results)
        
        return {
            "total": total,
            "critical": critical,
            "high": high,
            "medium": medium,
            "low": low,
            "critical_pct": (critical / total * 100) if total > 0 else 0.0,
            "high_pct": (high / total * 100) if total > 0 else 0.0,
            "medium_pct": (medium / total * 100) if total > 0 else 0.0,
            "low_pct": (low / total * 100) if total > 0 else 0.0,
            "average_score": round(average_score, 3),
            "alerts_needed": alerts_needed
        }


# Singleton instance
risk_classifier = RiskClassifier()