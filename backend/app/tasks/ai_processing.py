"""
Celery tasks for AI processing
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.core.celery_app import celery_app
from app.db.session import async_session_maker
from app.db.elasticsearch import es_client
from app.models.partner import Partner
from app.models.partner_metric import PartnerMetric
from app.models.risk import Risk
from app.services.sentiment_analyzer import sentiment_analyzer
from app.services.entity_extractor import entity_extractor
from app.services.risk_classifier import risk_classifier
from app.services.broadcaster import broadcaster

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    name="app.tasks.ai_processing.analyze_content",
    max_retries=3,
    default_retry_delay=60
)
def analyze_content(
    self,
    content: str,
    content_type: str,
    keyword: str,
    partner_id: int,
    metadata: Optional[Dict[str, Any]] = None
):
    """
    Analyze content with AI models (sentiment, NER, risk classification)
    
    Args:
        content: Text content to analyze
        content_type: Type of content ('article' or 'mention')
        keyword: Keyword associated with the content
        partner_id: Partner ID
        metadata: Additional metadata about the content
    """
    try:
        logger.info(f"Analyzing {content_type} for keyword: {keyword}")
        
        import asyncio
        result = asyncio.run(_analyze_content_async(
            content, content_type, keyword, partner_id, metadata
        ))
        
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing content: {str(e)}")
        raise self.retry(exc=e)


async def _analyze_content_async(
    content: str,
    content_type: str,
    keyword: str,
    partner_id: int,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Async function to analyze content with AI models
    """
    try:
        if not metadata:
            metadata = {}
        
        # Run sentiment analysis
        logger.debug("Running sentiment analysis")
        sentiment = sentiment_analyzer.analyze(content)
        
        # Run entity extraction
        logger.debug("Running entity extraction")
        entities = entity_extractor.extract(content)
        
        # Determine source credibility (simplified)
        source_credibility = 0.7  # Default
        if content_type == "article":
            # Higher credibility for known sources
            source = metadata.get("source", "").lower()
            if any(trusted in source for trusted in ["reuters", "bloomberg", "wsj"]):
                source_credibility = 0.9
        elif content_type == "mention":
            # Credibility based on verification and followers
            if metadata.get("verified"):
                source_credibility = 0.8
        
        # Run risk classification
        logger.debug("Running risk classification")
        risk = risk_classifier.classify(
            text=content,
            sentiment=sentiment,
            entities=entities,
            source_credibility=source_credibility
        )
        
        # Update Elasticsearch with AI analysis
        await es_client.connect()
        
        # Prepare update data
        ai_data = {
            "sentiment": sentiment,
            "entities": entities,
            "risk": risk
        }
        
        # Update the document in Elasticsearch
        index_type = "articles" if content_type == "article" else "mentions"
        
        # Search for the document by content (simplified - in production use content_hash)
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"keyword": keyword}},
                        {"match_phrase": {"text" if content_type == "mention" else "content": content[:100]}}
                    ]
                }
            }
        }
        
        try:
            search_result = await es_client.search(index_type, query, size=1)
            if search_result["hits"]["total"]["value"] > 0:
                doc_id = search_result["hits"]["hits"][0]["_id"]
                # Update the document
                await es_client.client.update(
                    index=es_client.indices[index_type],
                    id=doc_id,
                    body={"doc": ai_data}
                )
                logger.debug(f"Updated document {doc_id} with AI analysis")
        except Exception as e:
            logger.warning(f"Could not update Elasticsearch document: {str(e)}")
        
        await es_client.close()
        
        # If high risk, create Risk entry and trigger classification task
        if risk["should_alert"]:
            classify_risk.delay(
                content=content,
                content_type=content_type,
                keyword=keyword,
                partner_id=partner_id,
                risk_data=risk,
                sentiment_data=sentiment,
                metadata=metadata
            )
        
        result = {
            "content_type": content_type,
            "keyword": keyword,
            "partner_id": partner_id,
            "sentiment": sentiment["label"],
            "sentiment_score": sentiment["score"],
            "risk_level": risk["risk_level"],
            "risk_score": risk["risk_score"],
            "entities_found": entities["total_entities"],
            "should_alert": risk["should_alert"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Content analysis complete: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in _analyze_content_async: {str(e)}")
        raise


@celery_app.task(
    bind=True,
    name="app.tasks.ai_processing.classify_risk",
    max_retries=2
)
def classify_risk(
    self,
    content: str,
    content_type: str,
    keyword: str,
    partner_id: int,
    risk_data: Dict[str, Any],
    sentiment_data: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None
):
    """
    Create a Risk entry in the database for high-risk content
    
    Args:
        content: Text content
        content_type: Type of content
        keyword: Associated keyword
        partner_id: Partner ID
        risk_data: Risk classification data
        sentiment_data: Sentiment analysis data
        metadata: Additional metadata
    """
    try:
        logger.info(f"Creating risk entry for partner {partner_id}")
        
        import asyncio
        result = asyncio.run(_classify_risk_async(
            content, content_type, keyword, partner_id,
            risk_data, sentiment_data, metadata
        ))
        
        return result
        
    except Exception as e:
        logger.error(f"Error classifying risk: {str(e)}")
        raise self.retry(exc=e)


async def _classify_risk_async(
    content: str,
    content_type: str,
    keyword: str,
    partner_id: int,
    risk_data: Dict[str, Any],
    sentiment_data: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Async function to create risk entry"""
    async with async_session_maker() as session:
        try:
            if not metadata:
                metadata = {}
            
            # Determine severity
            risk_level = risk_data["risk_level"]
            severity_map = {
                "critical": "critical",
                "high": "high",
                "medium": "medium",
                "low": "low"
            }
            severity = severity_map.get(risk_level, "medium")
            
            # Create description
            description = f"{content_type.capitalize()} mentioning '{keyword}' "
            description += f"with {sentiment_data['label'].lower()} sentiment "
            description += f"and {risk_level} risk level."
            
            # Create source URL
            source_url = metadata.get("url", "")
            if not source_url and content_type == "article":
                source_url = f"Article: {metadata.get('title', 'Unknown')}"
            elif not source_url and content_type == "mention":
                source_url = f"{metadata.get('platform', 'Unknown')} post by {metadata.get('username', 'Unknown')}"
            
            # Create Risk entry
            risk_entry = Risk(
                partner_id=partner_id,
                title=f"{risk_level.upper()} Risk: {keyword}",
                description=description,
                severity=severity,
                category="sentiment" if abs(sentiment_data.get("score", 0)) > 0.5 else "compliance",
                source=metadata.get("source") or metadata.get("platform", "Unknown"),
                source_url=source_url,
                detected_at=datetime.utcnow(),
                status="open",
                risk_score=risk_data["risk_score"],
                sentiment_score=sentiment_data.get("score", 0.0),
                metadata={
                    "keyword": keyword,
                    "content_type": content_type,
                    "risk_factors": risk_data.get("factors", []),
                    "sentiment_confidence": sentiment_data.get("confidence", "unknown"),
                    **metadata
                }
            )
            
            session.add(risk_entry)
            await session.commit()
            await session.refresh(risk_entry)
            
            logger.info(f"Created risk entry {risk_entry.id} for partner {partner_id}")
            
            # Broadcast new high-severity risk
            if severity in ["high", "critical"]:
                try:
                    broadcaster.broadcast_new_risk({
                        "id": risk_entry.id,
                        "partner_id": partner_id,
                        "title": risk_entry.title,
                        "severity": severity,
                        "category": risk_entry.category,
                        "risk_score": risk_data["risk_score"],
                        "description": description[:200] + "..." if len(description) > 200 else description
                    })
                except Exception as e:
                    logger.error(f"Failed to broadcast new risk: {e}")
            
            return {
                "risk_id": risk_entry.id,
                "partner_id": partner_id,
                "severity": severity,
                "risk_score": risk_data["risk_score"],
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            await session.rollback()
            logger.error(f"Error in _classify_risk_async: {str(e)}")
            raise


@celery_app.task(
    bind=True,
    name="app.tasks.ai_processing.update_metrics",
    max_retries=2
)
def update_metrics(self):
    """
    Periodic task to update partner metrics based on collected data
    Runs every hour
    """
    try:
        logger.info("Starting metrics update")
        
        import asyncio
        result = asyncio.run(_update_metrics_async())
        
        return result
        
    except Exception as e:
        logger.error(f"Error updating metrics: {str(e)}")
        raise self.retry(exc=e)


async def _update_metrics_async() -> Dict[str, Any]:
    """Async function to update partner metrics"""
    async with async_session_maker() as session:
        try:
            # Get all active partners
            stmt = select(Partner).where(Partner.is_active == True)
            result = await session.execute(stmt)
            partners = result.scalars().all()
            
            if not partners:
                return {"status": "success", "message": "No active partners"}
            
            logger.info(f"Updating metrics for {len(partners)} partners")
            
            updated_count = 0
            for partner in partners:
                try:
                    # Update metrics for this partner
                    await _update_partner_metrics(session, partner.id)
                    updated_count += 1
                except Exception as e:
                    logger.error(f"Error updating metrics for partner {partner.id}: {str(e)}")
            
            await session.commit()
            
            return {
                "status": "success",
                "partners_updated": updated_count,
                "total_partners": len(partners),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            await session.rollback()
            logger.error(f"Error in _update_metrics_async: {str(e)}")
            raise


async def _update_partner_metrics(session: AsyncSession, partner_id: int):
    """Update metrics for a specific partner"""
    try:
        # Connect to Elasticsearch
        await es_client.connect()
        
        # Query recent data for this partner (last 24 hours)
        from_time = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Get partner's keywords
        from app.models.monitored_keyword import MonitoredKeyword
        stmt = select(MonitoredKeyword).where(
            MonitoredKeyword.partner_id == partner_id,
            MonitoredKeyword.is_active == True
        )
        result = await session.execute(stmt)
        keywords = [k.keyword for k in result.scalars().all()]
        
        if not keywords:
            logger.warning(f"No keywords found for partner {partner_id}")
            await es_client.close()
            return
        
        # Query Elasticsearch for mentions
        mentions_query = {
            "query": {
                "bool": {
                    "must": [
                        {"terms": {"keyword": keywords}},
                        {"range": {"created_at": {"gte": from_time.isoformat()}}}
                    ]
                }
            },
            "aggs": {
                "sentiment_breakdown": {
                    "terms": {"field": "sentiment.label"}
                },
                "avg_sentiment": {
                    "avg": {"field": "sentiment.score"}
                }
            }
        }
        
        mentions_result = await es_client.search("mentions", mentions_query, size=0)
        
        # Extract metrics
        total_mentions = mentions_result["hits"]["total"]["value"]
        sentiment_aggs = mentions_result.get("aggregations", {})
        avg_sentiment = sentiment_aggs.get("avg_sentiment", {}).get("value", 0.0)
        
        # Calculate sentiment breakdown
        sentiment_buckets = sentiment_aggs.get("sentiment_breakdown", {}).get("buckets", [])
        positive_count = next((b["doc_count"] for b in sentiment_buckets if b["key"] == "POSITIVE"), 0)
        negative_count = next((b["doc_count"] for b in sentiment_buckets if b["key"] == "NEGATIVE"), 0)
        
        # Calculate sentiment score (0-100)
        if total_mentions > 0:
            sentiment_score = ((positive_count - negative_count) / total_mentions + 1) * 50
        else:
            sentiment_score = 50.0  # Neutral
        
        # Get risk count
        from app.models.risk import Risk
        risk_stmt = select(Risk).where(
            Risk.partner_id == partner_id,
            Risk.detected_at >= from_time,
            Risk.status == "open"
        )
        risk_result = await session.execute(risk_stmt)
        open_risks = len(risk_result.scalars().all())
        
        # Calculate overall score (simplified)
        overall_score = sentiment_score * 0.7 + max(0, 100 - open_risks * 10) * 0.3
        
        # Create or update PartnerMetric
        metric_stmt = select(PartnerMetric).where(
            PartnerMetric.partner_id == partner_id,
            PartnerMetric.metric_date == from_time.date()
        )
        metric_result = await session.execute(metric_stmt)
        metric = metric_result.scalar_one_or_none()
        
        if metric:
            # Update existing metric
            metric.sentiment_score = round(sentiment_score, 2)
            metric.mention_count = total_mentions
            metric.risk_count = open_risks
            metric.overall_score = round(overall_score, 2)
            metric.updated_at = datetime.utcnow()
        else:
            # Create new metric
            metric = PartnerMetric(
                partner_id=partner_id,
                metric_date=from_time.date(),
                sentiment_score=round(sentiment_score, 2),
                mention_count=total_mentions,
                risk_count=open_risks,
                overall_score=round(overall_score, 2)
            )
            session.add(metric)
        
        await es_client.close()
        
        logger.info(f"Updated metrics for partner {partner_id}: score={overall_score:.2f}, mentions={total_mentions}")
        
        # Broadcast partner metrics update
        try:
            # Get partner name
            partner_stmt = select(Partner).where(Partner.id == partner_id)
            partner_result = await session.execute(partner_stmt)
            partner = partner_result.scalar_one_or_none()
            
            if partner:
                broadcaster.broadcast_partner_updated({
                    "id": partner_id,
                    "name": partner.name,
                    "sentiment_score": round(sentiment_score, 2),
                    "mention_count": total_mentions,
                    "risk_count": open_risks,
                    "overall_score": round(overall_score, 2)
                })
        except Exception as e:
            logger.error(f"Failed to broadcast partner update: {e}")
        
    except Exception as e:
        logger.error(f"Error updating partner metrics: {str(e)}")
        raise