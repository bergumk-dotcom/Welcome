"""
Data processor service for cleaning, deduplicating, and preparing data
"""

import logging
from datetime import datetime
from typing import List, Dict, Any, Set
import hashlib
import re

logger = logging.getLogger(__name__)


class DataProcessor:
    """Service for processing and cleaning collected data"""
    
    def __init__(self):
        """Initialize the data processor"""
        self.seen_hashes: Set[str] = set()
    
    def process_articles(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process and clean news articles
        
        Args:
            articles: List of raw article dictionaries
            
        Returns:
            List of processed article dictionaries
        """
        try:
            processed = []
            
            for article in articles:
                # Skip if missing required fields
                if not article.get("title") or not article.get("content"):
                    logger.warning(f"Skipping article with missing required fields")
                    continue
                
                # Clean and normalize
                cleaned = self._clean_article(article)
                
                # Check for duplicates
                content_hash = self._generate_content_hash(cleaned["title"], cleaned["content"])
                if content_hash in self.seen_hashes:
                    logger.debug(f"Skipping duplicate article: {cleaned['title'][:50]}...")
                    continue
                
                self.seen_hashes.add(content_hash)
                cleaned["content_hash"] = content_hash
                
                processed.append(cleaned)
            
            logger.info(f"Processed {len(processed)} articles from {len(articles)} raw articles")
            return processed
            
        except Exception as e:
            logger.error(f"Error processing articles: {str(e)}")
            raise
    
    def process_mentions(self, mentions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process and clean social media mentions
        
        Args:
            mentions: List of raw mention dictionaries
            
        Returns:
            List of processed mention dictionaries
        """
        try:
            processed = []
            
            for mention in mentions:
                # Skip if missing required fields
                if not mention.get("text") or not mention.get("platform"):
                    logger.warning(f"Skipping mention with missing required fields")
                    continue
                
                # Clean and normalize
                cleaned = self._clean_mention(mention)
                
                # Check for duplicates
                content_hash = self._generate_content_hash(
                    cleaned["platform"] + cleaned["username"],
                    cleaned["text"]
                )
                if content_hash in self.seen_hashes:
                    logger.debug(f"Skipping duplicate mention: {cleaned['text'][:50]}...")
                    continue
                
                self.seen_hashes.add(content_hash)
                cleaned["content_hash"] = content_hash
                
                processed.append(cleaned)
            
            logger.info(f"Processed {len(processed)} mentions from {len(mentions)} raw mentions")
            return processed
            
        except Exception as e:
            logger.error(f"Error processing mentions: {str(e)}")
            raise
    
    def _clean_article(self, article: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and normalize a news article"""
        
        cleaned = {
            "title": self._clean_text(article.get("title", "")),
            "description": self._clean_text(article.get("description", "")),
            "content": self._clean_text(article.get("content", "")),
            "author": article.get("author", "Unknown"),
            "source": article.get("source", {}).get("name", "Unknown"),
            "url": article.get("url", ""),
            "published_at": self._parse_datetime(article.get("publishedAt")),
            "keyword": article.get("keyword", ""),
            "image_url": article.get("urlToImage"),
        }
        
        return cleaned
    
    def _clean_mention(self, mention: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and normalize a social media mention"""
        
        cleaned = {
            "platform": mention.get("platform", "unknown").lower(),
            "username": mention.get("username", "anonymous"),
            "text": self._clean_text(mention.get("text", "")),
            "created_at": self._parse_datetime(mention.get("created_at")),
            "keyword": mention.get("keyword", ""),
            "url": mention.get("url", ""),
            "engagement": mention.get("engagement", {}),
            "verified": mention.get("verified", False),
            "follower_count": mention.get("follower_count", 0),
            "mention_id": mention.get("id", ""),
        }
        
        return cleaned
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text content
        
        Args:
            text: Raw text string
            
        Returns:
            Cleaned text string
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\'\"@#]', '', text)
        
        # Trim
        text = text.strip()
        
        return text
    
    def _parse_datetime(self, dt_string: Any) -> datetime:
        """
        Parse datetime string to datetime object
        
        Args:
            dt_string: Datetime string or datetime object
            
        Returns:
            Datetime object
        """
        if isinstance(dt_string, datetime):
            return dt_string
        
        if not dt_string:
            return datetime.utcnow()
        
        try:
            # Try ISO format first
            return datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            try:
                # Try common formats
                for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d"]:
                    try:
                        return datetime.strptime(str(dt_string), fmt)
                    except ValueError:
                        continue
            except Exception:
                pass
        
        # Default to current time if parsing fails
        logger.warning(f"Could not parse datetime: {dt_string}, using current time")
        return datetime.utcnow()
    
    def _generate_content_hash(self, identifier: str, content: str) -> str:
        """
        Generate a hash for content deduplication
        
        Args:
            identifier: Unique identifier (e.g., title, username)
            content: Content text
            
        Returns:
            Hash string
        """
        combined = f"{identifier}:{content[:200]}"  # Use first 200 chars
        return hashlib.sha256(combined.encode()).hexdigest()
    
    def reset_seen_hashes(self):
        """Reset the seen hashes set (useful for testing or periodic cleanup)"""
        self.seen_hashes.clear()
        logger.info("Reset seen hashes")
    
    def prepare_for_elasticsearch(
        self, 
        data: Dict[str, Any], 
        data_type: str
    ) -> Dict[str, Any]:
        """
        Prepare data for Elasticsearch indexing
        
        Args:
            data: Processed data dictionary
            data_type: Type of data ('article' or 'mention')
            
        Returns:
            Data formatted for Elasticsearch
        """
        # Add metadata
        es_data = {
            **data,
            "data_type": data_type,
            "indexed_at": datetime.utcnow().isoformat(),
        }
        
        # Ensure datetime fields are in ISO format
        for field in ["published_at", "created_at"]:
            if field in es_data and isinstance(es_data[field], datetime):
                es_data[field] = es_data[field].isoformat()
        
        return es_data


# Singleton instance
data_processor = DataProcessor()