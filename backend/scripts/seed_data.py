"""
Seed data script for Phase Two core models

This script populates the database with sample data for testing purposes.
It is idempotent and can be run multiple times safely.
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, date, timedelta

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import async_session_maker
from app.models.monitored_keyword import MonitoredKeyword, KeywordCategory
from app.models.partner import Partner
from app.models.partner_metric import PartnerMetric, EngagementLevel
from app.models.ai_investment import AIInvestment, InvestmentType
from app.models.risk import Risk, RiskSeverity, RiskStatus
from app.models.alert_rule import AlertRule, MetricType
from sqlalchemy import select


async def seed_monitored_keywords(db: AsyncSession) -> None:
    """Seed monitored keywords"""
    print("Seeding monitored keywords...")
    
    keywords_data = [
        {
            "term": "artificial intelligence",
            "category": KeywordCategory.TECHNOLOGY,
            "is_active": True,
            "description": "General AI technology tracking"
        },
        {
            "term": "machine learning",
            "category": KeywordCategory.TECHNOLOGY,
            "is_active": True,
            "description": "ML developments and trends"
        },
        {
            "term": "AI regulation",
            "category": KeywordCategory.REGULATION,
            "is_active": True,
            "description": "AI regulatory developments"
        },
        {
            "term": "OpenAI",
            "category": KeywordCategory.COMPETITOR,
            "is_active": True,
            "description": "OpenAI company tracking"
        },
        {
            "term": "AI market trends",
            "category": KeywordCategory.MARKET,
            "is_active": True,
            "description": "Market analysis and trends"
        },
        {
            "term": "AI ethics",
            "category": KeywordCategory.SENTIMENT,
            "is_active": True,
            "description": "Ethical considerations in AI"
        },
    ]
    
    for kw_data in keywords_data:
        # Check if keyword already exists
        result = await db.execute(
            select(MonitoredKeyword).where(MonitoredKeyword.term == kw_data["term"])
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            keyword = MonitoredKeyword(**kw_data)
            db.add(keyword)
    
    await db.commit()
    print(f"✓ Seeded {len(keywords_data)} monitored keywords")


async def seed_partners(db: AsyncSession) -> None:
    """Seed partners"""
    print("Seeding partners...")
    
    partners_data = [
        {
            "name": "TechCorp Solutions",
            "alignment_score": 85.5,
            "last_audit": datetime.utcnow() - timedelta(days=30),
            "description": "Leading AI infrastructure provider",
            "contact_email": "contact@techcorp.example.com",
            "contact_name": "John Smith"
        },
        {
            "name": "DataFlow Systems",
            "alignment_score": 72.3,
            "last_audit": datetime.utcnow() - timedelta(days=45),
            "description": "Data pipeline and analytics platform",
            "contact_email": "info@dataflow.example.com",
            "contact_name": "Sarah Johnson"
        },
        {
            "name": "AI Innovations Inc",
            "alignment_score": 91.2,
            "last_audit": datetime.utcnow() - timedelta(days=15),
            "description": "Cutting-edge AI research and development",
            "contact_email": "partnerships@aiinnovations.example.com",
            "contact_name": "Michael Chen"
        },
        {
            "name": "CloudScale Partners",
            "alignment_score": 68.7,
            "last_audit": datetime.utcnow() - timedelta(days=60),
            "description": "Cloud infrastructure and scaling solutions",
            "contact_email": "hello@cloudscale.example.com",
            "contact_name": "Emily Rodriguez"
        },
    ]
    
    for partner_data in partners_data:
        # Check if partner already exists
        result = await db.execute(
            select(Partner).where(Partner.name == partner_data["name"])
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            partner = Partner(**partner_data)
            db.add(partner)
    
    await db.commit()
    print(f"✓ Seeded {len(partners_data)} partners")


async def seed_partner_metrics(db: AsyncSession) -> None:
    """Seed partner metrics"""
    print("Seeding partner metrics...")
    
    # Get all partners
    result = await db.execute(select(Partner))
    partners = list(result.scalars().all())
    
    if not partners:
        print("⚠ No partners found, skipping metrics")
        return
    
    metrics_count = 0
    for partner in partners:
        # Create metrics for the last 90 days
        for days_ago in range(0, 90, 15):
            metric_date = date.today() - timedelta(days=days_ago)
            
            # Check if metric already exists
            result = await db.execute(
                select(PartnerMetric).where(
                    PartnerMetric.partner_id == partner.id,
                    PartnerMetric.date == metric_date
                )
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                # Vary scores based on partner alignment
                base_score = partner.alignment_score
                variation = (days_ago % 20) - 10  # -10 to +10 variation
                
                metric = PartnerMetric(
                    partner_id=partner.id,
                    date=metric_date,
                    satisfaction_score=min(100, max(0, base_score + variation)),
                    engagement_level=EngagementLevel.HIGH if base_score > 80 else EngagementLevel.MEDIUM,
                    notes=f"Quarterly review for {partner.name}"
                )
                db.add(metric)
                metrics_count += 1
    
    await db.commit()
    print(f"✓ Seeded {metrics_count} partner metrics")


async def seed_ai_investments(db: AsyncSession) -> None:
    """Seed AI investments"""
    print("Seeding AI investments...")
    
    investments_data = [
        {
            "company_name": "NeuralTech AI",
            "investment_type": InvestmentType.EQUITY,
            "amount": 5000000.0,
            "date": date.today() - timedelta(days=30),
            "opportunity_score": 87.5,
            "description": "Series B funding for neural network optimization platform",
            "sector": "Deep Learning",
            "stage": "Series B",
            "source_url": "https://example.com/neuraltech"
        },
        {
            "company_name": "AutoML Solutions",
            "investment_type": InvestmentType.PARTNERSHIP,
            "amount": 2000000.0,
            "date": date.today() - timedelta(days=45),
            "opportunity_score": 72.3,
            "description": "Strategic partnership for automated ML pipeline",
            "sector": "MLOps",
            "stage": "Series A",
            "source_url": "https://example.com/automl"
        },
        {
            "company_name": "VisionAI Corp",
            "investment_type": InvestmentType.EQUITY,
            "amount": 10000000.0,
            "date": date.today() - timedelta(days=15),
            "opportunity_score": 92.1,
            "description": "Series C for computer vision platform",
            "sector": "Computer Vision",
            "stage": "Series C",
            "source_url": "https://example.com/visionai"
        },
        {
            "company_name": "LanguageModel Inc",
            "investment_type": InvestmentType.GRANT,
            "amount": 500000.0,
            "date": date.today() - timedelta(days=60),
            "opportunity_score": 68.9,
            "description": "Research grant for NLP advancement",
            "sector": "Natural Language Processing",
            "stage": "Seed",
            "source_url": "https://example.com/languagemodel"
        },
    ]
    
    for inv_data in investments_data:
        # Check if investment already exists
        result = await db.execute(
            select(AIInvestment).where(
                AIInvestment.company_name == inv_data["company_name"],
                AIInvestment.date == inv_data["date"]
            )
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            investment = AIInvestment(**inv_data)
            db.add(investment)
    
    await db.commit()
    print(f"✓ Seeded {len(investments_data)} AI investments")


async def seed_risks(db: AsyncSession) -> None:
    """Seed risks"""
    print("Seeding risks...")
    
    risks_data = [
        {
            "source_id": "RISK-2024-001",
            "severity": RiskSeverity.HIGH,
            "status": RiskStatus.OPEN,
            "description": "Potential data privacy violation in new AI model",
            "detected_at": datetime.utcnow() - timedelta(days=5),
            "category": "Compliance",
            "mitigation_plan": "Conduct thorough privacy impact assessment"
        },
        {
            "source_id": "RISK-2024-002",
            "severity": RiskSeverity.MEDIUM,
            "status": RiskStatus.INVESTIGATING,
            "description": "Model bias detected in demographic predictions",
            "detected_at": datetime.utcnow() - timedelta(days=10),
            "category": "Ethics",
            "mitigation_plan": "Retrain model with balanced dataset",
            "assigned_to": "AI Ethics Team"
        },
        {
            "source_id": "RISK-2024-003",
            "severity": RiskSeverity.CRITICAL,
            "status": RiskStatus.MITIGATING,
            "description": "Security vulnerability in API endpoint",
            "detected_at": datetime.utcnow() - timedelta(days=2),
            "category": "Security",
            "mitigation_plan": "Deploy security patch and conduct audit",
            "assigned_to": "Security Team"
        },
        {
            "source_id": "RISK-2024-004",
            "severity": RiskSeverity.LOW,
            "status": RiskStatus.RESOLVED,
            "description": "Minor performance degradation in inference",
            "detected_at": datetime.utcnow() - timedelta(days=20),
            "category": "Performance",
            "mitigation_plan": "Optimize model architecture",
            "resolved_at": datetime.utcnow() - timedelta(days=15),
            "assigned_to": "Engineering Team"
        },
    ]
    
    for risk_data in risks_data:
        # Check if risk already exists
        result = await db.execute(
            select(Risk).where(Risk.source_id == risk_data["source_id"])
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            risk = Risk(**risk_data)
            db.add(risk)
    
    await db.commit()
    print(f"✓ Seeded {len(risks_data)} risks")


async def seed_alert_rules(db: AsyncSession) -> None:
    """Seed alert rules"""
    print("Seeding alert rules...")
    
    rules_data = [
        {
            "name": "High Partner Alignment Alert",
            "metric_type": MetricType.PARTNER_ALIGNMENT,
            "threshold": 90.0,
            "is_active": True,
            "description": "Alert when partner alignment exceeds 90%",
            "notification_channels": "email,slack",
            "condition": "greater_than"
        },
        {
            "name": "Critical Risk Alert",
            "metric_type": MetricType.RISK_SEVERITY,
            "threshold": 3.0,
            "is_active": True,
            "description": "Alert on critical severity risks",
            "notification_channels": "email,sms,slack",
            "condition": "greater_than_or_equal"
        },
        {
            "name": "High Investment Opportunity",
            "metric_type": MetricType.INVESTMENT_OPPORTUNITY,
            "threshold": 85.0,
            "is_active": True,
            "description": "Alert on high-value investment opportunities",
            "notification_channels": "email",
            "condition": "greater_than"
        },
        {
            "name": "Low Engagement Warning",
            "metric_type": MetricType.ENGAGEMENT_LEVEL,
            "threshold": 1.0,
            "is_active": True,
            "description": "Alert when engagement drops to low",
            "notification_channels": "email,slack",
            "condition": "less_than_or_equal"
        },
    ]
    
    for rule_data in rules_data:
        # Check if rule already exists
        result = await db.execute(
            select(AlertRule).where(AlertRule.name == rule_data["name"])
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            rule = AlertRule(**rule_data)
            db.add(rule)
    
    await db.commit()
    print(f"✓ Seeded {len(rules_data)} alert rules")


async def main():
    """Main seed function"""
    print("\n" + "="*60)
    print("Starting Phase Two Database Seeding")
    print("="*60 + "\n")
    
    async with async_session_maker() as db:
        try:
            await seed_monitored_keywords(db)
            await seed_partners(db)
            await seed_partner_metrics(db)
            await seed_ai_investments(db)
            await seed_risks(db)
            await seed_alert_rules(db)
            
            print("\n" + "="*60)
            print("✓ Database seeding completed successfully!")
            print("="*60 + "\n")
            
        except Exception as e:
            print(f"\n✗ Error during seeding: {e}")
            await db.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(main())