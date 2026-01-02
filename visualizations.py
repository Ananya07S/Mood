"""
Visualization functions using Plotly for interactive charts.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict
from datetime import datetime, timedelta
from collections import Counter


def create_mood_timeline(mood_data: List[Dict], days: int = 30) -> go.Figure:
    """Create line chart showing mood score over time."""
    if not mood_data:
        fig = go.Figure()
        fig.add_annotation(
            text="No mood data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    df = pd.DataFrame(mood_data)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    
    fig = go.Figure()
    
    # Add mood score line
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['mood_score'],
        mode='lines+markers',
        name='Mood Score',
        line=dict(color='#6366f1', width=2),
        marker=dict(size=8),
        hovertemplate='<b>%{x|%Y-%m-%d}</b><br>Mood: %{y}<extra></extra>'
    ))
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title=f'Mood Score Over Time (Last {days} Days)',
        xaxis_title='Date',
        yaxis_title='Mood Score',
        hovermode='x unified',
        template='plotly_white',
        height=400,
        showlegend=False
    )
    
    return fig


def create_emotion_distribution(analyses: List[Dict]) -> go.Figure:
    """Create bar chart of emotion frequency."""
    if not analyses:
        fig = go.Figure()
        fig.add_annotation(
            text="No emotion data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    emotions = [a['emotion'] for a in analyses]
    emotion_counts = Counter(emotions)
    
    # Define color map for emotions
    color_map = {
        'joy': '#10b981',
        'contentment': '#3b82f6',
        'neutral': '#6b7280',
        'mixed': '#8b5cf6',
        'anxiety': '#f59e0b',
        'frustration': '#ef4444',
        'sadness': '#ec4899'
    }
    
    emotions_sorted = sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)
    emotion_names = [e[0].title() for e in emotions_sorted]
    counts = [e[1] for e in emotions_sorted]
    colors = [color_map.get(e[0].lower(), '#6b7280') for e in emotions_sorted]
    
    fig = go.Figure(data=[
        go.Bar(
            x=emotion_names,
            y=counts,
            marker_color=colors,
            text=counts,
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title='Emotion Frequency Distribution',
        xaxis_title='Emotion',
        yaxis_title='Frequency',
        template='plotly_white',
        height=400
    )
    
    return fig


def create_mood_heatmap(analyses: List[Dict], days: int = 90) -> go.Figure:
    """Create heatmap showing mood by day of week."""
    if not analyses:
        fig = go.Figure()
        fig.add_annotation(
            text="No mood data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Filter to last N days
    cutoff_date = datetime.now() - timedelta(days=days)
    filtered = [
        a for a in analyses
        if datetime.fromisoformat(a['date']) >= cutoff_date
    ]
    
    if not filtered:
        fig = go.Figure()
        fig.add_annotation(
            text="No data for selected period",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Group by day of week
    day_mood_map = {}
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    for day in day_names:
        day_entries = [
            a for a in filtered
            if datetime.fromisoformat(a['date']).strftime('%A') == day
        ]
        if day_entries:
            avg_mood = sum(a['mood_score'] for a in day_entries) / len(day_entries)
            day_mood_map[day] = avg_mood
        else:
            day_mood_map[day] = None
    
    # Create heatmap data
    z = [[day_mood_map[day] if day_mood_map[day] is not None else 0 for day in day_names]]
    
    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=day_names,
        y=['Average Mood'],
        colorscale='RdYlGn',
        zmid=0,
        text=[[f"{day_mood_map[day]:.1f}" if day_mood_map[day] is not None else "N/A" for day in day_names]],
        texttemplate='%{text}',
        textfont={"size": 12},
        hovertemplate='<b>%{x}</b><br>Average Mood: %{z:.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'Mood by Day of Week (Last {days} Days)',
        template='plotly_white',
        height=200,
        xaxis_title='Day of Week',
        yaxis_title=''
    )
    
    return fig


def create_theme_frequency_chart(theme_data: List[tuple], limit: int = 10) -> go.Figure:
    """Create bar chart of top themes."""
    if not theme_data:
        fig = go.Figure()
        fig.add_annotation(
            text="No theme data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    themes = [t[0] for t in theme_data[:limit]]
    counts = [t[1] for t in theme_data[:limit]]
    
    fig = go.Figure(data=[
        go.Bar(
            x=counts,
            y=themes,
            orientation='h',
            marker_color='#6366f1',
            text=counts,
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Frequency: %{x}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title=f'Top {limit} Recurring Themes',
        xaxis_title='Frequency',
        yaxis_title='Theme',
        template='plotly_white',
        height=max(400, len(themes) * 40),
        yaxis={'categoryorder': 'total ascending'}
    )
    
    return fig


def create_theme_timeline(analyses: List[Dict], theme: str) -> go.Figure:
    """Create timeline showing when a specific theme appears."""
    theme_entries = [
        a for a in analyses
        if theme.lower() in [t.lower() for t in a.get('themes', [])]
    ]
    
    if not theme_entries:
        fig = go.Figure()
        fig.add_annotation(
            text=f"No entries found for theme: {theme}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    dates = [datetime.fromisoformat(a['date']) for a in theme_entries]
    mood_scores = [a['mood_score'] for a in theme_entries]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=mood_scores,
        mode='markers+lines',
        name=theme,
        marker=dict(size=10, color='#6366f1'),
        line=dict(color='#6366f1', width=2),
        hovertemplate='<b>%{x|%Y-%m-%d}</b><br>Mood: %{y}<extra></extra>'
    ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title=f'Timeline: {theme.title()}',
        xaxis_title='Date',
        yaxis_title='Mood Score',
        template='plotly_white',
        height=400,
        hovermode='x unified'
    )
    
    return fig


def create_wordcloud_data(themes: List[tuple]) -> Dict:
    """Prepare data for word cloud visualization."""
    if not themes:
        return {}
    
    # Convert to format suitable for word cloud
    word_freq = {theme: count for theme, count in themes}
    return word_freq

