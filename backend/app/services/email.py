"""
Email service for sending notifications
"""

import logging
from pathlib import Path
from typing import List, Dict, Any
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.core.config import settings

logger = logging.getLogger(__name__)

# Email configuration
conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
    USE_CREDENTIALS=settings.MAIL_USE_CREDENTIALS,
    VALIDATE_CERTS=settings.MAIL_VALIDATE_CERTS,
    MAIL_FROM_NAME=settings.MAIL_FROM_NAME
)

# Initialize Jinja2 environment for email templates
template_dir = Path(__file__).parent.parent / "templates" / "email"
jinja_env = Environment(
    loader=FileSystemLoader(str(template_dir)),
    autoescape=select_autoescape(['html', 'xml'])
)


class EmailService:
    """Service for sending emails"""
    
    def __init__(self):
        self.fm = FastMail(conf)
    
    async def send_email(
        self,
        recipients: List[str],
        subject: str,
        template_name: str,
        template_data: Dict[str, Any],
        plain_text: str = None
    ) -> bool:
        """
        Send an email using a template
        
        Args:
            recipients: List of recipient email addresses
            subject: Email subject
            template_name: Name of the Jinja2 template file
            template_data: Data to pass to the template
            plain_text: Optional plain text version
            
        Returns:
            True if email was sent successfully, False otherwise
        """
        try:
            # Render HTML template
            template = jinja_env.get_template(template_name)
            html_body = template.render(**template_data)
            
            # Create message
            message = MessageSchema(
                subject=subject,
                recipients=recipients,
                body=html_body,
                subtype=MessageType.html
            )
            
            # Send email asynchronously
            await self.fm.send_message(message)
            logger.info(f"Email sent successfully to {recipients}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {recipients}: {str(e)}")
            return False
    
    async def send_risk_alert(
        self,
        recipient: str,
        risk_title: str,
        risk_severity: str,
        risk_description: str,
        dashboard_url: str
    ) -> bool:
        """Send a risk alert notification email"""
        return await self.send_email(
            recipients=[recipient],
            subject=f"Risk Alert: {risk_title}",
            template_name="risk_alert.html",
            template_data={
                "risk_title": risk_title,
                "risk_severity": risk_severity,
                "risk_description": risk_description,
                "dashboard_url": dashboard_url,
                "unsubscribe_url": f"{dashboard_url}/settings"
            }
        )
    
    async def send_partner_update(
        self,
        recipient: str,
        partner_name: str,
        update_type: str,
        update_description: str,
        dashboard_url: str
    ) -> bool:
        """Send a partner update notification email"""
        return await self.send_email(
            recipients=[recipient],
            subject=f"Partner Update: {partner_name}",
            template_name="partner_update.html",
            template_data={
                "partner_name": partner_name,
                "update_type": update_type,
                "update_description": update_description,
                "dashboard_url": dashboard_url,
                "unsubscribe_url": f"{dashboard_url}/settings"
            }
        )
    
    async def send_investment_opportunity(
        self,
        recipient: str,
        opportunity_title: str,
        opportunity_description: str,
        confidence_score: float,
        dashboard_url: str
    ) -> bool:
        """Send an investment opportunity notification email"""
        return await self.send_email(
            recipients=[recipient],
            subject=f"Investment Opportunity: {opportunity_title}",
            template_name="investment_opportunity.html",
            template_data={
                "opportunity_title": opportunity_title,
                "opportunity_description": opportunity_description,
                "confidence_score": confidence_score,
                "dashboard_url": dashboard_url,
                "unsubscribe_url": f"{dashboard_url}/settings"
            }
        )
    
    async def send_system_alert(
        self,
        recipient: str,
        alert_title: str,
        alert_message: str,
        dashboard_url: str
    ) -> bool:
        """Send a system alert notification email"""
        return await self.send_email(
            recipients=[recipient],
            subject=f"System Alert: {alert_title}",
            template_name="system_alert.html",
            template_data={
                "alert_title": alert_title,
                "alert_message": alert_message,
                "dashboard_url": dashboard_url,
                "unsubscribe_url": f"{dashboard_url}/settings"
            }
        )


# Singleton instance
email_service = EmailService()