"""
Base adapter class for external data sources.
Defines the interface and common functionality for all data source adapters.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class DataSourceType(str, Enum):
    """Types of data sources."""
    NEWS = "news"
    REDDIT = "reddit"
    TWITTER = "twitter"
    MOCK = "mock"


class DataSourceError(Exception):
    """Base exception for data source errors."""
    pass


class RateLimitError(DataSourceError):
    """Exception raised when rate limit is exceeded."""
    pass


class AuthenticationError(DataSourceError):
    """Exception raised when authentication fails."""
    pass


class BaseAdapter(ABC):
    """
    Abstract base class for data source adapters.
    
    All adapters must implement:
    - fetch(): Retrieve raw data from the source
    - normalize(): Convert raw data to standard format
    - validate(): Validate the normalized data
    """
    
    def __init__(
        self,
        source_type: DataSourceType,
        enabled: bool = True,
        cache_ttl: int = 3600,
        **kwargs
    ):
        """
        Initialize the adapter.
        
        Args:
            source_type: Type of data source
            enabled: Whether the adapter is enabled
            cache_ttl: Cache time-to-live in seconds
            **kwargs: Additional adapter-specific configuration
        """
        self.source_type = source_type
        self.enabled = enabled
        self.cache_ttl = cache_ttl
        self.config = kwargs
        self._metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "rate_limit_hits": 0,
            "last_request_time": None,
            "last_error": None,
        }
        
    @abstractmethod
    async def fetch(
        self,
        keywords: List[str],
        limit: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch raw data from the external source.
        
        Args:
            keywords: List of keywords to search for
            limit: Maximum number of results to return
            **kwargs: Additional source-specific parameters
            
        Returns:
            List of raw data items from the source
            
        Raises:
            DataSourceError: If fetching fails
            RateLimitError: If rate limit is exceeded
            AuthenticationError: If authentication fails
        """
        pass
    
    @abstractmethod
    def normalize(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize raw data to standard format.
        
        Standard format:
        {
            "id": str,              # Unique identifier
            "source": str,          # Source name (news/reddit/twitter)
            "title": str,           # Title or headline
            "content": str,         # Main content/text
            "url": str,             # URL to original content
            "author": str,          # Author/username
            "published_at": datetime,  # Publication timestamp
            "metadata": dict,       # Source-specific metadata
            "keywords": List[str],  # Matched keywords
        }
        
        Args:
            raw_data: Raw data from the source
            
        Returns:
            List of normalized data items
        """
        pass
    
    def validate(self, normalized_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Validate normalized data.
        
        Args:
            normalized_data: Normalized data items
            
        Returns:
            List of valid data items (invalid items are filtered out)
        """
        valid_items = []
        required_fields = ["id", "source", "title", "content", "url", "published_at"]
        
        for item in normalized_data:
            try:
                # Check required fields
                missing_fields = [f for f in required_fields if f not in item]
                if missing_fields:
                    logger.warning(
                        f"Item missing required fields: {missing_fields}",
                        extra={"item_id": item.get("id", "unknown")}
                    )
                    continue
                
                # Validate types
                if not isinstance(item["published_at"], datetime):
                    logger.warning(
                        f"Invalid published_at type: {type(item['published_at'])}",
                        extra={"item_id": item["id"]}
                    )
                    continue
                
                valid_items.append(item)
                
            except Exception as e:
                logger.error(
                    f"Error validating item: {str(e)}",
                    extra={"item": item}
                )
                continue
        
        return valid_items
    
    async def fetch_and_normalize(
        self,
        keywords: List[str],
        limit: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Fetch, normalize, and validate data in one operation.
        
        Args:
            keywords: List of keywords to search for
            limit: Maximum number of results to return
            **kwargs: Additional source-specific parameters
            
        Returns:
            List of validated, normalized data items
            
        Raises:
            DataSourceError: If the operation fails
        """
        if not self.enabled:
            logger.info(f"{self.source_type} adapter is disabled")
            return []
        
        try:
            # Update metrics
            self._metrics["total_requests"] += 1
            self._metrics["last_request_time"] = datetime.utcnow()
            
            # Fetch raw data
            raw_data = await self.fetch(keywords, limit, **kwargs)
            
            # Normalize data
            normalized_data = self.normalize(raw_data)
            
            # Validate data
            valid_data = self.validate(normalized_data)
            
            # Update success metrics
            self._metrics["successful_requests"] += 1
            
            logger.info(
                f"Successfully fetched {len(valid_data)} items from {self.source_type}",
                extra={
                    "source": self.source_type,
                    "keywords": keywords,
                    "raw_count": len(raw_data),
                    "normalized_count": len(normalized_data),
                    "valid_count": len(valid_data),
                }
            )
            
            return valid_data
            
        except RateLimitError as e:
            self._metrics["rate_limit_hits"] += 1
            self._metrics["failed_requests"] += 1
            self._metrics["last_error"] = str(e)
            logger.warning(
                f"Rate limit hit for {self.source_type}: {str(e)}",
                extra={"source": self.source_type}
            )
            raise
            
        except Exception as e:
            self._metrics["failed_requests"] += 1
            self._metrics["last_error"] = str(e)
            logger.error(
                f"Error fetching from {self.source_type}: {str(e)}",
                extra={"source": self.source_type, "keywords": keywords}
            )
            raise DataSourceError(f"Failed to fetch from {self.source_type}: {str(e)}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get adapter metrics.
        
        Returns:
            Dictionary of metrics
        """
        return {
            "source_type": self.source_type,
            "enabled": self.enabled,
            **self._metrics
        }
    
    def reset_metrics(self):
        """Reset adapter metrics."""
        self._metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "rate_limit_hits": 0,
            "last_request_time": None,
            "last_error": None,
        }
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test the connection to the data source.
        
        Returns:
            Dictionary with connection status and details
        """
        try:
            # Try to fetch a small amount of data
            result = await self.fetch_and_normalize(
                keywords=["test"],
                limit=1
            )
            
            return {
                "status": "connected",
                "source": self.source_type,
                "enabled": self.enabled,
                "message": "Connection successful",
                "items_fetched": len(result),
            }
            
        except RateLimitError as e:
            return {
                "status": "rate_limited",
                "source": self.source_type,
                "enabled": self.enabled,
                "message": str(e),
            }
            
        except AuthenticationError as e:
            return {
                "status": "authentication_failed",
                "source": self.source_type,
                "enabled": self.enabled,
                "message": str(e),
            }
            
        except Exception as e:
            return {
                "status": "error",
                "source": self.source_type,
                "enabled": self.enabled,
                "message": str(e),
            }