"""
Analytics service for advanced data analysis and reporting
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from app.db.elasticsearch import es_client
from app.models.risk import Risk, RiskSeverity
from app.models.partner import Partner
from app.models.partner_metric import PartnerMetric
from app.models.ai_investment import AIInvestment

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for advanced analytics and trend analysis"""
    
    async def get_historical_trends(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime,
        metric_type: str = "all"
    ) -> Dict[str, Any]:
        """
        Calculate historical trends with MoM and YoY comparisons
        
        Args:
            db: Database session
            start_date: Start date for analysis
            end_date: End date for analysis
            metric_type: Type of metrics to analyze
            
        Returns:
            Historical trend data with comparisons
        """
        try:
            # Calculate previous periods for comparison
            period_days = (end_date - start_date).days
            mom_start = start_date - timedelta(days=30)
            mom_end = start_date
            yoy_start = start_date - timedelta(days=365)
            yoy_end = end_date - timedelta(days=365)
            
            # Get current period data
            current_data = await self._get_period_metrics(
                db, start_date, end_date, metric_type
            )
            
            # Get MoM comparison data
            mom_data = await self._get_period_metrics(
                db, mom_start, mom_end, metric_type
            )
            
            # Get YoY comparison data
            yoy_data = await self._get_period_metrics(
                db, yoy_start, yoy_end, metric_type
            )
            
            # Calculate changes
            mom_change = self._calculate_change(current_data, mom_data)
            yoy_change = self._calculate_change(current_data, yoy_data)
            
            return {
                "period": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                    "days": period_days
                },
                "current": current_data,
                "comparisons": {
                    "month_over_month": {
                        "data": mom_data,
                        "change": mom_change
                    },
                    "year_over_year": {
                        "data": yoy_data,
                        "change": yoy_change
                    }
                },
                "trends": await self._calculate_trends(db, start_date, end_date)
            }
            
        except Exception as e:
            logger.error(f"Error calculating historical trends: {str(e)}")
            raise
    
    async def get_sentiment_breakdown(
        self,
        start_date: datetime,
        end_date: datetime,
        group_by: str = "day"
    ) -> Dict[str, Any]:
        """
        Get sentiment distribution and trends over time
        
        Args:
            start_date: Start date
            end_date: End date
            group_by: Grouping interval (day, week, month)
            
        Returns:
            Sentiment breakdown data
        """
        try:
            # Query Elasticsearch for sentiment data
            query = {
                "query": {
                    "range": {
                        "created_at": {
                            "gte": start_date.isoformat(),
                            "lte": end_date.isoformat()
                        }
                    }
                },
                "aggs": {
                    "sentiment_distribution": {
                        "terms": {
                            "field": "sentiment.label",
                            "size": 10
                        }
                    },
                    "sentiment_over_time": {
                        "date_histogram": {
                            "field": "created_at",
                            "calendar_interval": group_by,
                            "min_doc_count": 0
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
                    },
                    "avg_sentiment_score": {
                        "avg": {
                            "field": "sentiment.score"
                        }
                    }
                }
            }
            
            # Search both mentions and articles
            mentions_result = await es_client.search("mentions", query, size=0)
            articles_result = await es_client.search("articles", query, size=0)
            
            # Combine results
            combined_distribution = self._combine_sentiment_distributions(
                mentions_result.get("aggregations", {}),
                articles_result.get("aggregations", {})
            )
            
            return {
                "period": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat()
                },
                "distribution": combined_distribution["distribution"],
                "over_time": combined_distribution["over_time"],
                "average_score": combined_distribution["avg_score"],
                "total_analyzed": combined_distribution["total"]
            }
            
        except Exception as e:
            logger.error(f"Error getting sentiment breakdown: {str(e)}")
            raise
    
    async def get_risk_heatmap(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        Get risk distribution by category and severity
        
        Args:
            db: Database session
            start_date: Start date
            end_date: End date
            
        Returns:
            Risk heatmap data
        """
        try:
            # Query risks by category and severity
            query = select(
                Risk.category,
                Risk.severity,
                func.count(Risk.id).label("count"),
                func.avg(Risk.impact_score).label("avg_impact")
            ).where(
                and_(
                    Risk.created_at >= start_date,
                    Risk.created_at <= end_date
                )
            ).group_by(Risk.category, Risk.severity)
            
            result = await db.execute(query)
            rows = result.all()
            
            # Build heatmap structure
            heatmap = {}
            total_risks = 0
            
            for row in rows:
                category = row.category
                severity = row.severity.value if hasattr(row.severity, 'value') else row.severity
                count = row.count
                avg_impact = float(row.avg_impact) if row.avg_impact else 0.0
                
                if category not in heatmap:
                    heatmap[category] = {
                        "total": 0,
                        "by_severity": {}
                    }
                
                heatmap[category]["by_severity"][severity] = {
                    "count": count,
                    "avg_impact": round(avg_impact, 2)
                }
                heatmap[category]["total"] += count
                total_risks += count
            
            # Calculate percentages
            for category in heatmap:
                heatmap[category]["percentage"] = round(
                    (heatmap[category]["total"] / total_risks * 100) if total_risks > 0 else 0,
                    2
                )
            
            return {
                "period": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat()
                },
                "total_risks": total_risks,
                "heatmap": heatmap,
                "severity_summary": await self._get_severity_summary(db, start_date, end_date)
            }
            
        except Exception as e:
            logger.error(f"Error generating risk heatmap: {str(e)}")
            raise
    
    async def get_partner_rankings(
        self,
        db: AsyncSession,
        limit: int = 10,
        sort_by: str = "engagement"
    ) -> Dict[str, Any]:
        """
        Get top and bottom performing partners
        
        Args:
            db: Database session
            limit: Number of partners to return
            sort_by: Metric to sort by
            
        Returns:
            Partner rankings
        """
        try:
            # Get latest metrics for each partner
            subquery = select(
                PartnerMetric.partner_id,
                func.max(PartnerMetric.recorded_at).label("latest_date")
            ).group_by(PartnerMetric.partner_id).subquery()
            
            query = select(
                Partner,
                PartnerMetric
            ).join(
                PartnerMetric,
                Partner.id == PartnerMetric.partner_id
            ).join(
                subquery,
                and_(
                    PartnerMetric.partner_id == subquery.c.partner_id,
                    PartnerMetric.recorded_at == subquery.c.latest_date
                )
            )
            
            result = await db.execute(query)
            rows = result.all()
            
            # Calculate scores based on sort_by
            partner_scores = []
            for row in rows:
                partner = row[0]
                metric = row[1]
                
                if sort_by == "engagement":
                    score = metric.engagement_score
                elif sort_by == "sentiment":
                    score = metric.sentiment_score
                elif sort_by == "growth":
                    score = metric.growth_rate
                else:
                    score = metric.engagement_score
                
                partner_scores.append({
                    "partner": {
                        "id": str(partner.id),
                        "name": partner.name,
                        "industry": partner.industry,
                        "status": partner.status
                    },
                    "metrics": {
                        "engagement_score": metric.engagement_score,
                        "sentiment_score": metric.sentiment_score,
                        "growth_rate": metric.growth_rate,
                        "risk_level": metric.risk_level
                    },
                    "score": score
                })
            
            # Sort and get top/bottom
            sorted_partners = sorted(partner_scores, key=lambda x: x["score"], reverse=True)
            
            return {
                "sort_by": sort_by,
                "total_partners": len(sorted_partners),
                "top_performers": sorted_partners[:limit],
                "bottom_performers": sorted_partners[-limit:] if len(sorted_partners) > limit else [],
                "average_score": sum(p["score"] for p in sorted_partners) / len(sorted_partners) if sorted_partners else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting partner rankings: {str(e)}")
            raise
    
    async def get_investment_pipeline(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        Get investment opportunity funnel and pipeline analysis
        
        Args:
            db: Database session
            start_date: Start date
            end_date: End date
            
        Returns:
            Investment pipeline data
        """
        try:
            # Query investments by stage
            query = select(
                AIInvestment.investment_type,
                AIInvestment.confidence_score,
                func.count(AIInvestment.id).label("count"),
                func.avg(AIInvestment.estimated_value).label("avg_value")
            ).where(
                and_(
                    AIInvestment.created_at >= start_date,
                    AIInvestment.created_at <= end_date
                )
            ).group_by(AIInvestment.investment_type, AIInvestment.confidence_score)
            
            result = await db.execute(query)
            rows = result.all()
            
            # Build pipeline structure
            pipeline = {
                "high_confidence": {"count": 0, "total_value": 0, "opportunities": []},
                "medium_confidence": {"count": 0, "total_value": 0, "opportunities": []},
                "low_confidence": {"count": 0, "total_value": 0, "opportunities": []}
            }
            
            for row in rows:
                inv_type = row.investment_type.value if hasattr(row.investment_type, 'value') else row.investment_type
                confidence = row.confidence_score
                count = row.count
                avg_value = float(row.avg_value) if row.avg_value else 0.0
                
                # Categorize by confidence
                if confidence >= 0.7:
                    category = "high_confidence"
                elif confidence >= 0.4:
                    category = "medium_confidence"
                else:
                    category = "low_confidence"
                
                pipeline[category]["count"] += count
                pipeline[category]["total_value"] += avg_value * count
                pipeline[category]["opportunities"].append({
                    "type": inv_type,
                    "count": count,
                    "avg_value": round(avg_value, 2),
                    "confidence": round(confidence, 2)
                })
            
            # Calculate conversion rates
            total_opportunities = sum(p["count"] for p in pipeline.values())
            
            return {
                "period": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat()
                },
                "total_opportunities": total_opportunities,
                "pipeline": pipeline,
                "conversion_potential": {
                    "high": round((pipeline["high_confidence"]["count"] / total_opportunities * 100) if total_opportunities > 0 else 0, 2),
                    "medium": round((pipeline["medium_confidence"]["count"] / total_opportunities * 100) if total_opportunities > 0 else 0, 2),
                    "low": round((pipeline["low_confidence"]["count"] / total_opportunities * 100) if total_opportunities > 0 else 0, 2)
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting investment pipeline: {str(e)}")
            raise
    
    async def _get_period_metrics(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime,
        metric_type: str
    ) -> Dict[str, Any]:
        """Get metrics for a specific period"""
        metrics = {}
        
        # Risk metrics
        risk_query = select(func.count(Risk.id)).where(
            and_(
                Risk.created_at >= start_date,
                Risk.created_at <= end_date
            )
        )
        risk_result = await db.execute(risk_query)
        metrics["total_risks"] = risk_result.scalar() or 0
        
        # Partner metrics
        partner_query = select(func.count(Partner.id)).where(
            and_(
                Partner.created_at >= start_date,
                Partner.created_at <= end_date
            )
        )
        partner_result = await db.execute(partner_query)
        metrics["new_partners"] = partner_result.scalar() or 0
        
        # Investment metrics
        investment_query = select(func.count(AIInvestment.id)).where(
            and_(
                AIInvestment.created_at >= start_date,
                AIInvestment.created_at <= end_date
            )
        )
        investment_result = await db.execute(investment_query)
        metrics["investment_opportunities"] = investment_result.scalar() or 0
        
        return metrics
    
    def _calculate_change(
        self,
        current: Dict[str, Any],
        previous: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate percentage change between periods"""
        changes = {}
        
        for key in current:
            if key in previous:
                curr_val = current[key]
                prev_val = previous[key]
                
                if prev_val > 0:
                    change_pct = ((curr_val - prev_val) / prev_val) * 100
                else:
                    change_pct = 100.0 if curr_val > 0 else 0.0
                
                changes[key] = {
                    "absolute": curr_val - prev_val,
                    "percentage": round(change_pct, 2)
                }
        
        return changes
    
    async def _calculate_trends(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """Calculate trend indicators"""
        # This would include more sophisticated trend analysis
        # For now, return basic trend indicators
        return {
            "direction": "stable",
            "strength": 0.5,
            "volatility": 0.3
        }
    
    def _combine_sentiment_distributions(
        self,
        mentions_aggs: Dict[str, Any],
        articles_aggs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Combine sentiment distributions from multiple sources"""
        combined = {
            "distribution": {},
            "over_time": [],
            "avg_score": 0.0,
            "total": 0
        }
        
        # Combine distribution
        for aggs in [mentions_aggs, articles_aggs]:
            if "sentiment_distribution" in aggs:
                for bucket in aggs["sentiment_distribution"].get("buckets", []):
                    label = bucket["key"]
                    count = bucket["doc_count"]
                    
                    if label not in combined["distribution"]:
                        combined["distribution"][label] = 0
                    combined["distribution"][label] += count
                    combined["total"] += count
        
        return combined
    
    async def _get_severity_summary(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, int]:
        """Get summary of risks by severity"""
        query = select(
            Risk.severity,
            func.count(Risk.id).label("count")
        ).where(
            and_(
                Risk.created_at >= start_date,
                Risk.created_at <= end_date
            )
        ).group_by(Risk.severity)
        
        result = await db.execute(query)
        rows = result.all()
        
        summary = {}
        for row in rows:
            severity = row.severity.value if hasattr(row.severity, 'value') else row.severity
            summary[severity] = row.count
        
        return summary


# Singleton instance
analytics_service = AnalyticsService()