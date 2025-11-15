"""
Algorzen Pulse - Report Generator Module
Author: Rishi Singh | Algorzen Research Division © 2025

Generates professional PDF and HTML reports with trend visualizations,
AI summaries, and executive branding.
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)


class ReportGenerator:
    """
    Generates professional reports with visualizations and AI summaries.
    
    Creates both PDF and HTML versions with consistent branding and styling.
    """
    
    def __init__(self, output_dir: str = "reports"):
        """
        Initialize the report generator.
        
        Args:
            output_dir: Directory to save reports (default: "reports")
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.temp_charts_dir = self.output_dir / "temp_charts"
        self.temp_charts_dir.mkdir(parents=True, exist_ok=True)
        
        self.branding = {
            'company': 'Algorzen Research Division',
            'author': 'Rishi Singh',
            'year': '2025',
            'project': 'Algorzen Pulse',
            'tagline': 'The heartbeat of your data.'
        }
    
    def generate_report(
        self,
        df: pd.DataFrame,
        trends: Dict,
        insights: List[Dict],
        summary_stats: Dict,
        executive_summary: str,
        report_id: str = None,
        use_openai: bool = False
    ) -> Dict[str, str]:
        """
        Generate complete report package (PDF + HTML + metadata).
        
        Args:
            df: Original data DataFrame
            trends: Trend analysis results
            insights: List of insights
            summary_stats: Summary statistics
            executive_summary: AI-generated or fallback summary
            report_id: Custom report ID (default: auto-generated)
            use_openai: Whether OpenAI was used
            
        Returns:
            Dictionary with paths to generated files
        """
        print("📄 Generating comprehensive report...")
        
        # Generate report ID if not provided
        if report_id is None:
            report_id = f"PULSE-{datetime.now().strftime('%Y-Q%q-%m%d-%H%M')}"
        
        # Create visualizations
        chart_paths = self._generate_charts(df, trends)
        
        # Generate PDF report
        pdf_path = self._generate_pdf_report(
            df, trends, insights, summary_stats, executive_summary,
            chart_paths, report_id
        )
        
        # Generate HTML report
        html_path = self._generate_html_report(
            df, trends, insights, summary_stats, executive_summary,
            chart_paths, report_id
        )
        
        # Generate metadata
        metadata_path = self._generate_metadata(
            report_id, pdf_path, html_path, use_openai
        )
        
        # Cleanup temporary charts
        self._cleanup_temp_charts()
        
        print(f"✅ Report generation complete!")
        print(f"   PDF: {pdf_path}")
        print(f"   HTML: {html_path}")
        print(f"   Metadata: {metadata_path}")
        
        return {
            'pdf': str(pdf_path),
            'html': str(html_path),
            'metadata': str(metadata_path),
            'report_id': report_id
        }
    
    def _generate_charts(self, df: pd.DataFrame, trends: Dict) -> Dict[str, str]:
        """
        Generate all visualization charts.
        
        Args:
            df: DataFrame with time-series data
            trends: Trend analysis results
            
        Returns:
            Dictionary mapping chart names to file paths
        """
        print("📊 Creating visualizations...")
        
        chart_paths = {}
        
        # 1. Time series plot for all metrics
        chart_paths['timeseries'] = self._create_timeseries_chart(df)
        
        # 2. Trend strength comparison
        chart_paths['trend_strength'] = self._create_trend_strength_chart(trends)
        
        # 3. Direction overview
        chart_paths['direction_overview'] = self._create_direction_chart(trends)
        
        print(f"   Created {len(chart_paths)} visualizations")
        
        return chart_paths
    
    def _create_timeseries_chart(self, df: pd.DataFrame) -> str:
        """Create time-series line chart for all metrics."""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        metrics = [col for col in df.columns if col != 'timestamp']
        
        for metric in metrics:
            ax.plot(df['timestamp'], df[metric], label=metric.capitalize(), linewidth=2)
        
        ax.set_xlabel('Time', fontsize=12, fontweight='bold')
        ax.set_ylabel('Value', fontsize=12, fontweight='bold')
        ax.set_title('Real-Time Metric Trends', fontsize=14, fontweight='bold')
        ax.legend(loc='best', framealpha=0.9)
        ax.grid(True, alpha=0.3)
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        path = self.temp_charts_dir / 'timeseries.png'
        plt.savefig(path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return str(path)
    
    def _create_trend_strength_chart(self, trends: Dict) -> str:
        """Create bar chart showing trend strength for each metric."""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        metrics = list(trends.keys())
        strengths = [trends[m]['strength'] for m in metrics]
        
        # Color based on positive/negative
        colors_list = ['#2ecc71' if s > 0 else '#e74c3c' for s in strengths]
        
        bars = ax.barh(metrics, strengths, color=colors_list, alpha=0.8)
        
        ax.set_xlabel('Trend Strength (%)', fontsize=12, fontweight='bold')
        ax.set_title('Trend Strength by Metric', fontsize=14, fontweight='bold')
        ax.axvline(x=0, color='black', linewidth=1, linestyle='--', alpha=0.5)
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for idx, (bar, strength) in enumerate(zip(bars, strengths)):
            ax.text(
                strength + (1 if strength > 0 else -1),
                idx,
                f'{strength:.1f}%',
                va='center',
                ha='left' if strength > 0 else 'right',
                fontweight='bold'
            )
        
        plt.tight_layout()
        
        path = self.temp_charts_dir / 'trend_strength.png'
        plt.savefig(path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return str(path)
    
    def _create_direction_chart(self, trends: Dict) -> str:
        """Create pie chart showing direction distribution."""
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # Count directions
        directions = [trends[m]['direction'] for m in trends.keys()]
        direction_counts = {
            '↑ increasing': directions.count('↑ increasing'),
            '↓ declining': directions.count('↓ declining'),
            '⚖️ stable': directions.count('⚖️ stable')
        }
        
        # Filter out zero counts
        direction_counts = {k: v for k, v in direction_counts.items() if v > 0}
        
        labels = list(direction_counts.keys())
        sizes = list(direction_counts.values())
        colors_map = ['#2ecc71', '#e74c3c', '#95a5a6']
        
        ax.pie(
            sizes,
            labels=labels,
            autopct='%1.1f%%',
            colors=colors_map,
            startangle=90,
            textprops={'fontsize': 12, 'fontweight': 'bold'}
        )
        
        ax.set_title('Metric Direction Distribution', fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        path = self.temp_charts_dir / 'direction_overview.png'
        plt.savefig(path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return str(path)
    
    def _generate_pdf_report(
        self,
        df: pd.DataFrame,
        trends: Dict,
        insights: List[Dict],
        summary_stats: Dict,
        executive_summary: str,
        chart_paths: Dict,
        report_id: str
    ) -> Path:
        """Generate PDF report using ReportLab."""
        timestamp = datetime.now().strftime('%Y%m%d')
        filename = f"Pulse_Report_{timestamp}.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=1*inch
        )
        
        # Build content
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#7f8c8d'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Oblique'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        
        # Title page
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("ALGORZEN PULSE", title_style))
        story.append(Paragraph("Real-Time Trend & Data Monitoring Report", subtitle_style))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.3*inch))
        
        # Report metadata
        metadata_data = [
            ['Report ID:', report_id],
            ['Generated:', datetime.now().strftime('%B %d, %Y at %I:%M %p')],
            ['Data Period:', f"{df['timestamp'].min().strftime('%Y-%m-%d')} to {df['timestamp'].max().strftime('%Y-%m-%d')}"],
            ['Total Data Points:', f"{len(df):,}"]
        ]
        
        metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
        metadata_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#7f8c8d')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(metadata_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#bdc3c7')))
        story.append(Spacer(1, 0.2*inch))
        
        # Format summary text
        summary_paragraphs = executive_summary.split('\n')
        for para in summary_paragraphs:
            if para.strip():
                # Check if it's a heading (starts with **)
                if para.strip().startswith('**'):
                    para_clean = para.replace('**', '')
                    story.append(Paragraph(para_clean, heading_style))
                else:
                    story.append(Paragraph(para, styles['Normal']))
                    story.append(Spacer(1, 0.1*inch))
        
        story.append(PageBreak())
        
        # Key Metrics Overview
        story.append(Paragraph("Key Metrics Overview", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#bdc3c7')))
        story.append(Spacer(1, 0.2*inch))
        
        # Summary statistics
        stats_data = [
            ['Total Metrics Analyzed', str(summary_stats['total_metrics'])],
            ['Metrics Increasing', f"{summary_stats['metrics_increasing']} (↑)"],
            ['Metrics Declining', f"{summary_stats['metrics_declining']} (↓)"],
            ['Metrics Stable', f"{summary_stats['metrics_stable']} (⚖️)"],
            ['Avg Trend Strength', f"{summary_stats['average_trend_strength']:.2f}%"],
            ['High Priority Alerts', str(summary_stats['high_priority_insights'])]
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#ecf0f1')),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Add charts
        if 'timeseries' in chart_paths:
            story.append(Image(chart_paths['timeseries'], width=6.5*inch, height=4*inch))
            story.append(Spacer(1, 0.2*inch))
        
        story.append(PageBreak())
        
        # Trend Analysis Details
        story.append(Paragraph("Detailed Trend Analysis", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#bdc3c7')))
        story.append(Spacer(1, 0.2*inch))
        
        if 'trend_strength' in chart_paths:
            story.append(Image(chart_paths['trend_strength'], width=6*inch, height=3.5*inch))
            story.append(Spacer(1, 0.2*inch))
        
        if 'direction_overview' in chart_paths:
            story.append(Image(chart_paths['direction_overview'], width=5*inch, height=5*inch))
            story.append(Spacer(1, 0.2*inch))
        
        story.append(PageBreak())
        
        # Top Insights
        story.append(Paragraph("Priority Insights", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#bdc3c7')))
        story.append(Spacer(1, 0.2*inch))
        
        for idx, insight in enumerate(insights[:5], 1):
            priority_color = {
                'high': '#e74c3c',
                'medium': '#f39c12',
                'low': '#3498db'
            }.get(insight['priority'], '#95a5a6')
            
            insight_text = f"<font color='{priority_color}'><b>[{insight['priority'].upper()}]</b></font> {insight['message']}"
            story.append(Paragraph(f"{idx}. {insight_text}", styles['Normal']))
            story.append(Spacer(1, 0.15*inch))
        
        # Footer branding
        story.append(Spacer(1, 1*inch))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#bdc3c7')))
        
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#95a5a6'),
            alignment=TA_CENTER,
            fontName='Helvetica-Oblique'
        )
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(
            f"{self.branding['company']} © {self.branding['year']} — Author: {self.branding['author']}",
            footer_style
        ))
        story.append(Paragraph(self.branding['tagline'], footer_style))
        
        # Build PDF
        doc.build(story)
        
        print(f"   ✅ PDF report created: {filename}")
        
        return filepath
    
    def _generate_html_report(
        self,
        df: pd.DataFrame,
        trends: Dict,
        insights: List[Dict],
        summary_stats: Dict,
        executive_summary: str,
        chart_paths: Dict,
        report_id: str
    ) -> Path:
        """Generate HTML report."""
        timestamp = datetime.now().strftime('%Y%m%d')
        filename = f"Pulse_Report_{timestamp}.html"
        filepath = self.output_dir / filename
        
        # Convert chart paths to data URIs or relative paths
        # For simplicity, we'll use relative paths
        
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Algorzen Pulse Report - {report_id}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #2c3e50;
            background: #f8f9fa;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-radius: 8px;
        }}
        
        header {{
            text-align: center;
            padding-bottom: 30px;
            border-bottom: 3px solid #3498db;
            margin-bottom: 40px;
        }}
        
        h1 {{
            font-size: 2.5em;
            color: #2c3e50;
            margin-bottom: 10px;
        }}
        
        .subtitle {{
            font-size: 1.2em;
            color: #7f8c8d;
            font-style: italic;
        }}
        
        .tagline {{
            font-size: 0.9em;
            color: #95a5a6;
            margin-top: 10px;
        }}
        
        h2 {{
            font-size: 1.8em;
            color: #34495e;
            margin: 30px 0 15px 0;
            padding-bottom: 10px;
            border-bottom: 2px solid #bdc3c7;
        }}
        
        .metadata {{
            background: #ecf0f1;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        
        .metadata-item {{
            margin: 8px 0;
        }}
        
        .metadata-label {{
            font-weight: bold;
            color: #7f8c8d;
            display: inline-block;
            width: 150px;
        }}
        
        .summary {{
            background: #fff;
            padding: 25px;
            border-left: 4px solid #3498db;
            margin: 20px 0;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        
        .stat-card {{
            background: #ecf0f1;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
        }}
        
        .stat-value {{
            font-size: 2em;
            font-weight: bold;
            color: #3498db;
        }}
        
        .stat-label {{
            color: #7f8c8d;
            margin-top: 5px;
        }}
        
        .insights {{
            margin: 20px 0;
        }}
        
        .insight-item {{
            background: #fff;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #95a5a6;
            border-radius: 3px;
        }}
        
        .insight-high {{
            border-left-color: #e74c3c;
        }}
        
        .insight-medium {{
            border-left-color: #f39c12;
        }}
        
        .insight-low {{
            border-left-color: #3498db;
        }}
        
        .priority-badge {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 3px;
            font-size: 0.8em;
            font-weight: bold;
            margin-right: 10px;
        }}
        
        .priority-high {{
            background: #e74c3c;
            color: white;
        }}
        
        .priority-medium {{
            background: #f39c12;
            color: white;
        }}
        
        .priority-low {{
            background: #3498db;
            color: white;
        }}
        
        .chart {{
            margin: 30px 0;
            text-align: center;
        }}
        
        .chart img {{
            max-width: 100%;
            height: auto;
            border-radius: 5px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        footer {{
            text-align: center;
            margin-top: 50px;
            padding-top: 20px;
            border-top: 2px solid #bdc3c7;
            color: #95a5a6;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>ALGORZEN PULSE</h1>
            <p class="subtitle">Real-Time Trend & Data Monitoring Report</p>
            <p class="tagline">{self.branding['tagline']}</p>
        </header>
        
        <div class="metadata">
            <div class="metadata-item">
                <span class="metadata-label">Report ID:</span>
                <span>{report_id}</span>
            </div>
            <div class="metadata-item">
                <span class="metadata-label">Generated:</span>
                <span>{datetime.now().strftime('%B %d, %Y at %I:%M %p')}</span>
            </div>
            <div class="metadata-item">
                <span class="metadata-label">Data Period:</span>
                <span>{df['timestamp'].min().strftime('%Y-%m-%d')} to {df['timestamp'].max().strftime('%Y-%m-%d')}</span>
            </div>
            <div class="metadata-item">
                <span class="metadata-label">Total Data Points:</span>
                <span>{len(df):,}</span>
            </div>
        </div>
        
        <h2>Executive Summary</h2>
        <div class="summary">
            {'<br><br>'.join(executive_summary.split('\\n'))}
        </div>
        
        <h2>Key Metrics Overview</h2>
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{summary_stats['total_metrics']}</div>
                <div class="stat-label">Total Metrics</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #2ecc71;">{summary_stats['metrics_increasing']} ↑</div>
                <div class="stat-label">Increasing</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #e74c3c;">{summary_stats['metrics_declining']} ↓</div>
                <div class="stat-label">Declining</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #95a5a6;">{summary_stats['metrics_stable']} ⚖️</div>
                <div class="stat-label">Stable</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{summary_stats['average_trend_strength']:.1f}%</div>
                <div class="stat-label">Avg Trend Strength</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #e74c3c;">{summary_stats['high_priority_insights']}</div>
                <div class="stat-label">High Priority Alerts</div>
            </div>
        </div>
        
        <h2>Trend Visualizations</h2>
        <div class="chart">
            <img src="temp_charts/timeseries.png" alt="Time Series Chart">
        </div>
        <div class="chart">
            <img src="temp_charts/trend_strength.png" alt="Trend Strength Chart">
        </div>
        <div class="chart">
            <img src="temp_charts/direction_overview.png" alt="Direction Overview">
        </div>
        
        <h2>Priority Insights</h2>
        <div class="insights">
"""
        
        # Add insights
        for idx, insight in enumerate(insights[:5], 1):
            priority_class = f"insight-{insight['priority']}"
            badge_class = f"priority-{insight['priority']}"
            
            html_content += f"""
            <div class="insight-item {priority_class}">
                <span class="priority-badge {badge_class}">{insight['priority'].upper()}</span>
                {insight['message']}
            </div>
"""
        
        html_content += f"""
        </div>
        
        <footer>
            <p><strong>{self.branding['company']} © {self.branding['year']}</strong></p>
            <p>Author: {self.branding['author']}</p>
        </footer>
    </div>
</body>
</html>
"""
        
        # Write HTML file
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        print(f"   ✅ HTML report created: {filename}")
        
        return filepath
    
    def _generate_metadata(
        self,
        report_id: str,
        pdf_path: Path,
        html_path: Path,
        use_openai: bool
    ) -> Path:
        """Generate metadata JSON file."""
        metadata = {
            "project": self.branding['project'],
            "report_id": report_id,
            "generated_by": self.branding['author'],
            "created_at": datetime.now().isoformat(),
            "tone": "Executive Business",
            "openai_used": use_openai,
            "company": self.branding['company'],
            "year": self.branding['year'],
            "files": {
                "pdf": pdf_path.name,
                "html": html_path.name
            }
        }
        
        metadata_path = self.output_dir / "report_metadata.json"
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"   ✅ Metadata created: report_metadata.json")
        
        return metadata_path
    
    def _cleanup_temp_charts(self):
        """Clean up temporary chart files."""
        # Keep the temp charts for HTML report reference
        # Optionally, can be removed if charts are embedded as base64
        pass


# Example usage
if __name__ == "__main__":
    from data_stream import DataStream
    from trend_analyzer import TrendAnalyzer
    from ai_summary import AISummaryEngine
    
    # Generate sample data
    stream = DataStream()
    df = stream.generate_live_feed(
        output_path='data/sample_live_feed.csv',
        num_days=30,
        metrics=['sales', 'engagement', 'conversions']
    )
    
    # Analyze trends
    analyzer = TrendAnalyzer(df)
    trends = analyzer.analyze_all_metrics()
    insights = analyzer.get_top_insights()
    summary_stats = analyzer.get_summary_stats()
    
    # Generate AI summary
    ai_engine = AISummaryEngine(use_openai=False)
    executive_summary = ai_engine.generate_executive_summary(trends, insights, summary_stats)
    
    # Generate report
    report_gen = ReportGenerator()
    report_files = report_gen.generate_report(
        df, trends, insights, summary_stats, executive_summary,
        report_id="PULSE-TEST-001",
        use_openai=False
    )
    
    print("\n✅ Test report generation complete!")
    print(f"   Check: {report_files['pdf']}")
