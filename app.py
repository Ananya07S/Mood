"""
Main Streamlit application for Journal Analyzer.
Provides web interface for journal entry management, analysis, and insights.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import json
from typing import Dict

from database import Database
from analyzer import JournalAnalyzer
from insights import InsightGenerator
from visualizations import (
    create_mood_timeline, create_emotion_distribution, create_mood_heatmap,
    create_theme_frequency_chart, create_theme_timeline, create_wordcloud_data
)
from prompts import PromptGenerator

# Page configuration
st.set_page_config(
    page_title="Journal Analyzer",
    page_icon="📔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'db' not in st.session_state:
    st.session_state.db = Database()
if 'analyzer' not in st.session_state:
    st.session_state.analyzer = JournalAnalyzer()
if 'insight_gen' not in st.session_state:
    st.session_state.insight_gen = InsightGenerator(st.session_state.db)
if 'prompt_gen' not in st.session_state:
    st.session_state.prompt_gen = PromptGenerator(st.session_state.db)
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False
if 'draft_content' not in st.session_state:
    st.session_state.draft_content = ""

# Custom CSS for styling
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        background-color: #6366f1;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 1rem;
    }
    .stButton>button:hover {
        background-color: #4f46e5;
    }
    .alert-box {
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .alert-high {
        background-color: #fee2e2;
        border-left: 4px solid #ef4444;
    }
    .alert-medium {
        background-color: #fef3c7;
        border-left: 4px solid #f59e0b;
    }
    .insight-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    """Main application entry point."""
    # Sidebar navigation
    st.sidebar.title("📔 Journal Analyzer")
    st.sidebar.markdown("---")
    
    page = st.sidebar.radio(
        "Navigation",
        ["New Entry", "Dashboard", "Insights", "Prompts", "All Entries", "Settings"],
        label_visibility="collapsed"
    )
    
    # Dark mode toggle
    dark_mode = st.sidebar.checkbox("🌙 Dark Mode", value=st.session_state.dark_mode)
    st.session_state.dark_mode = dark_mode
    
    # Check Ollama status
    ollama_status = st.session_state.analyzer.check_ollama_available()
    if not ollama_status:
        st.sidebar.warning("⚠️ Ollama not available. Analysis features will be limited.")
    
    # Route to appropriate page
    if page == "New Entry":
        new_entry_page()
    elif page == "Dashboard":
        dashboard_page()
    elif page == "Insights":
        insights_page()
    elif page == "Prompts":
        prompts_page()
    elif page == "All Entries":
        all_entries_page()
    elif page == "Settings":
        settings_page()


def new_entry_page():
    """Page for creating new journal entries."""
    st.title("✍️ New Journal Entry")
    
    # Date and time picker
    col1, col2 = st.columns(2)
    with col1:
        entry_date = st.date_input("Date", value=datetime.now().date())
    with col2:
        entry_time = st.time_input("Time", value=datetime.now().time())
    
    entry_datetime = datetime.combine(entry_date, entry_time)
    
    # Text area for entry
    content = st.text_area(
        "Journal Entry",
        value=st.session_state.draft_content,
        height=400,
        placeholder="Write your thoughts here... Markdown is supported!",
        help="You can use Markdown formatting in your entries."
    )
    
    # Auto-save draft
    if content != st.session_state.draft_content:
        st.session_state.draft_content = content
    
    # Buttons
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button("💾 Save Entry", type="primary"):
            if content.strip():
                entry_id = st.session_state.db.add_entry(
                    entry_datetime.isoformat(),
                    content
                )
                st.success(f"Entry saved! (ID: {entry_id})")
                st.session_state.draft_content = ""
                
                # Auto-analyze if Ollama is available
                if st.session_state.analyzer.check_ollama_available():
                    with st.spinner("Analyzing entry..."):
                        analysis = st.session_state.analyzer.analyze_entry(content)
                        if analysis:
                            st.session_state.db.add_analysis(
                                entry_id,
                                analysis['emotion'],
                                analysis['mood_score'],
                                analysis['themes'],
                                analysis['highlight']
                            )
                            st.success("Entry analyzed successfully!")
                            display_analysis(analysis)
                        else:
                            st.warning("Analysis failed. Entry saved but not analyzed.")
                else:
                    st.info("Ollama not available. Entry saved without analysis.")
            else:
                st.error("Please enter some content before saving.")
    
    with col2:
        if st.button("🗑️ Clear Draft"):
            st.session_state.draft_content = ""
            st.rerun()
    
    # Display draft status
    if st.session_state.draft_content:
        st.info("💡 Draft auto-saved. Your content is preserved.")


def dashboard_page():
    """Main dashboard with mood tracking and visualizations."""
    st.title("📊 Dashboard")
    
    # Get mood streak
    streak = st.session_state.insight_gen.get_mood_streak()
    if streak['days'] > 0:
        streak_emoji = "📈" if streak['type'] == 'positive' else "📉" if streak['type'] == 'negative' else "➡️"
        st.info(f"{streak_emoji} Current {streak['type']} mood streak: {streak['days']} day(s)")
    
    # Check alerts
    alerts = st.session_state.insight_gen.check_alerts()
    if alerts:
        st.subheader("⚠️ Alerts")
        for alert in alerts:
            severity_class = "alert-high" if alert['severity'] == 'high' else "alert-medium"
            st.markdown(f"""
                <div class="alert-box {severity_class}">
                    <strong>{alert['type'].replace('_', ' ').title()}:</strong> {alert['text']}
                </div>
            """, unsafe_allow_html=True)
    
    # Time range selector
    col1, col2 = st.columns(2)
    with col1:
        days = st.selectbox("Time Range", [30, 60, 90, 180], index=0)
    
    # Get mood data
    mood_data = st.session_state.db.get_mood_data(days=days)
    analyses = st.session_state.db.get_all_analyses()
    
    if not mood_data:
        st.info("No mood data available. Create some journal entries with analysis to see your dashboard.")
        return
    
    # Mood timeline
    st.subheader("Mood Over Time")
    fig_mood = create_mood_timeline(mood_data, days=days)
    st.plotly_chart(fig_mood, use_container_width=True)
    
    # Charts in columns
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Emotion Distribution")
        fig_emotion = create_emotion_distribution(analyses)
        st.plotly_chart(fig_emotion, use_container_width=True)
    
    with col2:
        st.subheader("Mood by Day of Week")
        fig_heatmap = create_mood_heatmap(analyses, days=days)
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Theme frequency
    theme_data = st.session_state.db.get_theme_frequency(limit=10)
    if theme_data:
        st.subheader("Top Themes")
        fig_themes = create_theme_frequency_chart(theme_data, limit=10)
        st.plotly_chart(fig_themes, use_container_width=True)


def insights_page():
    """Page showing insights and patterns."""
    st.title("💡 Insights & Patterns")
    
    # Generate and display patterns
    patterns = st.session_state.insight_gen.detect_patterns()
    
    if patterns:
        st.subheader("Detected Patterns")
        for pattern in patterns:
            st.markdown(f"""
                <div class="insight-card">
                    <strong>{pattern['type'].replace('_', ' ').title()}:</strong> {pattern['text']}
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No patterns detected yet. Keep journaling to discover insights!")
    
    # Weekly summary
    st.subheader("Weekly Summary")
    if st.button("Generate Weekly Summary"):
        summary = st.session_state.insight_gen.generate_weekly_summary()
        
        if 'message' in summary:
            st.info(summary['message'])
        else:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Entries", summary['entry_count'])
            with col2:
                st.metric("Avg Mood", f"{summary['average_mood']:.1f}")
            with col3:
                st.metric("Top Emotion", summary['most_common_emotion'].title())
            with col4:
                trend_emoji = "📈" if summary['mood_trend'] == 'improving' else "📉" if summary['mood_trend'] == 'declining' else "➡️"
                st.metric("Trend", f"{trend_emoji} {summary['mood_trend'].title()}")
            
            st.write("**Top Themes:**", ", ".join(summary['top_themes']))
    
    # Monthly summary
    st.subheader("Monthly Summary")
    if st.button("Generate Monthly Summary"):
        summary = st.session_state.insight_gen.generate_monthly_summary()
        
        if 'message' in summary:
            st.info(summary['message'])
        else:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Entries", summary['entry_count'])
                st.metric("Average Mood", f"{summary['average_mood']:.1f}")
                st.write("**Top Themes:**", ", ".join(summary['top_themes']))
            
            with col2:
                st.write("**Best Day:**")
                st.write(f"Date: {summary['best_day']['date']}")
                st.write(f"Mood: {summary['best_day']['mood_score']}")
                st.write(f"Highlight: {summary['best_day']['highlight']}")
                
                st.write("**Worst Day:**")
                st.write(f"Date: {summary['worst_day']['date']}")
                st.write(f"Mood: {summary['worst_day']['mood_score']}")
                st.write(f"Highlight: {summary['worst_day']['highlight']}")
            
            # Emotion distribution
            if summary['emotion_distribution']:
                st.write("**Emotion Distribution:**")
                for emotion, count in summary['emotion_distribution'].items():
                    st.write(f"- {emotion.title()}: {count}")


def prompts_page():
    """Page for personalized journal prompts."""
    st.title("✨ Personalized Prompts")
    
    st.write("Get personalized journal prompts based on your writing patterns.")
    
    if st.button("Generate New Prompts"):
        with st.spinner("Generating personalized prompts..."):
            prompts = st.session_state.prompt_gen.generate_prompts(count=5)
            
            st.subheader("Suggested Prompts")
            for i, prompt in enumerate(prompts, 1):
                st.markdown(f"""
                    <div class="insight-card">
                        <strong>Prompt {i}:</strong> {prompt}
                    </div>
                """, unsafe_allow_html=True)
    
    # Theme-based reflection questions
    st.subheader("Theme Reflection Questions")
    theme_data = st.session_state.db.get_theme_frequency(limit=10)
    
    if theme_data:
        selected_theme = st.selectbox(
            "Select a theme to explore:",
            [t[0] for t in theme_data]
        )
        
        if st.button("Get Reflection Questions"):
            questions = st.session_state.prompt_gen.get_reflection_questions(selected_theme)
            for i, question in enumerate(questions, 1):
                st.markdown(f"""
                    <div class="insight-card">
                        <strong>Question {i}:</strong> {question}
                    </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No themes available yet. Create some journal entries to get personalized prompts.")


def all_entries_page():
    """Page for viewing, editing, and deleting entries."""
    st.title("📝 All Entries")
    
    # Search functionality
    search_term = st.text_input("🔍 Search entries", placeholder="Enter search term...")
    
    # Get entries
    if search_term:
        entries = st.session_state.db.search_entries(search_term)
        st.info(f"Found {len(entries)} entries matching '{search_term}'")
    else:
        entries = st.session_state.db.get_all_entries()
    
    if not entries:
        st.info("No entries found. Create your first entry in the 'New Entry' page!")
        return
    
    # Display entries
    for entry in entries:
        with st.expander(f"📅 {entry['date'][:10]} - {entry['content'][:100]}..."):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Date:** {entry['date']}")
                st.markdown(f"**Content:**\n\n{entry['content']}")
                
                # Show analysis if available
                analysis = st.session_state.db.get_analysis(entry['id'])
                if analysis:
                    display_analysis(analysis)
            
            with col2:
                # Edit button
                if st.button("✏️ Edit", key=f"edit_{entry['id']}"):
                    st.session_state[f"editing_{entry['id']}"] = True
                
                # Delete button
                if st.button("🗑️ Delete", key=f"delete_{entry['id']}"):
                    st.session_state.db.delete_entry(entry['id'])
                    st.success("Entry deleted!")
                    st.rerun()
                
                # Re-analyze button
                if st.button("🔄 Re-analyze", key=f"reanalyze_{entry['id']}"):
                    if st.session_state.analyzer.check_ollama_available():
                        with st.spinner("Analyzing..."):
                            analysis = st.session_state.analyzer.analyze_entry(entry['content'])
                            if analysis:
                                st.session_state.db.add_analysis(
                                    entry['id'],
                                    analysis['emotion'],
                                    analysis['mood_score'],
                                    analysis['themes'],
                                    analysis['highlight']
                                )
                                st.success("Re-analyzed!")
                                st.rerun()
                    else:
                        st.warning("Ollama not available.")
            
            # Edit form
            if st.session_state.get(f"editing_{entry['id']}", False):
                edited_content = st.text_area(
                    "Edit entry:",
                    value=entry['content'],
                    height=200,
                    key=f"edit_content_{entry['id']}"
                )
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("💾 Save", key=f"save_{entry['id']}"):
                        st.session_state.db.update_entry(entry['id'], edited_content)
                        st.session_state[f"editing_{entry['id']}"] = False
                        st.success("Entry updated!")
                        st.rerun()
                
                with col2:
                    if st.button("❌ Cancel", key=f"cancel_{entry['id']}"):
                        st.session_state[f"editing_{entry['id']}"] = False
                        st.rerun()


def settings_page():
    """Settings page for data management."""
    st.title("⚙️ Settings")
    
    st.subheader("Data Export")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 Export to JSON"):
            data = st.session_state.db.export_data()
            json_str = json.dumps(data, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_str,
                file_name=f"journal_export_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("📊 Export to CSV"):
            entries = st.session_state.db.get_all_entries()
            analyses = st.session_state.db.get_all_analyses()
            
            # Create DataFrame
            df_data = []
            for entry in entries:
                analysis = st.session_state.db.get_analysis(entry['id'])
                row = {
                    'id': entry['id'],
                    'date': entry['date'],
                    'content': entry['content'],
                    'emotion': analysis['emotion'] if analysis else None,
                    'mood_score': analysis['mood_score'] if analysis else None,
                    'themes': ', '.join(analysis['themes']) if analysis else None,
                    'highlight': analysis['highlight'] if analysis else None
                }
                df_data.append(row)
            
            df = pd.DataFrame(df_data)
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"journal_export_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    st.subheader("Data Backup & Restore")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾 Create Backup"):
            backup_path = f"journal_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            st.session_state.db.backup_database(backup_path)
            st.success(f"Backup created: {backup_path}")
    
    with col2:
        backup_file = st.file_uploader("Restore from backup", type=['db'])
        if backup_file and st.button("🔄 Restore"):
            # Save uploaded file
            with open("temp_backup.db", "wb") as f:
                f.write(backup_file.getbuffer())
            st.session_state.db.restore_database("temp_backup.db")
            st.success("Database restored!")
            st.rerun()
    
    st.subheader("Database Info")
    entries = st.session_state.db.get_all_entries()
    analyses = st.session_state.db.get_all_analyses()
    
    st.metric("Total Entries", len(entries))
    st.metric("Analyzed Entries", len(analyses))
    
    if st.button("🗑️ Clear All Data (Dangerous!)"):
        st.warning("This will delete all entries. This action cannot be undone!")
        if st.button("⚠️ Confirm Delete All", type="primary"):
            # Delete all entries (cascade will delete analyses)
            for entry in entries:
                st.session_state.db.delete_entry(entry['id'])
            st.success("All data cleared!")
            st.rerun()


def display_analysis(analysis: Dict):
    """Display analysis results in a formatted way."""
    st.markdown("### Analysis Results")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        emotion_emoji = {
            'joy': '😊',
            'sadness': '😢',
            'anxiety': '😰',
            'contentment': '😌',
            'frustration': '😤',
            'neutral': '😐',
            'mixed': '😕'
        }
        emoji = emotion_emoji.get(analysis['emotion'], '😐')
        st.metric("Emotion", f"{emoji} {analysis['emotion'].title()}")
    
    with col2:
        mood_score = analysis['mood_score']
        color = "green" if mood_score > 0 else "red" if mood_score < 0 else "gray"
        st.metric("Mood Score", f"{mood_score:+d}")
    
    with col3:
        st.write("**Themes:**")
        for theme in analysis.get('themes', []):
            st.write(f"- {theme}")
    
    if analysis.get('highlight'):
        st.info(f"💡 **Highlight:** {analysis['highlight']}")


if __name__ == "__main__":
    main()

