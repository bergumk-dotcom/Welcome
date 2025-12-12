"""
Celery tasks for alert evaluation and notification
"""

import logging
from typing import List
from celery import shared_task
from sqlalchemy import select
from app.db.session import async_session
from app.models.alert_rule import AlertRule, MetricType
from app.models.partner import Partner
from app.models.partner_metric import PartnerMetric
from app.models.risk import Risk
from app.models.ai_investment import AIInvestment
from app.models.user import User
from app.models.notification import NotificationType, NotificationSeverity
from app.services.notification import notification_service

logger = logging.getLogger(__name__)


@shared_task(name="evaluate_alert_rules")
def evaluate_alert_rules():
    """
    Evaluate all active alert rules and create notifications
    
    This task runs periodically (every 5 minutes) to check if any
    alert rules have been triggered based on current data.
    """
    import asyncio
    asyncio.run(_evaluate_alert_rules_async())


async def _evaluate_alert_rules_async():
    """Async implementation of alert rule evaluation"""
    try:
        async with async_session() as db:
            # Get all active alert rules
            result = await db.execute(
                select(AlertRule).where(AlertRule.is_active == True)
            )
            alert_rules = result.scalars().all()
            
            logger.info(f"Evaluating {len(alert_rules)} active alert rules")
            
            for rule in alert_rules:
                try:
                    await _evaluate_single_rule(db, rule)
                except Exception as e:
                    logger.error(f"Error evaluating rule {rule.name}: {str(e)}")
                    continue
            
            logger.info("Alert rule evaluation completed")
            
    except Exception as e:
        logger.error(f"Error in alert rule evaluation: {str(e)}")


async def _evaluate_single_rule(db, rule: AlertRule):
    """Evaluate a single alert rule"""
    
    if rule.metric_type == MetricType.PARTNER_ALIGNMENT:
        await _evaluate_partner_alignment(db, rule)
    elif rule.metric_type == MetricType.RISK_SEVERITY:
        await _evaluate_risk_severity(db, rule)
    elif rule.metric_type == MetricType.INVESTMENT_OPPORTUNITY:
        await _evaluate_investment_opportunity(db, rule)
    elif rule.metric_type == MetricType.KEYWORD_SENTIMENT:
        await _evaluate_keyword_sentiment(db, rule)
    elif rule.metric_type == MetricType.ENGAGEMENT_LEVEL:
        await _evaluate_engagement_level(db, rule)


async def _evaluate_partner_alignment(db, rule: AlertRule):
    """Evaluate partner alignment scores against threshold"""
    result = await db.execute(
        select(PartnerMetric)
        .join(Partner)
        .where(Partner.is_active == True)
        .order_by(PartnerMetric.recorded_at.desc())
    )
    metrics = result.scalars().all()
    
    # Group by partner and get latest metric
    partner_metrics = {}
    for metric in metrics:
        if metric.partner_id not in partner_metrics:
            partner_metrics[metric.partner_id] = metric
    
    # Check threshold
    for partner_id, metric in partner_metrics.items():
        if _check_condition(metric.alignment_score, rule.threshold, rule.condition):
            # Get all users to notify (in production, filter by role/permissions)
            users_result = await db.execute(select(User).where(User.is_active == True))
            users = users_result.scalars().all()
            
            for user in users:
                await notification_service.create_notification(
                    db=db,
                    user_id=user.id,
                    notification_type=NotificationType.PARTNER_UPDATE,
                    title=f"Partner Alignment Alert: {metric.partner.name}",
                    body=f"Partner alignment score ({metric.alignment_score:.2f}) has triggered alert rule '{rule.name}'",
                    severity=NotificationSeverity.WARNING
                )


async def _evaluate_risk_severity(db, rule: AlertRule):
    """Evaluate risk severity scores against threshold"""
    result = await db.execute(
        select(Risk)
        .where(Risk.status == "active")
        .order_by(Risk.created_at.desc())
    )
    risks = result.scalars().all()
    
    for risk in risks:
        if _check_condition(risk.severity_score, rule.threshold, rule.condition):
            # Get all users to notify
            users_result = await db.execute(select(User).where(User.is_active == True))
            users = users_result.scalars().all()
            
            for user in users:
                await notification_service.create_notification(
                    db=db,
                    user_id=user.id,
                    notification_type=NotificationType.RISK_ALERT,
                    title=f"High Risk Alert: {risk.title}",
                    body=f"Risk severity ({risk.severity_score:.2f}) has triggered alert rule '{rule.name}'. {risk.description}",
                    severity=NotificationSeverity.CRITICAL if risk.severity_score > 0.8 else NotificationSeverity.WARNING
                )


async def _evaluate_investment_opportunity(db, rule: AlertRule):
    """Evaluate investment opportunities against threshold"""
    result = await db.execute(
        select(AIInvestment)
        .where(AIInvestment.status == "identified")
        .order_by(AIInvestment.created_at.desc())
        .limit(10)
    )
    investments = result.scalars().all()
    
    for investment in investments:
        if _check_condition(investment.confidence_score, rule.threshold, rule.condition):
            # Get all users to notify
            users_result = await db.execute(select(User).where(User.is_active == True))
            users = users_result.scalars().all()
            
            for user in users:
                await notification_service.create_notification(
                    db=db,
                    user_id=user.id,
                    notification_type=NotificationType.INVESTMENT_OPPORTUNITY,
                    title=f"Investment Opportunity: {investment.company_name}",
                    body=f"AI confidence score ({investment.confidence_score:.2f}) has triggered alert rule '{rule.name}'. {investment.rationale}",
                    severity=NotificationSeverity.INFO
                )


async def _evaluate_keyword_sentiment(db, rule: AlertRule):
    """Evaluate keyword sentiment against threshold"""
    # TODO: Implement when sentiment data is available
    pass


async def _evaluate_engagement_level(db, rule: AlertRule):
    """Evaluate engagement levels against threshold"""
    # TODO: Implement when engagement data is available
    pass


def _check_condition(value: float, threshold: float, condition: str) -> bool:
    """Check if value meets condition against threshold"""
    if condition == "greater_than":
        return value > threshold
    elif condition == "less_than":
        return value < threshold
    elif condition == "equal_to":
        return abs(value - threshold) < 0.01
    elif condition == "greater_than_or_equal":
        return value >= threshold
    elif condition == "less_than_or_equal":
        return value <= threshold
    else:
        return False


@shared_task(name="cleanup_old_notifications")
def cleanup_old_notifications(days: int = 30):
    """
    Clean up old notifications
    
    Args:
        days: Delete notifications older than this many days
    """
    import asyncio
    asyncio.run(_cleanup_old_notifications_async(days))


async def _cleanup_old_notifications_async(days: int):
    """Async implementation of notification cleanup"""
    try:
        from app.crud.notification import notification as notification_crud
        
        async with async_session() as db:
            count = await notification_crud.delete_old_notifications(db, days=days)
            logger.info(f"Cleaned up {count} old notifications")
            
    except Exception as e:
        logger.error(f"Error cleaning up notifications: {str(e)}")