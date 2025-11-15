"""
Algorzen Pulse - AI Summary Module
Author: Rishi Singh | Algorzen Research Division © 2025

Generates executive-style narrative summaries using GPT-4 or rule-based fallback.
Transforms technical trend data into actionable business insights.
"""

import os
from typing import Dict, List
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AISummaryEngine:
    """
    Generates executive summaries from trend analysis data.
    
    Uses OpenAI GPT-4 when available, with intelligent fallback to
    rule-based summary generation when API key is not configured.
    """
    
    def __init__(self, use_openai: bool = True):
        """
        Initialize the AI summary engine.
        
        Args:
            use_openai: Whether to attempt using OpenAI API (default: True)
        """
        self.use_openai = use_openai
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.openai_available = False
        
        # Try to import and configure OpenAI
        if self.use_openai and self.api_key and self.api_key != 'your_openai_api_key_here':
            try:
                import openai
                self.openai = openai
                self.openai.api_key = self.api_key
                self.openai_available = True
                print("✅ OpenAI API configured successfully")
            except ImportError:
                print("⚠️  OpenAI package not installed - using fallback summary")
            except Exception as e:
                print(f"⚠️  OpenAI configuration failed: {e} - using fallback summary")
        else:
            print("ℹ️  OpenAI not configured - using rule-based summary")
    
    def generate_executive_summary(
        self,
        trends: Dict,
        insights: List[Dict],
        summary_stats: Dict
    ) -> str:
        """
        Generate an executive summary from trend analysis.
        
        Args:
            trends: Dictionary of trend analysis results per metric
            insights: List of prioritized insights
            summary_stats: Overall statistics
            
        Returns:
            Executive summary text (markdown formatted)
        """
        if self.openai_available:
            try:
                return self._generate_openai_summary(trends, insights, summary_stats)
            except Exception as e:
                print(f"⚠️  OpenAI generation failed: {e} - using fallback")
                return self._generate_fallback_summary(trends, insights, summary_stats)
        else:
            return self._generate_fallback_summary(trends, insights, summary_stats)
    
    def _generate_openai_summary(
        self,
        trends: Dict,
        insights: List[Dict],
        summary_stats: Dict
    ) -> str:
        """
        Generate summary using GPT-4.
        
        Args:
            trends: Trend analysis results
            insights: Prioritized insights
            summary_stats: Summary statistics
            
        Returns:
            AI-generated executive summary
        """
        # Prepare context for GPT-4
        context = self._prepare_context(trends, insights, summary_stats)
        
        # Create prompt
        prompt = f"""You are an executive business analyst for Algorzen Research Division.
Generate a concise, actionable executive summary based on the following real-time trend analysis.

Context:
{context}

Requirements:
- Write in a confident, executive tone
- Focus on actionable insights and business implications
- Highlight key trends and their potential causes
- Keep it under 250 words
- Use professional business language
- Structure with clear paragraphs

Do not include any preamble or closing - just the executive summary itself."""

        # Call GPT-4
        response = self.openai.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert business analyst providing executive insights."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=400
        )
        
        summary = response.choices[0].message.content.strip()
        
        print("✅ AI summary generated successfully")
        
        return summary
    
    def _generate_fallback_summary(
        self,
        trends: Dict,
        insights: List[Dict],
        summary_stats: Dict
    ) -> str:
        """
        Generate rule-based summary when OpenAI is unavailable.
        
        Args:
            trends: Trend analysis results
            insights: Prioritized insights
            summary_stats: Summary statistics
            
        Returns:
            Rule-based executive summary
        """
        summary_parts = []
        
        # Opening statement
        total_metrics = summary_stats['total_metrics']
        summary_parts.append(
            f"**Real-Time Analysis Summary** — Analysis of {total_metrics} key performance indicators "
            f"reveals significant trends requiring strategic attention."
        )
        
        # Trend overview
        increasing = summary_stats['metrics_increasing']
        declining = summary_stats['metrics_declining']
        
        if increasing > declining:
            trend_statement = (
                f"Overall momentum is positive with {increasing} metrics showing upward trajectory. "
            )
        elif declining > increasing:
            trend_statement = (
                f"Caution advised: {declining} metrics are declining and require immediate review. "
            )
        else:
            trend_statement = "Market conditions are mixed with balanced directional indicators. "
        
        summary_parts.append(trend_statement)
        
        # Key insights
        high_priority = [i for i in insights if i['priority'] == 'high']
        
        if high_priority:
            summary_parts.append("\n**Critical Findings:**")
            
            for insight in high_priority[:3]:  # Top 3 high-priority
                metric = insight['metric'].capitalize()
                
                if insight['type'] == 'positive_trend':
                    # Extract percentage from message
                    msg = insight['message']
                    summary_parts.append(
                        f"- **{metric}** demonstrates strong growth momentum, "
                        f"suggesting effective recent initiatives and favorable market conditions."
                    )
                
                elif insight['type'] == 'negative_trend':
                    summary_parts.append(
                        f"- **{metric}** shows concerning decline pattern, "
                        f"indicating potential issues requiring immediate strategic intervention."
                    )
        
        # Medium priority insights
        medium_priority = [i for i in insights if i['priority'] == 'medium']
        
        if medium_priority:
            summary_parts.append("\n**Additional Observations:**")
            
            for insight in medium_priority[:2]:  # Top 2 medium-priority
                metric = insight['metric'].capitalize()
                
                if insight['type'] == 'volatility':
                    summary_parts.append(
                        f"- **{metric}** exhibits heightened volatility, "
                        f"suggesting market uncertainty or external factors at play."
                    )
                
                elif insight['type'] == 'spike':
                    summary_parts.append(
                        f"- **{metric}** experienced unusual spikes, "
                        f"warranting investigation into root causes and sustainability."
                    )
        
        # Closing recommendation
        if high_priority:
            summary_parts.append(
                "\n**Recommendation:** Prioritize investigation of declining metrics while "
                "leveraging momentum in growth areas. Implement continuous monitoring protocols "
                "to capture emerging patterns early."
            )
        else:
            summary_parts.append(
                "\n**Recommendation:** Maintain current monitoring cadence. "
                "Performance indicators are within expected parameters with no immediate action required."
            )
        
        summary = "\n".join(summary_parts)
        
        print("✅ Fallback summary generated successfully")
        
        return summary
    
    def _prepare_context(
        self,
        trends: Dict,
        insights: List[Dict],
        summary_stats: Dict
    ) -> str:
        """
        Prepare structured context for GPT-4.
        
        Args:
            trends: Trend analysis results
            insights: Insights list
            summary_stats: Summary statistics
            
        Returns:
            Formatted context string
        """
        context_parts = []
        
        # Summary statistics
        context_parts.append("OVERALL STATISTICS:")
        context_parts.append(f"- Total Metrics Analyzed: {summary_stats['total_metrics']}")
        context_parts.append(f"- Metrics Increasing: {summary_stats['metrics_increasing']}")
        context_parts.append(f"- Metrics Declining: {summary_stats['metrics_declining']}")
        context_parts.append(f"- Metrics Stable: {summary_stats['metrics_stable']}")
        context_parts.append(f"- Average Trend Strength: {summary_stats['average_trend_strength']:.2f}%")
        
        # Individual metric details
        context_parts.append("\nMETRIC DETAILS:")
        for metric, data in trends.items():
            context_parts.append(
                f"\n{metric.upper()}:"
                f"\n  - Current Value: {data['current_value']:.2f}"
                f"\n  - Direction: {data['direction']}"
                f"\n  - Strength: {data['strength']:.2f}%"
                f"\n  - Volatility: {data['volatility']:.2f}%"
                f"\n  - Spikes Detected: {data['spikes_detected']}"
            )
        
        # Top insights
        context_parts.append("\nKEY INSIGHTS:")
        for idx, insight in enumerate(insights[:5], 1):
            context_parts.append(f"{idx}. [{insight['priority'].upper()}] {insight['message']}")
        
        return "\n".join(context_parts)
    
    def generate_metric_commentary(self, metric: str, trend_data: Dict) -> str:
        """
        Generate specific commentary for a single metric.
        
        Args:
            metric: Metric name
            trend_data: Trend analysis data for the metric
            
        Returns:
            Commentary text
        """
        direction = trend_data['direction']
        strength = trend_data['strength']
        volatility = trend_data['volatility']
        
        # Direction commentary
        if '↑' in direction:
            dir_text = f"showing positive momentum with {abs(strength):.1f}% growth"
        elif '↓' in direction:
            dir_text = f"experiencing downward pressure with {abs(strength):.1f}% decline"
        else:
            dir_text = "maintaining stable performance"
        
        # Volatility commentary
        if volatility > 25:
            vol_text = "High volatility observed, indicating uncertain conditions."
        elif volatility > 15:
            vol_text = "Moderate volatility within acceptable range."
        else:
            vol_text = "Low volatility suggests stable operating environment."
        
        return f"{metric.capitalize()} is {dir_text}. {vol_text}"


# Example usage
if __name__ == "__main__":
    # Sample trend data
    sample_trends = {
        'sales': {
            'current_value': 10523.45,
            'direction': '↑ increasing',
            'strength': 14.2,
            'volatility': 8.5,
            'spikes_detected': 2
        },
        'engagement': {
            'current_value': 5234.12,
            'direction': '↓ declining',
            'strength': -7.3,
            'volatility': 12.1,
            'spikes_detected': 0
        }
    }
    
    sample_insights = [
        {
            'priority': 'high',
            'metric': 'sales',
            'type': 'positive_trend',
            'message': 'Sales showing strong upward trend: ↑ increasing 14.2% over recent period'
        }
    ]
    
    sample_stats = {
        'total_metrics': 2,
        'metrics_increasing': 1,
        'metrics_declining': 1,
        'metrics_stable': 0,
        'average_trend_strength': 10.75,
        'total_insights': 1,
        'high_priority_insights': 1
    }
    
    # Generate summary
    engine = AISummaryEngine(use_openai=True)
    summary = engine.generate_executive_summary(sample_trends, sample_insights, sample_stats)
    
    print("\n" + "="*60)
    print("EXECUTIVE SUMMARY")
    print("="*60)
    print(summary)
    print("="*60)
