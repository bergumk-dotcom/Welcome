"""
News API service for fetching news articles
Currently uses mock data, can be replaced with real NewsAPI integration
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
import random

logger = logging.getLogger(__name__)


class NewsAPIService:
    """Service for fetching news articles"""
    
    def __init__(self):
        """Initialize the news API service"""
        self.mock_sources = [
            "TechCrunch", "VentureBeat", "The Verge", "Wired", 
            "MIT Technology Review", "AI News", "Reuters Tech"
        ]
        self.mock_authors = [
            "John Smith", "Sarah Johnson", "Michael Chen", 
            "Emily Davis", "David Wilson", "Lisa Anderson"
        ]
    
    async def fetch_articles(
        self, 
        keywords: List[str], 
        from_date: datetime = None,
        to_date: datetime = None,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Fetch news articles for given keywords
        
        Args:
            keywords: List of keywords to search for
            from_date: Start date for articles
            to_date: End date for articles
            max_results: Maximum number of results to return
            
        Returns:
            List of article dictionaries
        """
        try:
            # Set default dates if not provided
            if not to_date:
                to_date = datetime.utcnow()
            if not from_date:
                from_date = to_date - timedelta(days=7)
            
            logger.info(f"Fetching articles for keywords: {keywords}")
            
            # Generate mock articles
            articles = []
            for keyword in keywords:
                num_articles = random.randint(1, max_results // len(keywords) + 1)
                for i in range(num_articles):
                    article = self._generate_mock_article(keyword, from_date, to_date)
                    articles.append(article)
            
            # Limit to max_results
            articles = articles[:max_results]
            
            logger.info(f"Fetched {len(articles)} articles")
            return articles
            
        except Exception as e:
            logger.error(f"Error fetching articles: {str(e)}")
            raise
    
    def _generate_mock_article(
        self, 
        keyword: str, 
        from_date: datetime, 
        to_date: datetime
    ) -> Dict[str, Any]:
        """Generate a mock news article"""
        
        # Generate random timestamp between from_date and to_date
        time_diff = to_date - from_date
        random_seconds = random.randint(0, int(time_diff.total_seconds()))
        published_at = from_date + timedelta(seconds=random_seconds)
        
        # Generate article content
        templates = [
            f"Breaking: {keyword} announces major breakthrough in AI technology",
            f"{keyword} faces regulatory scrutiny over data practices",
            f"New partnership: {keyword} collaborates with industry leaders",
            f"{keyword} reports strong quarterly earnings, stock surges",
            f"Controversy: {keyword} criticized for recent policy changes",
            f"{keyword} launches innovative product in competitive market",
            f"Analysis: How {keyword} is reshaping the tech industry",
            f"{keyword} expands operations to new international markets",
        ]
        
        title = random.choice(templates)
        
        description = (
            f"Latest developments regarding {keyword}. "
            f"Industry experts weigh in on the implications for the market. "
            f"This could significantly impact the competitive landscape."
        )
        
        content = (
            f"{description} "
            f"According to sources close to the matter, {keyword} has been "
            f"working on this initiative for several months. The announcement "
            f"comes at a critical time for the industry, with increasing "
            f"competition and regulatory pressure. Analysts are divided on "
            f"the potential impact, with some seeing it as a positive move "
            f"while others express concerns about implementation challenges."
        )
        
        return {
            "source": {
                "id": None,
                "name": random.choice(self.mock_sources)
            },
            "author": random.choice(self.mock_authors),
            "title": title,
            "description": description,
            "url": f"https://example.com/article/{random.randint(1000, 9999)}",
            "urlToImage": f"https://example.com/image/{random.randint(100, 999)}.jpg",
            "publishedAt": published_at.isoformat(),
            "content": content,
            "keyword": keyword
        }
    
    async def fetch_articles_by_keyword(
        self, 
        keyword: str, 
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Fetch articles for a single keyword
        
        Args:
            keyword: Keyword to search for
            max_results: Maximum number of results
            
        Returns:
            List of article dictionaries
        """
        return await self.fetch_articles([keyword], max_results=max_results)


# Singleton instance
news_api_service = NewsAPIService()