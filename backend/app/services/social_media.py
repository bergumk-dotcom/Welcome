"""
Social media service for generating mock social media data
Can be extended to integrate with real social media APIs (Twitter, Reddit, etc.)
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
import random
import hashlib

logger = logging.getLogger(__name__)


class SocialMediaService:
    """Service for fetching social media mentions"""
    
    def __init__(self):
        """Initialize the social media service"""
        self.platforms = ["twitter", "reddit", "linkedin", "facebook"]
        self.mock_users = [
            "tech_enthusiast", "ai_researcher", "startup_founder", 
            "industry_analyst", "venture_capitalist", "tech_journalist",
            "developer_advocate", "product_manager", "data_scientist",
            "cto_insights", "innovation_hub", "tech_trends"
        ]
        
        self.sentiment_templates = {
            "positive": [
                "Excited about {keyword}'s latest innovation! This is game-changing.",
                "Impressed by {keyword}'s approach to solving this problem.",
                "{keyword} is leading the way in this space. Great work!",
                "Just tried {keyword}'s new feature - absolutely love it!",
                "Bullish on {keyword}. They're doing amazing things.",
            ],
            "negative": [
                "Concerned about {keyword}'s recent decisions. Not a good look.",
                "{keyword} needs to address these issues ASAP.",
                "Disappointed with {keyword}'s handling of this situation.",
                "Red flags with {keyword}. Proceed with caution.",
                "{keyword}'s latest move raises serious questions.",
            ],
            "neutral": [
                "Interesting developments at {keyword}. Worth watching.",
                "{keyword} announces new initiative. Details here:",
                "Analysis: What {keyword}'s strategy means for the industry.",
                "{keyword} in the news today. Here's what we know:",
                "Breaking: {keyword} makes announcement. More to come.",
            ]
        }
    
    async def fetch_mentions(
        self,
        keywords: List[str],
        from_date: datetime = None,
        to_date: datetime = None,
        max_results: int = 50,
        platforms: List[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch social media mentions for given keywords
        
        Args:
            keywords: List of keywords to search for
            from_date: Start date for mentions
            to_date: End date for mentions
            max_results: Maximum number of results to return
            platforms: List of platforms to search (default: all)
            
        Returns:
            List of mention dictionaries
        """
        try:
            # Set default dates if not provided
            if not to_date:
                to_date = datetime.utcnow()
            if not from_date:
                from_date = to_date - timedelta(days=7)
            
            # Use all platforms if not specified
            if not platforms:
                platforms = self.platforms
            
            logger.info(f"Fetching mentions for keywords: {keywords} on platforms: {platforms}")
            
            # Generate mock mentions
            mentions = []
            for keyword in keywords:
                num_mentions = random.randint(5, max_results // len(keywords) + 5)
                for i in range(num_mentions):
                    mention = self._generate_mock_mention(
                        keyword, 
                        from_date, 
                        to_date, 
                        platforms
                    )
                    mentions.append(mention)
            
            # Limit to max_results
            mentions = mentions[:max_results]
            
            logger.info(f"Fetched {len(mentions)} mentions")
            return mentions
            
        except Exception as e:
            logger.error(f"Error fetching mentions: {str(e)}")
            raise
    
    def _generate_mock_mention(
        self,
        keyword: str,
        from_date: datetime,
        to_date: datetime,
        platforms: List[str]
    ) -> Dict[str, Any]:
        """Generate a mock social media mention"""
        
        # Generate random timestamp
        time_diff = to_date - from_date
        random_seconds = random.randint(0, int(time_diff.total_seconds()))
        created_at = from_date + timedelta(seconds=random_seconds)
        
        # Select random sentiment and template
        sentiment = random.choice(["positive", "negative", "neutral"])
        template = random.choice(self.sentiment_templates[sentiment])
        text = template.format(keyword=keyword)
        
        # Select platform and user
        platform = random.choice(platforms)
        username = random.choice(self.mock_users)
        
        # Generate engagement metrics
        engagement = self._generate_engagement_metrics(platform)
        
        # Generate unique ID
        mention_id = hashlib.md5(
            f"{keyword}{username}{created_at.isoformat()}".encode()
        ).hexdigest()[:16]
        
        return {
            "id": mention_id,
            "platform": platform,
            "username": username,
            "text": text,
            "created_at": created_at.isoformat(),
            "keyword": keyword,
            "url": self._generate_url(platform, username, mention_id),
            "engagement": engagement,
            "verified": random.choice([True, False]),
            "follower_count": random.randint(100, 100000),
            "sentiment_hint": sentiment,  # For testing, remove in production
        }
    
    def _generate_engagement_metrics(self, platform: str) -> Dict[str, int]:
        """Generate realistic engagement metrics based on platform"""
        
        base_engagement = {
            "twitter": {
                "likes": random.randint(0, 1000),
                "retweets": random.randint(0, 200),
                "replies": random.randint(0, 50),
            },
            "reddit": {
                "upvotes": random.randint(0, 5000),
                "downvotes": random.randint(0, 500),
                "comments": random.randint(0, 200),
            },
            "linkedin": {
                "likes": random.randint(0, 500),
                "comments": random.randint(0, 50),
                "shares": random.randint(0, 100),
            },
            "facebook": {
                "likes": random.randint(0, 1000),
                "comments": random.randint(0, 100),
                "shares": random.randint(0, 200),
            }
        }
        
        return base_engagement.get(platform, {"interactions": random.randint(0, 100)})
    
    def _generate_url(self, platform: str, username: str, mention_id: str) -> str:
        """Generate a mock URL for the mention"""
        
        url_templates = {
            "twitter": f"https://twitter.com/{username}/status/{mention_id}",
            "reddit": f"https://reddit.com/r/technology/comments/{mention_id}",
            "linkedin": f"https://linkedin.com/posts/{username}_{mention_id}",
            "facebook": f"https://facebook.com/{username}/posts/{mention_id}",
        }
        
        return url_templates.get(platform, f"https://{platform}.com/{mention_id}")
    
    async def fetch_mentions_by_keyword(
        self,
        keyword: str,
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Fetch mentions for a single keyword
        
        Args:
            keyword: Keyword to search for
            max_results: Maximum number of results
            
        Returns:
            List of mention dictionaries
        """
        return await self.fetch_mentions([keyword], max_results=max_results)


# Singleton instance
social_media_service = SocialMediaService()