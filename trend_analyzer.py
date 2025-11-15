"""
Algorzen Pulse - Trend Analyzer Module
Author: Rishi Singh | Algorzen Research Division © 2025

Performs pattern detection, trend forecasting, and anomaly identification
using statistical methods and time-series analysis.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')


class TrendAnalyzer:
    """
    Analyzes time-series data for trends, patterns, and directional changes.
    
    Uses multiple techniques:
    - Moving averages for smoothing and trend detection
    - Rate-of-change analysis for momentum
    - Statistical thresholds for spike/dip detection
    - Simple forecasting for expected values
    """
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize the analyzer with a DataFrame.
        
        Args:
            df: DataFrame with 'timestamp' column and metric columns
        """
        self.df = df.copy()
        
        # Ensure timestamp is datetime
        if 'timestamp' in self.df.columns:
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
            self.df = self.df.sort_values('timestamp')
        
        self.metrics = [col for col in self.df.columns if col != 'timestamp']
        self.trends = {}
        self.insights = []
    
    def analyze_all_metrics(self, window_short: int = 24, window_long: int = 168) -> Dict:
        """
        Analyze all metrics in the dataset.
        
        Args:
            window_short: Short-term moving average window (default: 24 hours)
            window_long: Long-term moving average window (default: 168 hours = 1 week)
            
        Returns:
            Dictionary with trend analysis for each metric
        """
        print("🔍 Analyzing trends across all metrics...")
        
        for metric in self.metrics:
            trend_data = self.analyze_metric(metric, window_short, window_long)
            self.trends[metric] = trend_data
        
        # Generate insights
        self._generate_insights()
        
        print(f"✅ Analysis complete: {len(self.metrics)} metrics analyzed")
        
        return self.trends
    
    def analyze_metric(
        self,
        metric: str,
        window_short: int = 24,
        window_long: int = 168
    ) -> Dict:
        """
        Perform comprehensive trend analysis on a single metric.
        
        Args:
            metric: Name of the metric column
            window_short: Short-term window size
            window_long: Long-term window size
            
        Returns:
            Dictionary with trend analysis results
        """
        series = self.df[metric].values
        
        # Calculate moving averages
        ma_short = self._moving_average(series, window_short)
        ma_long = self._moving_average(series, window_long)
        
        # Calculate rate of change
        roc = self._rate_of_change(series, window=7)
        
        # Detect current trend direction
        direction = self._detect_direction(ma_short, ma_long)
        
        # Calculate trend strength (% change)
        strength = self._calculate_strength(series, window_short)
        
        # Detect spikes and dips
        spikes = self._detect_spikes(series, threshold=2.0)
        dips = self._detect_dips(series, threshold=2.0)
        
        # Recent statistics
        recent_mean = np.mean(series[-window_short:])
        recent_std = np.std(series[-window_short:])
        overall_mean = np.mean(series)
        
        # Forecast next value (simple exponential smoothing)
        forecast = self._simple_forecast(series, alpha=0.3)
        
        return {
            'metric': metric,
            'current_value': float(series[-1]),
            'recent_mean': float(recent_mean),
            'overall_mean': float(overall_mean),
            'recent_std': float(recent_std),
            'direction': direction,
            'strength': float(strength),
            'rate_of_change': float(roc[-1]) if len(roc) > 0 else 0.0,
            'ma_short': ma_short,
            'ma_long': ma_long,
            'spikes_detected': int(np.sum(spikes)),
            'dips_detected': int(np.sum(dips)),
            'forecast_next': float(forecast),
            'volatility': float(recent_std / recent_mean * 100) if recent_mean > 0 else 0.0
        }
    
    def _moving_average(self, series: np.ndarray, window: int) -> np.ndarray:
        """Calculate simple moving average."""
        if len(series) < window:
            window = len(series)
        
        return pd.Series(series).rolling(window=window, min_periods=1).mean().values
    
    def _rate_of_change(self, series: np.ndarray, window: int = 7) -> np.ndarray:
        """
        Calculate rate of change (momentum).
        
        ROC = ((current - previous) / previous) * 100
        """
        if len(series) < window:
            window = len(series)
        
        roc = np.zeros(len(series))
        
        for i in range(window, len(series)):
            prev_val = series[i - window]
            curr_val = series[i]
            
            if prev_val != 0:
                roc[i] = ((curr_val - prev_val) / prev_val) * 100
        
        return roc
    
    def _detect_direction(self, ma_short: np.ndarray, ma_long: np.ndarray) -> str:
        """
        Detect trend direction based on moving average crossover.
        
        Returns:
            '↑ increasing', '↓ declining', or '⚖️ stable'
        """
        if len(ma_short) < 2 or len(ma_long) < 2:
            return '⚖️ stable'
        
        short_current = ma_short[-1]
        long_current = ma_long[-1]
        
        # Calculate difference percentage
        diff_pct = ((short_current - long_current) / long_current * 100) if long_current > 0 else 0
        
        if diff_pct > 2:  # Short MA > Long MA by 2%
            return '↑ increasing'
        elif diff_pct < -2:  # Short MA < Long MA by 2%
            return '↓ declining'
        else:
            return '⚖️ stable'
    
    def _calculate_strength(self, series: np.ndarray, window: int) -> float:
        """
        Calculate trend strength as percentage change over window.
        
        Returns:
            Percentage change (positive or negative)
        """
        if len(series) < window:
            window = len(series)
        
        start_val = series[-window]
        end_val = series[-1]
        
        if start_val == 0:
            return 0.0
        
        return ((end_val - start_val) / start_val) * 100
    
    def _detect_spikes(self, series: np.ndarray, threshold: float = 2.0) -> np.ndarray:
        """
        Detect spikes (values above mean + threshold * std).
        
        Args:
            series: Data series
            threshold: Number of standard deviations (default: 2.0)
            
        Returns:
            Boolean array indicating spike positions
        """
        mean = np.mean(series)
        std = np.std(series)
        
        upper_bound = mean + (threshold * std)
        
        return series > upper_bound
    
    def _detect_dips(self, series: np.ndarray, threshold: float = 2.0) -> np.ndarray:
        """
        Detect dips (values below mean - threshold * std).
        
        Args:
            series: Data series
            threshold: Number of standard deviations (default: 2.0)
            
        Returns:
            Boolean array indicating dip positions
        """
        mean = np.mean(series)
        std = np.std(series)
        
        lower_bound = mean - (threshold * std)
        
        return series < lower_bound
    
    def _simple_forecast(self, series: np.ndarray, alpha: float = 0.3) -> float:
        """
        Simple exponential smoothing forecast for next value.
        
        Args:
            series: Historical data
            alpha: Smoothing factor (0-1, default: 0.3)
            
        Returns:
            Forecasted next value
        """
        if len(series) == 0:
            return 0.0
        
        # Initialize with first value
        smoothed = series[0]
        
        # Apply exponential smoothing
        for value in series[1:]:
            smoothed = alpha * value + (1 - alpha) * smoothed
        
        return smoothed
    
    def _generate_insights(self):
        """
        Generate human-readable insights from trend analysis.
        
        Creates a prioritized list of the most important findings.
        """
        self.insights = []
        
        for metric, data in self.trends.items():
            # Strong upward trends
            if data['direction'] == '↑ increasing' and abs(data['strength']) > 10:
                self.insights.append({
                    'priority': 'high',
                    'metric': metric,
                    'type': 'positive_trend',
                    'message': f"{metric.capitalize()} showing strong upward trend: {data['direction']} {abs(data['strength']):.1f}% over recent period"
                })
            
            # Strong downward trends
            elif data['direction'] == '↓ declining' and abs(data['strength']) > 10:
                self.insights.append({
                    'priority': 'high',
                    'metric': metric,
                    'type': 'negative_trend',
                    'message': f"{metric.capitalize()} declining: {data['direction']} {abs(data['strength']):.1f}% — requires attention"
                })
            
            # High volatility
            if data['volatility'] > 20:
                self.insights.append({
                    'priority': 'medium',
                    'metric': metric,
                    'type': 'volatility',
                    'message': f"{metric.capitalize()} showing high volatility: {data['volatility']:.1f}% variation"
                })
            
            # Significant spikes
            if data['spikes_detected'] > 0:
                self.insights.append({
                    'priority': 'medium',
                    'metric': metric,
                    'type': 'spike',
                    'message': f"{metric.capitalize()} had {data['spikes_detected']} significant spike(s) in recent period"
                })
        
        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        self.insights.sort(key=lambda x: priority_order.get(x['priority'], 3))
    
    def get_top_insights(self, limit: int = 5) -> List[Dict]:
        """
        Get the top N insights ordered by priority.
        
        Args:
            limit: Maximum number of insights to return
            
        Returns:
            List of insight dictionaries
        """
        return self.insights[:limit]
    
    def get_summary_stats(self) -> Dict:
        """
        Get summary statistics across all metrics.
        
        Returns:
            Dictionary with aggregate statistics
        """
        increasing = sum(1 for t in self.trends.values() if t['direction'] == '↑ increasing')
        declining = sum(1 for t in self.trends.values() if t['direction'] == '↓ declining')
        stable = sum(1 for t in self.trends.values() if t['direction'] == '⚖️ stable')
        
        avg_strength = np.mean([abs(t['strength']) for t in self.trends.values()])
        
        return {
            'total_metrics': len(self.metrics),
            'metrics_increasing': increasing,
            'metrics_declining': declining,
            'metrics_stable': stable,
            'average_trend_strength': float(avg_strength),
            'total_insights': len(self.insights),
            'high_priority_insights': sum(1 for i in self.insights if i['priority'] == 'high')
        }


# Example usage
if __name__ == "__main__":
    # Load sample data
    from data_stream import DataStream
    
    stream = DataStream()
    df = stream.generate_live_feed(
        output_path='data/sample_live_feed.csv',
        num_days=30,
        metrics=['sales', 'engagement', 'conversions']
    )
    
    # Analyze trends
    analyzer = TrendAnalyzer(df)
    trends = analyzer.analyze_all_metrics()
    
    print("\n📊 Trend Analysis Results:")
    for metric, data in trends.items():
        print(f"\n{metric.upper()}:")
        print(f"  Current Value: {data['current_value']:.2f}")
        print(f"  Direction: {data['direction']}")
        print(f"  Strength: {data['strength']:.2f}%")
        print(f"  Forecast Next: {data['forecast_next']:.2f}")
    
    print("\n🎯 Top Insights:")
    for idx, insight in enumerate(analyzer.get_top_insights(), 1):
        print(f"{idx}. [{insight['priority'].upper()}] {insight['message']}")
