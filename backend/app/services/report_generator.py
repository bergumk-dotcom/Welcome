"""
Report generation service with PDF and chart support
"""

import logging
import io
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.analytics import analytics_service

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Service for generating PDF reports with charts"""
    
    def __init__(self):
        """Initialize report generator"""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#4a4a4a'),
            spaceAfter=20,
            alignment=TA_LEFT
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=12,
            spaceBefore=12
        ))
    
    async def generate_executive_summary(
        self,
        db: AsyncSession,
        parameters: Dict[str, Any],
        output_path: str
    ) -> str:
        """
        Generate executive summary report
        
        Args:
            db: Database session
            parameters: Report parameters
            output_path: Path to save the report
            
        Returns:
            Path to generated report
        """
        try:
            # Get data
            start_date = datetime.fromisoformat(parameters.get("start_date"))
            end_date = datetime.fromisoformat(parameters.get("end_date"))
            
            trends = await analytics_service.get_historical_trends(
                db, start_date, end_date
            )
            sentiment = await analytics_service.get_sentiment_breakdown(
                start_date, end_date
            )
            risks = await analytics_service.get_risk_heatmap(
                db, start_date, end_date
            )
            
            # Create PDF
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            
            # Title
            story.append(Paragraph("Executive Summary Report", self.styles['CustomTitle']))
            story.append(Paragraph(
                f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 0.3*inch))
            
            # Key Metrics Section
            story.append(Paragraph("Key Metrics", self.styles['SectionHeader']))
            metrics_data = [
                ['Metric', 'Current', 'MoM Change', 'YoY Change'],
                [
                    'Total Risks',
                    str(trends['current']['total_risks']),
                    f"{trends['comparisons']['month_over_month']['change'].get('total_risks', {}).get('percentage', 0)}%",
                    f"{trends['comparisons']['year_over_year']['change'].get('total_risks', {}).get('percentage', 0)}%"
                ],
                [
                    'New Partners',
                    str(trends['current']['new_partners']),
                    f"{trends['comparisons']['month_over_month']['change'].get('new_partners', {}).get('percentage', 0)}%",
                    f"{trends['comparisons']['year_over_year']['change'].get('new_partners', {}).get('percentage', 0)}%"
                ],
                [
                    'Investment Opportunities',
                    str(trends['current']['investment_opportunities']),
                    f"{trends['comparisons']['month_over_month']['change'].get('investment_opportunities', {}).get('percentage', 0)}%",
                    f"{trends['comparisons']['year_over_year']['change'].get('investment_opportunities', {}).get('percentage', 0)}%"
                ]
            ]
            
            metrics_table = Table(metrics_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
            metrics_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(metrics_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Sentiment Analysis Section
            story.append(Paragraph("Sentiment Analysis", self.styles['SectionHeader']))
            sentiment_chart_path = self._create_sentiment_chart(sentiment)
            if sentiment_chart_path:
                story.append(Image(sentiment_chart_path, width=5*inch, height=3*inch))
            story.append(Spacer(1, 0.3*inch))
            
            # Risk Overview Section
            story.append(Paragraph("Risk Overview", self.styles['SectionHeader']))
            story.append(Paragraph(
                f"Total Risks Identified: {risks['total_risks']}",
                self.styles['Normal']
            ))
            
            risk_data = [['Category', 'Count', 'Percentage']]
            for category, data in risks['heatmap'].items():
                risk_data.append([
                    category,
                    str(data['total']),
                    f"{data['percentage']}%"
                ])
            
            risk_table = Table(risk_data, colWidths=[3*inch, 2*inch, 2*inch])
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(risk_table)
            
            # Build PDF
            doc.build(story)
            logger.info(f"Generated executive summary report: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating executive summary: {str(e)}")
            raise
    
    async def generate_risk_analysis(
        self,
        db: AsyncSession,
        parameters: Dict[str, Any],
        output_path: str
    ) -> str:
        """Generate detailed risk analysis report"""
        try:
            start_date = datetime.fromisoformat(parameters.get("start_date"))
            end_date = datetime.fromisoformat(parameters.get("end_date"))
            
            risks = await analytics_service.get_risk_heatmap(db, start_date, end_date)
            
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            
            # Title
            story.append(Paragraph("Risk Analysis Report", self.styles['CustomTitle']))
            story.append(Paragraph(
                f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 0.3*inch))
            
            # Risk Heatmap
            story.append(Paragraph("Risk Distribution Heatmap", self.styles['SectionHeader']))
            heatmap_chart_path = self._create_risk_heatmap_chart(risks)
            if heatmap_chart_path:
                story.append(Image(heatmap_chart_path, width=6*inch, height=4*inch))
            story.append(Spacer(1, 0.3*inch))
            
            # Detailed breakdown by category
            story.append(Paragraph("Risk Breakdown by Category", self.styles['SectionHeader']))
            for category, data in risks['heatmap'].items():
                story.append(Paragraph(f"<b>{category}</b>", self.styles['Normal']))
                
                severity_data = [['Severity', 'Count', 'Avg Impact']]
                for severity, sev_data in data['by_severity'].items():
                    severity_data.append([
                        severity,
                        str(sev_data['count']),
                        str(sev_data['avg_impact'])
                    ])
                
                severity_table = Table(severity_data, colWidths=[2*inch, 2*inch, 2*inch])
                severity_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(severity_table)
                story.append(Spacer(1, 0.2*inch))
            
            doc.build(story)
            logger.info(f"Generated risk analysis report: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating risk analysis: {str(e)}")
            raise
    
    async def generate_partner_performance(
        self,
        db: AsyncSession,
        parameters: Dict[str, Any],
        output_path: str
    ) -> str:
        """Generate partner performance report"""
        try:
            rankings = await analytics_service.get_partner_rankings(
                db,
                limit=parameters.get("limit", 10),
                sort_by=parameters.get("sort_by", "engagement")
            )
            
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            
            # Title
            story.append(Paragraph("Partner Performance Report", self.styles['CustomTitle']))
            story.append(Spacer(1, 0.3*inch))
            
            # Top Performers
            story.append(Paragraph("Top Performing Partners", self.styles['SectionHeader']))
            top_data = [['Rank', 'Partner', 'Industry', 'Score']]
            for i, partner in enumerate(rankings['top_performers'], 1):
                top_data.append([
                    str(i),
                    partner['partner']['name'],
                    partner['partner']['industry'],
                    f"{partner['score']:.2f}"
                ])
            
            top_table = Table(top_data, colWidths=[0.75*inch, 2.5*inch, 2*inch, 1.5*inch])
            top_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(top_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Bottom Performers
            if rankings['bottom_performers']:
                story.append(Paragraph("Partners Needing Attention", self.styles['SectionHeader']))
                bottom_data = [['Rank', 'Partner', 'Industry', 'Score']]
                for i, partner in enumerate(rankings['bottom_performers'], 1):
                    bottom_data.append([
                        str(i),
                        partner['partner']['name'],
                        partner['partner']['industry'],
                        f"{partner['score']:.2f}"
                    ])
                
                bottom_table = Table(bottom_data, colWidths=[0.75*inch, 2.5*inch, 2*inch, 1.5*inch])
                bottom_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c0392b')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(bottom_table)
            
            doc.build(story)
            logger.info(f"Generated partner performance report: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating partner performance report: {str(e)}")
            raise
    
    async def generate_investment_opportunities(
        self,
        db: AsyncSession,
        parameters: Dict[str, Any],
        output_path: str
    ) -> str:
        """Generate investment opportunities report"""
        try:
            start_date = datetime.fromisoformat(parameters.get("start_date"))
            end_date = datetime.fromisoformat(parameters.get("end_date"))
            
            pipeline = await analytics_service.get_investment_pipeline(
                db, start_date, end_date
            )
            
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            
            # Title
            story.append(Paragraph("Investment Opportunities Report", self.styles['CustomTitle']))
            story.append(Paragraph(
                f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 0.3*inch))
            
            # Pipeline Overview
            story.append(Paragraph("Investment Pipeline Overview", self.styles['SectionHeader']))
            story.append(Paragraph(
                f"Total Opportunities: {pipeline['total_opportunities']}",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 0.2*inch))
            
            # Pipeline chart
            pipeline_chart_path = self._create_pipeline_chart(pipeline)
            if pipeline_chart_path:
                story.append(Image(pipeline_chart_path, width=5*inch, height=3*inch))
            story.append(Spacer(1, 0.3*inch))
            
            # High Confidence Opportunities
            story.append(Paragraph("High Confidence Opportunities", self.styles['SectionHeader']))
            high_conf = pipeline['pipeline']['high_confidence']
            story.append(Paragraph(
                f"Count: {high_conf['count']} | Total Value: ${high_conf['total_value']:,.2f}",
                self.styles['Normal']
            ))
            
            if high_conf['opportunities']:
                opp_data = [['Type', 'Count', 'Avg Value', 'Confidence']]
                for opp in high_conf['opportunities']:
                    opp_data.append([
                        opp['type'],
                        str(opp['count']),
                        f"${opp['avg_value']:,.2f}",
                        f"{opp['confidence']:.0%}"
                    ])
                
                opp_table = Table(opp_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
                opp_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(opp_table)
            
            doc.build(story)
            logger.info(f"Generated investment opportunities report: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating investment opportunities report: {str(e)}")
            raise
    
    def _create_sentiment_chart(self, sentiment_data: Dict[str, Any]) -> Optional[str]:
        """Create sentiment distribution pie chart"""
        try:
            distribution = sentiment_data.get('distribution', {})
            if not distribution:
                return None
            
            labels = list(distribution.keys())
            sizes = list(distribution.values())
            colors_map = {
                'POSITIVE': '#27ae60',
                'NEUTRAL': '#95a5a6',
                'NEGATIVE': '#e74c3c'
            }
            chart_colors = [colors_map.get(label, '#3498db') for label in labels]
            
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.pie(sizes, labels=labels, colors=chart_colors, autopct='%1.1f%%', startangle=90)
            ax.axis('equal')
            plt.title('Sentiment Distribution')
            
            output_path = '/tmp/sentiment_chart.png'
            plt.savefig(output_path, bbox_inches='tight', dpi=100)
            plt.close()
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error creating sentiment chart: {str(e)}")
            return None
    
    def _create_risk_heatmap_chart(self, risk_data: Dict[str, Any]) -> Optional[str]:
        """Create risk heatmap visualization"""
        try:
            heatmap = risk_data.get('heatmap', {})
            if not heatmap:
                return None
            
            categories = list(heatmap.keys())
            counts = [data['total'] for data in heatmap.values()]
            
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.barh(categories, counts, color='#e74c3c')
            ax.set_xlabel('Number of Risks')
            ax.set_title('Risk Distribution by Category')
            ax.grid(axis='x', alpha=0.3)
            
            output_path = '/tmp/risk_heatmap.png'
            plt.savefig(output_path, bbox_inches='tight', dpi=100)
            plt.close()
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error creating risk heatmap: {str(e)}")
            return None
    
    def _create_pipeline_chart(self, pipeline_data: Dict[str, Any]) -> Optional[str]:
        """Create investment pipeline funnel chart"""
        try:
            pipeline = pipeline_data.get('pipeline', {})
            
            stages = ['High Confidence', 'Medium Confidence', 'Low Confidence']
            counts = [
                pipeline['high_confidence']['count'],
                pipeline['medium_confidence']['count'],
                pipeline['low_confidence']['count']
            ]
            colors_list = ['#27ae60', '#f39c12', '#e74c3c']
            
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.bar(stages, counts, color=colors_list)
            ax.set_ylabel('Number of Opportunities')
            ax.set_title('Investment Pipeline')
            ax.grid(axis='y', alpha=0.3)
            
            output_path = '/tmp/pipeline_chart.png'
            plt.savefig(output_path, bbox_inches='tight', dpi=100)
            plt.close()
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error creating pipeline chart: {str(e)}")
            return None


# Singleton instance
report_generator = ReportGenerator()