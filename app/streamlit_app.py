"""
Algorzen Pulse - Streamlit Dashboard
Author: Rishi Singh | Algorzen Research Division © 2025

Interactive real-time visualization dashboard for trend monitoring.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from data_stream import DataStream
from trend_analyzer import TrendAnalyzer
from ai_summary import AISummaryEngine


# Page configuration
st.set_page_config(
    page_title="Algorzen Pulse - Real-Time Monitor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3em;
        font-weight: bold;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 0.2em;
    }
    .sub-header {
        font-size: 1.2em;
        color: #7f8c8d;
        text-align: center;
        font-style: italic;
        margin-bottom: 1em;
    }
    .tagline {
        font-size: 0.9em;
        color: #95a5a6;
        text-align: center;
        margin-bottom: 2em;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5em;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .insight-box {
        padding: 1em;
        border-left: 4px solid #3498db;
        background: #ecf0f1;
        margin: 0.5em 0;
        border-radius: 5px;
    }
    .footer {
        text-align: center;
        color: #95a5a6;
        font-size: 0.9em;
        margin-top: 3em;
        padding-top: 1em;
        border-top: 2px solid #bdc3c7;
    }
</style>
""", unsafe_allow_html=True)


def load_data(file_path: str) -> pd.DataFrame:
    """Load data from CSV file."""
    try:
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None


def create_timeseries_chart(df: pd.DataFrame, metrics: list) -> go.Figure:
    """Create interactive time-series chart."""
    fig = go.Figure()
    
    for metric in metrics:
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df[metric],
            mode='lines',
            name=metric.capitalize(),
            line=dict(width=2),
            hovertemplate=f'<b>{metric.capitalize()}</b><br>Value: %{{y:.2f}}<br>Time: %{{x}}<extra></extra>'
        ))
    
    fig.update_layout(
        title="Real-Time Metric Trends",
        xaxis_title="Time",
        yaxis_title="Value",
        hovermode='x unified',
        height=500,
        template='plotly_white',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig


def create_trend_gauge(metric_name: str, trend_data: dict) -> go.Figure:
    """Create gauge chart for trend strength."""
    strength = trend_data['strength']
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=strength,
        title={'text': f"{metric_name.capitalize()} Trend Strength"},
        delta={'reference': 0, 'suffix': '%'},
        gauge={
            'axis': {'range': [-50, 50]},
            'bar': {'color': "#3498db"},
            'steps': [
                {'range': [-50, -10], 'color': "#ffcccc"},
                {'range': [-10, 10], 'color': "#ffffcc"},
                {'range': [10, 50], 'color': "#ccffcc"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': strength
            }
        }
    ))
    
    fig.update_layout(height=300)
    
    return fig


def display_insight_card(insight: dict):
    """Display an insight as a styled card."""
    priority_colors = {
        'high': '#e74c3c',
        'medium': '#f39c12',
        'low': '#3498db'
    }
    
    priority_icons = {
        'high': '🔴',
        'medium': '🟡',
        'low': '🟢'
    }
    
    color = priority_colors.get(insight['priority'], '#95a5a6')
    icon = priority_icons.get(insight['priority'], '⚪')
    
    st.markdown(f"""
    <div class="insight-box" style="border-left-color: {color};">
        <strong>{icon} [{insight['priority'].upper()}]</strong><br>
        {insight['message']}
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<div class="main-header">⚡ ALGORZEN PULSE</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Real-Time Trend & Data Monitoring Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="tagline">"The heartbeat of your data."</div>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.header("⚙️ Configuration")
    
    st.sidebar.info("**CSV Format Required:**\n- `timestamp` column (datetime)\n- One or more metric columns (numeric)")
    
    # Data source selection
    data_source = st.sidebar.selectbox(
        "Data Source",
        ["Upload CSV", "Use Sample Data", "Generate New Sample"]
    )
    
    df = None
    
    if data_source == "Upload CSV":
        uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type="csv")
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                st.sidebar.success("✅ File loaded successfully!")
            else:
                st.sidebar.error("❌ CSV must have a 'timestamp' column!")
                df = None
    
    elif data_source == "Use Sample Data":
        sample_path = Path(__file__).parent.parent / "data" / "sample_live_feed.csv"
        if sample_path.exists():
            df = load_data(str(sample_path))
            if df is not None and 'timestamp' in df.columns:
                st.sidebar.success("✅ Sample data loaded!")
            else:
                st.sidebar.error("⚠️ Sample data format invalid. Generate new sample data.")
                df = None
        else:
            st.sidebar.warning("⚠️ Sample data not found. Generate new sample data.")
    
    elif data_source == "Generate New Sample":
        num_days = st.sidebar.slider("Number of days", 7, 90, 30)
        
        if st.sidebar.button("Generate Sample Data"):
            with st.spinner("Generating sample data..."):
                stream = DataStream()
                output_path = Path(__file__).parent.parent / "data" / "sample_live_feed.csv"
                df = stream.generate_live_feed(
                    output_path=str(output_path),
                    num_days=num_days,
                    metrics=['sales', 'engagement', 'conversions', 'revenue']
                )
                st.sidebar.success(f"✅ Generated {len(df)} data points!")
    
    # Analysis parameters
    st.sidebar.header("📊 Analysis Parameters")
    window_short = st.sidebar.slider("Short-term window (hours)", 6, 48, 24)
    window_long = st.sidebar.slider("Long-term window (hours)", 48, 336, 168)
    use_openai = st.sidebar.checkbox("Use OpenAI for summary", value=False)
    
    # Main content
    if df is not None:
        # Display data info
        st.header("📈 Data Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", f"{len(df):,}")
        
        with col2:
            st.metric("Metrics Tracked", len([c for c in df.columns if c != 'timestamp']))
        
        with col3:
            date_range = (df['timestamp'].max() - df['timestamp'].min()).days
            st.metric("Date Range", f"{date_range} days")
        
        with col4:
            st.metric("Last Updated", df['timestamp'].max().strftime('%Y-%m-%d %H:%M'))
        
        # Run analysis
        if st.button("🚀 Run Analysis", type="primary"):
            with st.spinner("Analyzing trends..."):
                # Analyze trends
                analyzer = TrendAnalyzer(df)
                trends = analyzer.analyze_all_metrics(
                    window_short=window_short,
                    window_long=window_long
                )
                insights = analyzer.get_top_insights(limit=5)
                summary_stats = analyzer.get_summary_stats()
                
                # Store in session state
                st.session_state['trends'] = trends
                st.session_state['insights'] = insights
                st.session_state['summary_stats'] = summary_stats
                
                # Generate AI summary
                ai_engine = AISummaryEngine(use_openai=use_openai)
                executive_summary = ai_engine.generate_executive_summary(
                    trends, insights, summary_stats
                )
                st.session_state['executive_summary'] = executive_summary
                
                st.success("✅ Analysis complete!")
        
        # Display results if available
        if 'trends' in st.session_state:
            trends = st.session_state['trends']
            insights = st.session_state['insights']
            summary_stats = st.session_state['summary_stats']
            executive_summary = st.session_state.get('executive_summary', '')
            
            # Summary statistics
            st.header("📊 Trend Summary")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("📈 Increasing", summary_stats['metrics_increasing'], delta="↑")
            
            with col2:
                st.metric("📉 Declining", summary_stats['metrics_declining'], delta="↓")
            
            with col3:
                st.metric("⚖️ Stable", summary_stats['metrics_stable'])
            
            with col4:
                st.metric("⚠️ High Priority", summary_stats['high_priority_insights'])
            
            # Time-series visualization
            st.header("📉 Trend Visualization")
            metrics = [col for col in df.columns if col != 'timestamp']
            selected_metrics = st.multiselect(
                "Select metrics to display",
                metrics,
                default=metrics[:3] if len(metrics) >= 3 else metrics
            )
            
            if selected_metrics:
                fig = create_timeseries_chart(df, selected_metrics)
                st.plotly_chart(fig, use_container_width=True)
            
            # Metric details
            st.header("🎯 Metric Details")
            
            metric_tabs = st.tabs([m.capitalize() for m in trends.keys()])
            
            for idx, (metric, trend_data) in enumerate(trends.items()):
                with metric_tabs[idx]:
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        st.metric(
                            "Current Value",
                            f"{trend_data['current_value']:.2f}",
                            delta=f"{trend_data['strength']:.2f}%"
                        )
                        st.metric("Direction", trend_data['direction'])
                        st.metric("Volatility", f"{trend_data['volatility']:.2f}%")
                        st.metric("Forecast Next", f"{trend_data['forecast_next']:.2f}")
                    
                    with col2:
                        gauge_fig = create_trend_gauge(metric, trend_data)
                        st.plotly_chart(gauge_fig, use_container_width=True)
            
            # Executive summary
            st.header("📝 Executive Summary")
            st.markdown(executive_summary)
            
            # Insights
            st.header("💡 Key Insights")
            
            for insight in insights:
                display_insight_card(insight)
            
            # Download report
            st.header("📥 Export Report")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Generate PDF Report"):
                    with st.spinner("Generating PDF report..."):
                        from report_generator import ReportGenerator
                        
                        report_gen = ReportGenerator()
                        report_files = report_gen.generate_report(
                            df, trends, insights, summary_stats,
                            executive_summary, use_openai=use_openai
                        )
                        
                        st.success(f"✅ Report generated: {report_files['pdf']}")
            
            with col2:
                # Download data as CSV
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download Data as CSV",
                    data=csv,
                    file_name=f"pulse_data_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        # Data preview
        with st.expander("🔍 View Raw Data"):
            st.text(f"Dataset shape: {df.shape[0]} rows × {df.shape[1]} columns")
            st.text(f"Columns: {', '.join(df.columns)}")
            st.text(f"\nFirst 10 rows:\n{df.head(10).to_string()}")
    
    else:
        st.info("👈 Please select a data source from the sidebar to begin analysis.")
    
    # Footer
    st.markdown("""
    <div class="footer">
        <strong>Algorzen Research Division © 2025</strong><br>
        Author: Rishi Singh<br>
        <em>The heartbeat of your data.</em>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
