"""
Market Insights API endpoints
"""

from typing import Annotated, Optional, List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.db.elasticsearch import es_client
from app.models.user import User
from app.schemas.common import SearchResponse, SearchResult, SentimentTrend, DashboardSummary
from app.crud import risk as risk_crud
from app.crud import partner as partner_crud
from app.crud import ai_investment as investment_crud

router = APIRouter()


@router.get("/mentions", response_model=SearchResponse)
async def search_mentions(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    query: str = Query(..., description="Search query"),
    platform: Optional[str] = Query(None, description="Filter by platform (twitter, reddit, etc.)"),
    sentiment: Optional[str] = Query(None, description="Filter by sentiment (positive, negative, neutral)"),
    date_range: Optional[int] = Query(None, description="Number of days to look back"),
    limit: int = Query(10, ge=1, le=100, description="Number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
) -> SearchResponse:
    """
    Search social mentions from Elasticsearch
    
    Filters:
    - query: Text search query
    - platform: Filter by social platform
    - sentiment: Filter by sentiment label
    - date_range: Number of days to look back
    - limit: Maximum results to return
    - offset: Pagination offset
    """
    try:
        # Ensure Elasticsearch is connected
        if es_client.client is None:
            await es_client.connect()
        
        # Build Elasticsearch query
        must_clauses = [
            {
                "multi_match": {
                    "query": query,
                    "fields": ["text", "username"],
                    "type": "best_fields"
                }
            }
        ]
        
        # Add platform filter
        if platform:
            must_clauses.append({
                "term": {"platform": platform.lower()}
            })
        
        # Add sentiment filter
        if sentiment:
            must_clauses.append({
                "term": {"sentiment.label": sentiment.lower()}
            })
        
        # Add date range filter
        if date_range:
            date_from = datetime.utcnow() - timedelta(days=date_range)
            must_clauses.append({
                "range": {
                    "created_at": {
                        "gte": date_from.isoformat()
                    }
                }
            })
        
        es_query = {
            "query": {
                "bool": {
                    "must": must_clauses
                }
            },
            "sort": [
                {"created_at": {"order": "desc"}}
            ]
        }
        
        # Execute search
        result = await es_client.search(
            index_type="mentions",
            query=es_query,
            size=limit,
            from_=offset
        )
        
        # Format response
        hits = result.get("hits", {})
        total = hits.get("total", {}).get("value", 0)
        took = result.get("took", 0)
        max_score = hits.get("max_score")
        
        search_results = [
            SearchResult(
                id=hit["_id"],
                score=hit["_score"],
                source=hit["_source"]
            )
            for hit in hits.get("hits", [])
        ]
        
        return SearchResponse(
            results=search_results,
            total=total,
            took=took,
            max_score=max_score
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching mentions: {str(e)}"
        )


@router.get("/trends", response_model=List[SentimentTrend])
async def get_sentiment_trends(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    days: int = Query(7, ge=1, le=90, description="Number of days to analyze"),
    keyword: Optional[str] = Query(None, description="Filter by keyword")
) -> List[SentimentTrend]:
    """
    Get sentiment trends over time
    
    Returns daily sentiment breakdown for the specified time period.
    """
    try:
        # Ensure Elasticsearch is connected
        if es_client.client is None:
            await es_client.connect()
        
        # Build date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Build query
        must_clauses = [
            {
                "range": {
                    "created_at": {
                        "gte": start_date.isoformat(),
                        "lte": end_date.isoformat()
                    }
                }
            }
        ]
        
        if keyword:
            must_clauses.append({
                "term": {"keyword": keyword.lower()}
            })
        
        # Aggregation query for daily sentiment breakdown
        es_query = {
            "query": {
                "bool": {
                    "must": must_clauses
                }
            },
            "size": 0,
            "aggs": {
                "daily_trends": {
                    "date_histogram": {
                        "field": "created_at",
                        "calendar_interval": "day",
                        "format": "yyyy-MM-dd"
                    },
                    "aggs": {
                        "sentiments": {
                            "terms": {
                                "field": "sentiment.label"
                            }
                        },
                        "avg_score": {
                            "avg": {
                                "field": "sentiment.score"
                            }
                        }
                    }
                }
            }
        }
        
        result = await es_client.search(
            index_type="mentions",
            query=es_query,
            size=0
        )
        
        # Process aggregation results
        trends = []
        buckets = result.get("aggregations", {}).get("daily_trends", {}).get("buckets", [])
        
        for bucket in buckets:
            date_str = bucket["key_as_string"]
            sentiment_buckets = bucket.get("sentiments", {}).get("buckets", [])
            
            sentiment_counts = {
                "positive": 0,
                "negative": 0,
                "neutral": 0
            }
            
            for sent_bucket in sentiment_buckets:
                label = sent_bucket["key"]
                count = sent_bucket["doc_count"]
                if label in sentiment_counts:
                    sentiment_counts[label] = count
            
            total = sum(sentiment_counts.values())
            avg_score = bucket.get("avg_score", {}).get("value", 0.0) or 0.0
            
            trends.append(SentimentTrend(
                date=date_str,
                positive=sentiment_counts["positive"],
                negative=sentiment_counts["negative"],
                neutral=sentiment_counts["neutral"],
                total=total,
                avg_score=round(avg_score, 2)
            ))
        
        return trends
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting sentiment trends: {str(e)}"
        )


@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> DashboardSummary:
    """
    Get dashboard summary statistics
    
    Returns aggregated statistics for the dashboard overview.
    """
    try:
        # Ensure Elasticsearch is connected
        if es_client.client is None:
            await es_client.connect()
        
        # Get total mentions count
        mentions_query = {
            "query": {"match_all": {}}
        }
        mentions_result = await es_client.search(
            index_type="mentions",
            query=mentions_query,
            size=0
        )
        total_mentions = mentions_result.get("hits", {}).get("total", {}).get("value", 0)
        
        # Get total articles count
        articles_result = await es_client.search(
            index_type="articles",
            query=mentions_query,
            size=0
        )
        total_articles = articles_result.get("hits", {}).get("total", {}).get("value", 0)
        
        # Get sentiment breakdown
        sentiment_query = {
            "query": {"match_all": {}},
            "size": 0,
            "aggs": {
                "sentiments": {
                    "terms": {
                        "field": "sentiment.label"
                    }
                }
            }
        }
        sentiment_result = await es_client.search(
            index_type="mentions",
            query=sentiment_query,
            size=0
        )
        
        sentiment_breakdown = {}
        sentiment_buckets = sentiment_result.get("aggregations", {}).get("sentiments", {}).get("buckets", [])
        for bucket in sentiment_buckets:
            sentiment_breakdown[bucket["key"]] = bucket["doc_count"]
        
        # Get top keywords
        keywords_query = {
            "query": {"match_all": {}},
            "size": 0,
            "aggs": {
                "top_keywords": {
                    "terms": {
                        "field": "keyword",
                        "size": 10
                    }
                }
            }
        }
        keywords_result = await es_client.search(
            index_type="mentions",
            query=keywords_query,
            size=0
        )
        
        top_keywords = []
        keyword_buckets = keywords_result.get("aggregations", {}).get("top_keywords", {}).get("buckets", [])
        for bucket in keyword_buckets:
            top_keywords.append({
                "keyword": bucket["key"],
                "count": bucket["doc_count"]
            })
        
        # Get database statistics
        recent_risks = await risk_crud.get_high_severity_open(db)
        partners = await partner_crud.get_multi(db, skip=0, limit=1000)
        active_partners = len([p for p in partners if p.alignment_score >= 70.0])
        
        # Get total investments
        investments = await investment_crud.get_multi(db, skip=0, limit=1000)
        total_investments = len(investments)
        
        return DashboardSummary(
            total_mentions=total_mentions,
            total_articles=total_articles,
            sentiment_breakdown=sentiment_breakdown,
            top_keywords=top_keywords,
            recent_risks=len(recent_risks),
            active_partners=active_partners,
            total_investments=total_investments
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting dashboard summary: {str(e)}"
        )