"""
Elasticsearch client and index management
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from elasticsearch import Elasticsearch, AsyncElasticsearch
from elasticsearch.helpers import async_bulk
from app.core.config import settings

logger = logging.getLogger(__name__)


class ElasticsearchClient:
    """Client for Elasticsearch operations"""
    
    def __init__(self):
        """Initialize Elasticsearch client"""
        self.client: Optional[AsyncElasticsearch] = None
        self.sync_client: Optional[Elasticsearch] = None
        self.indices = {
            "mentions": "social_mentions",
            "articles": "news_articles"
        }
    
    async def connect(self):
        """Connect to Elasticsearch"""
        if self.client is None:
            try:
                self.client = AsyncElasticsearch(
                    [settings.ELASTICSEARCH_URL],
                    verify_certs=False,
                    ssl_show_warn=False
                )
                # Test connection
                await self.client.info()
                logger.info("Connected to Elasticsearch")
                
                # Create indices if they don't exist
                await self.create_indices()
                
            except Exception as e:
                logger.error(f"Error connecting to Elasticsearch: {str(e)}")
                raise
    
    def connect_sync(self):
        """Connect to Elasticsearch (synchronous)"""
        if self.sync_client is None:
            try:
                self.sync_client = Elasticsearch(
                    [settings.ELASTICSEARCH_URL],
                    verify_certs=False,
                    ssl_show_warn=False
                )
                # Test connection
                self.sync_client.info()
                logger.info("Connected to Elasticsearch (sync)")
            except Exception as e:
                logger.error(f"Error connecting to Elasticsearch: {str(e)}")
                raise
    
    async def close(self):
        """Close Elasticsearch connection"""
        if self.client:
            await self.client.close()
            logger.info("Closed Elasticsearch connection")
    
    async def create_indices(self):
        """Create Elasticsearch indices with mappings"""
        try:
            # Create social mentions index
            mentions_mapping = self._get_mentions_mapping()
            if not await self.client.indices.exists(index=self.indices["mentions"]):
                await self.client.indices.create(
                    index=self.indices["mentions"],
                    body=mentions_mapping
                )
                logger.info(f"Created index: {self.indices['mentions']}")
            
            # Create news articles index
            articles_mapping = self._get_articles_mapping()
            if not await self.client.indices.exists(index=self.indices["articles"]):
                await self.client.indices.create(
                    index=self.indices["articles"],
                    body=articles_mapping
                )
                logger.info(f"Created index: {self.indices['articles']}")
                
        except Exception as e:
            logger.error(f"Error creating indices: {str(e)}")
            raise
    
    def _get_mentions_mapping(self) -> Dict[str, Any]:
        """Get mapping for social mentions index"""
        return {
            "mappings": {
                "properties": {
                    "platform": {"type": "keyword"},
                    "username": {"type": "keyword"},
                    "text": {"type": "text", "analyzer": "english"},
                    "created_at": {"type": "date"},
                    "keyword": {"type": "keyword"},
                    "url": {"type": "keyword"},
                    "engagement": {"type": "object"},
                    "verified": {"type": "boolean"},
                    "follower_count": {"type": "integer"},
                    "mention_id": {"type": "keyword"},
                    "content_hash": {"type": "keyword"},
                    "indexed_at": {"type": "date"},
                    "data_type": {"type": "keyword"},
                    # AI analysis fields
                    "sentiment": {
                        "properties": {
                            "label": {"type": "keyword"},
                            "score": {"type": "float"},
                            "confidence": {"type": "keyword"}
                        }
                    },
                    "entities": {
                        "properties": {
                            "organizations": {"type": "keyword"},
                            "persons": {"type": "keyword"},
                            "locations": {"type": "keyword"},
                            "total_entities": {"type": "integer"}
                        }
                    },
                    "risk": {
                        "properties": {
                            "risk_score": {"type": "float"},
                            "risk_level": {"type": "keyword"},
                            "should_alert": {"type": "boolean"},
                            "factors": {"type": "text"}
                        }
                    }
                }
            },
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0,
                "analysis": {
                    "analyzer": {
                        "english": {
                            "type": "standard",
                            "stopwords": "_english_"
                        }
                    }
                }
            }
        }
    
    def _get_articles_mapping(self) -> Dict[str, Any]:
        """Get mapping for news articles index"""
        return {
            "mappings": {
                "properties": {
                    "title": {"type": "text", "analyzer": "english"},
                    "description": {"type": "text", "analyzer": "english"},
                    "content": {"type": "text", "analyzer": "english"},
                    "author": {"type": "keyword"},
                    "source": {"type": "keyword"},
                    "url": {"type": "keyword"},
                    "published_at": {"type": "date"},
                    "keyword": {"type": "keyword"},
                    "image_url": {"type": "keyword"},
                    "content_hash": {"type": "keyword"},
                    "indexed_at": {"type": "date"},
                    "data_type": {"type": "keyword"},
                    # AI analysis fields
                    "sentiment": {
                        "properties": {
                            "label": {"type": "keyword"},
                            "score": {"type": "float"},
                            "confidence": {"type": "keyword"}
                        }
                    },
                    "entities": {
                        "properties": {
                            "organizations": {"type": "keyword"},
                            "persons": {"type": "keyword"},
                            "locations": {"type": "keyword"},
                            "total_entities": {"type": "integer"}
                        }
                    },
                    "risk": {
                        "properties": {
                            "risk_score": {"type": "float"},
                            "risk_level": {"type": "keyword"},
                            "should_alert": {"type": "boolean"},
                            "factors": {"type": "text"}
                        }
                    }
                }
            },
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0,
                "analysis": {
                    "analyzer": {
                        "english": {
                            "type": "standard",
                            "stopwords": "_english_"
                        }
                    }
                }
            }
        }
    
    async def index_document(
        self,
        index_type: str,
        document: Dict[str, Any],
        doc_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Index a single document
        
        Args:
            index_type: Type of index ('mentions' or 'articles')
            document: Document to index
            doc_id: Optional document ID
            
        Returns:
            Indexing result
        """
        try:
            index_name = self.indices.get(index_type)
            if not index_name:
                raise ValueError(f"Unknown index type: {index_type}")
            
            result = await self.client.index(
                index=index_name,
                id=doc_id,
                document=document
            )
            
            logger.debug(f"Indexed document in {index_name}: {result['_id']}")
            return result
            
        except Exception as e:
            logger.error(f"Error indexing document: {str(e)}")
            raise
    
    async def bulk_index(
        self,
        index_type: str,
        documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Bulk index multiple documents
        
        Args:
            index_type: Type of index ('mentions' or 'articles')
            documents: List of documents to index
            
        Returns:
            Bulk indexing result
        """
        try:
            index_name = self.indices.get(index_type)
            if not index_name:
                raise ValueError(f"Unknown index type: {index_type}")
            
            # Prepare bulk actions
            actions = []
            for doc in documents:
                action = {
                    "_index": index_name,
                    "_source": doc
                }
                # Use content_hash as ID if available
                if "content_hash" in doc:
                    action["_id"] = doc["content_hash"]
                actions.append(action)
            
            # Execute bulk indexing
            success, failed = await async_bulk(self.client, actions)
            
            logger.info(f"Bulk indexed {success} documents in {index_name}, {len(failed)} failed")
            
            return {
                "success": success,
                "failed": len(failed),
                "total": len(documents)
            }
            
        except Exception as e:
            logger.error(f"Error bulk indexing: {str(e)}")
            raise
    
    async def search(
        self,
        index_type: str,
        query: Dict[str, Any],
        size: int = 10,
        from_: int = 0
    ) -> Dict[str, Any]:
        """
        Search documents
        
        Args:
            index_type: Type of index ('mentions' or 'articles')
            query: Elasticsearch query
            size: Number of results to return
            from_: Offset for pagination
            
        Returns:
            Search results
        """
        try:
            index_name = self.indices.get(index_type)
            if not index_name:
                raise ValueError(f"Unknown index type: {index_type}")
            
            result = await self.client.search(
                index=index_name,
                body=query,
                size=size,
                from_=from_
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error searching: {str(e)}")
            raise
    
    async def delete_by_query(
        self,
        index_type: str,
        query: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Delete documents matching query
        
        Args:
            index_type: Type of index ('mentions' or 'articles')
            query: Elasticsearch query
            
        Returns:
            Deletion result
        """
        try:
            index_name = self.indices.get(index_type)
            if not index_name:
                raise ValueError(f"Unknown index type: {index_type}")
            
            result = await self.client.delete_by_query(
                index=index_name,
                body=query
            )
            
            logger.info(f"Deleted {result['deleted']} documents from {index_name}")
            return result
            
        except Exception as e:
            logger.error(f"Error deleting documents: {str(e)}")
            raise


# Singleton instance
es_client = ElasticsearchClient()