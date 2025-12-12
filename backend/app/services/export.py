"""
Export service for CSV, Excel, and JSON data exports
"""

import logging
import csv
import json
import io
from typing import Dict, Any, List, Optional, AsyncGenerator
from datetime import datetime
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.elasticsearch import es_client
from app.models.risk import Risk
from app.models.partner import Partner
from app.models.ai_investment import AIInvestment

logger = logging.getLogger(__name__)


class ExportService:
    """Service for exporting data in various formats"""
    
    async def export_mentions_csv(
        self,
        start_date: datetime,
        end_date: datetime,
        output_path: str,
        stream: bool = False
    ) -> str:
        """
        Export social mentions to CSV
        
        Args:
            start_date: Start date for export
            end_date: End date for export
            output_path: Path to save the export
            stream: Whether to stream large datasets
            
        Returns:
            Path to exported file
        """
        try:
            # Query Elasticsearch for mentions
            query = {
                "query": {
                    "range": {
                        "created_at": {
                            "gte": start_date.isoformat(),
                            "lte": end_date.isoformat()
                        }
                    }
                },
                "sort": [{"created_at": "desc"}]
            }
            
            # Get all mentions (paginated)
            all_mentions = []
            size = 1000
            from_ = 0
            
            while True:
                result = await es_client.search("mentions", query, size=size, from_=from_)
                hits = result.get("hits", {}).get("hits", [])
                
                if not hits:
                    break
                
                for hit in hits:
                    source = hit["_source"]
                    all_mentions.append({
                        "platform": source.get("platform", ""),
                        "username": source.get("username", ""),
                        "text": source.get("text", ""),
                        "created_at": source.get("created_at", ""),
                        "keyword": source.get("keyword", ""),
                        "url": source.get("url", ""),
                        "verified": source.get("verified", False),
                        "follower_count": source.get("follower_count", 0),
                        "sentiment_label": source.get("sentiment", {}).get("label", ""),
                        "sentiment_score": source.get("sentiment", {}).get("score", 0),
                        "risk_level": source.get("risk", {}).get("risk_level", ""),
                        "risk_score": source.get("risk", {}).get("risk_score", 0)
                    })
                
                from_ += size
                
                # Break if we've retrieved all documents
                if from_ >= result.get("hits", {}).get("total", {}).get("value", 0):
                    break
            
            # Write to CSV
            if all_mentions:
                df = pd.DataFrame(all_mentions)
                df.to_csv(output_path, index=False, encoding='utf-8')
                logger.info(f"Exported {len(all_mentions)} mentions to CSV: {output_path}")
            else:
                # Create empty CSV with headers
                df = pd.DataFrame(columns=[
                    "platform", "username", "text", "created_at", "keyword",
                    "url", "verified", "follower_count", "sentiment_label",
                    "sentiment_score", "risk_level", "risk_score"
                ])
                df.to_csv(output_path, index=False, encoding='utf-8')
                logger.info(f"No mentions found, created empty CSV: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting mentions to CSV: {str(e)}")
            raise
    
    async def export_risks_csv(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime,
        output_path: str
    ) -> str:
        """
        Export risks to CSV
        
        Args:
            db: Database session
            start_date: Start date for export
            end_date: End date for export
            output_path: Path to save the export
            
        Returns:
            Path to exported file
        """
        try:
            # Query risks
            query = select(Risk).where(
                Risk.created_at >= start_date,
                Risk.created_at <= end_date
            ).order_by(Risk.created_at.desc())
            
            result = await db.execute(query)
            risks = result.scalars().all()
            
            # Convert to list of dicts
            risk_data = []
            for risk in risks:
                risk_data.append({
                    "id": str(risk.id),
                    "title": risk.title,
                    "description": risk.description,
                    "category": risk.category,
                    "severity": risk.severity.value if hasattr(risk.severity, 'value') else risk.severity,
                    "status": risk.status.value if hasattr(risk.status, 'value') else risk.status,
                    "impact_score": risk.impact_score,
                    "likelihood_score": risk.likelihood_score,
                    "source": risk.source,
                    "source_url": risk.source_url,
                    "detected_at": risk.detected_at.isoformat() if risk.detected_at else "",
                    "created_at": risk.created_at.isoformat(),
                    "updated_at": risk.updated_at.isoformat()
                })
            
            # Write to CSV
            if risk_data:
                df = pd.DataFrame(risk_data)
                df.to_csv(output_path, index=False, encoding='utf-8')
                logger.info(f"Exported {len(risk_data)} risks to CSV: {output_path}")
            else:
                # Create empty CSV with headers
                df = pd.DataFrame(columns=[
                    "id", "title", "description", "category", "severity", "status",
                    "impact_score", "likelihood_score", "source", "source_url",
                    "detected_at", "created_at", "updated_at"
                ])
                df.to_csv(output_path, index=False, encoding='utf-8')
                logger.info(f"No risks found, created empty CSV: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting risks to CSV: {str(e)}")
            raise
    
    async def export_partners_excel(
        self,
        db: AsyncSession,
        output_path: str
    ) -> str:
        """
        Export partners to Excel with multiple sheets
        
        Args:
            db: Database session
            output_path: Path to save the export
            
        Returns:
            Path to exported file
        """
        try:
            # Query partners
            partner_query = select(Partner).order_by(Partner.name)
            partner_result = await db.execute(partner_query)
            partners = partner_result.scalars().all()
            
            # Convert partners to DataFrame
            partner_data = []
            for partner in partners:
                partner_data.append({
                    "id": str(partner.id),
                    "name": partner.name,
                    "industry": partner.industry,
                    "website": partner.website,
                    "description": partner.description,
                    "status": partner.status,
                    "relationship_strength": partner.relationship_strength,
                    "strategic_value": partner.strategic_value,
                    "created_at": partner.created_at.isoformat(),
                    "updated_at": partner.updated_at.isoformat()
                })
            
            # Create Excel writer
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Partners sheet
                if partner_data:
                    df_partners = pd.DataFrame(partner_data)
                    df_partners.to_excel(writer, sheet_name='Partners', index=False)
                else:
                    df_partners = pd.DataFrame(columns=[
                        "id", "name", "industry", "website", "description",
                        "status", "relationship_strength", "strategic_value",
                        "created_at", "updated_at"
                    ])
                    df_partners.to_excel(writer, sheet_name='Partners', index=False)
                
                # Summary sheet
                summary_data = {
                    "Metric": [
                        "Total Partners",
                        "Active Partners",
                        "Inactive Partners",
                        "Average Relationship Strength",
                        "Average Strategic Value"
                    ],
                    "Value": [
                        len(partners),
                        sum(1 for p in partners if p.status == "active"),
                        sum(1 for p in partners if p.status == "inactive"),
                        sum(p.relationship_strength for p in partners) / len(partners) if partners else 0,
                        sum(p.strategic_value for p in partners) / len(partners) if partners else 0
                    ]
                }
                df_summary = pd.DataFrame(summary_data)
                df_summary.to_excel(writer, sheet_name='Summary', index=False)
            
            logger.info(f"Exported {len(partner_data)} partners to Excel: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting partners to Excel: {str(e)}")
            raise
    
    async def export_investments_csv(
        self,
        db: AsyncSession,
        start_date: datetime,
        end_date: datetime,
        output_path: str
    ) -> str:
        """
        Export AI investments to CSV
        
        Args:
            db: Database session
            start_date: Start date for export
            end_date: End date for export
            output_path: Path to save the export
            
        Returns:
            Path to exported file
        """
        try:
            # Query investments
            query = select(AIInvestment).where(
                AIInvestment.created_at >= start_date,
                AIInvestment.created_at <= end_date
            ).order_by(AIInvestment.created_at.desc())
            
            result = await db.execute(query)
            investments = result.scalars().all()
            
            # Convert to list of dicts
            investment_data = []
            for inv in investments:
                investment_data.append({
                    "id": str(inv.id),
                    "company_name": inv.company_name,
                    "investment_type": inv.investment_type.value if hasattr(inv.investment_type, 'value') else inv.investment_type,
                    "description": inv.description,
                    "estimated_value": inv.estimated_value,
                    "confidence_score": inv.confidence_score,
                    "source": inv.source,
                    "source_url": inv.source_url,
                    "key_factors": json.dumps(inv.key_factors) if inv.key_factors else "",
                    "detected_at": inv.detected_at.isoformat() if inv.detected_at else "",
                    "created_at": inv.created_at.isoformat(),
                    "updated_at": inv.updated_at.isoformat()
                })
            
            # Write to CSV
            if investment_data:
                df = pd.DataFrame(investment_data)
                df.to_csv(output_path, index=False, encoding='utf-8')
                logger.info(f"Exported {len(investment_data)} investments to CSV: {output_path}")
            else:
                # Create empty CSV with headers
                df = pd.DataFrame(columns=[
                    "id", "company_name", "investment_type", "description",
                    "estimated_value", "confidence_score", "source", "source_url",
                    "key_factors", "detected_at", "created_at", "updated_at"
                ])
                df.to_csv(output_path, index=False, encoding='utf-8')
                logger.info(f"No investments found, created empty CSV: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting investments to CSV: {str(e)}")
            raise
    
    async def export_to_json(
        self,
        data: List[Dict[str, Any]],
        output_path: str
    ) -> str:
        """
        Export data to JSON format
        
        Args:
            data: Data to export
            output_path: Path to save the export
            
        Returns:
            Path to exported file
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.info(f"Exported {len(data)} records to JSON: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting to JSON: {str(e)}")
            raise
    
    async def stream_csv_export(
        self,
        data_generator: AsyncGenerator[Dict[str, Any], None],
        fieldnames: List[str]
    ) -> AsyncGenerator[str, None]:
        """
        Stream CSV export for large datasets
        
        Args:
            data_generator: Async generator yielding data rows
            fieldnames: CSV column names
            
        Yields:
            CSV chunks as strings
        """
        try:
            # Create in-memory buffer
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            
            # Write header
            writer.writeheader()
            yield output.getvalue()
            output.truncate(0)
            output.seek(0)
            
            # Write rows
            async for row in data_generator:
                writer.writerow(row)
                
                # Yield chunk every 100 rows
                if output.tell() > 10000:  # ~10KB chunks
                    yield output.getvalue()
                    output.truncate(0)
                    output.seek(0)
            
            # Yield remaining data
            if output.tell() > 0:
                yield output.getvalue()
                
        except Exception as e:
            logger.error(f"Error streaming CSV export: {str(e)}")
            raise
    
    def get_export_metadata(
        self,
        export_type: str,
        record_count: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get metadata for an export
        
        Args:
            export_type: Type of export
            record_count: Number of records exported
            start_date: Start date of export range
            end_date: End date of export range
            
        Returns:
            Export metadata
        """
        metadata = {
            "export_type": export_type,
            "record_count": record_count,
            "exported_at": datetime.utcnow().isoformat(),
            "format_version": "1.0"
        }
        
        if start_date:
            metadata["start_date"] = start_date.isoformat()
        if end_date:
            metadata["end_date"] = end_date.isoformat()
        
        return metadata


# Singleton instance
export_service = ExportService()