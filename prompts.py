"""
Personalized journal prompt generation based on entry patterns and themes.
"""

from datetime import datetime, timedelta
from typing import List, Dict
from collections import Counter
from database import Database


class PromptGenerator:
    """Generates personalized journal prompts based on patterns."""
    
    def __init__(self, db: Database):
        """Initialize with database connection."""
        self.db = db
    
    def generate_prompts(self, count: int = 5) -> List[str]:
        """Generate personalized journal prompts."""
        prompts = []
        analyses = self.db.get_all_analyses()
        entries = self.db.get_all_entries()
        
        if not analyses:
            # Return default prompts if no data
            return self._get_default_prompts()[:count]
        
        # Strategy 1: Prompts based on missing themes
        missing_theme_prompts = self._prompts_for_missing_themes(analyses)
        prompts.extend(missing_theme_prompts)
        
        # Strategy 2: Follow-up prompts on previous concerns
        followup_prompts = self._followup_prompts(analyses)
        prompts.extend(followup_prompts)
        
        # Strategy 3: Explore positive patterns
        positive_prompts = self._positive_pattern_prompts(analyses)
        prompts.extend(positive_prompts)
        
        # Strategy 4: Reflection prompts on recurring themes
        reflection_prompts = self._reflection_prompts(analyses)
        prompts.extend(reflection_prompts)
        
        # Strategy 5: Time-based prompts
        time_prompts = self._time_based_prompts()
        prompts.extend(time_prompts)
        
        # Remove duplicates and return requested count
        unique_prompts = []
        seen = set()
        for prompt in prompts:
            if prompt not in seen:
                unique_prompts.append(prompt)
                seen.add(prompt)
                if len(unique_prompts) >= count:
                    break
        
        # Fill with defaults if needed
        if len(unique_prompts) < count:
            defaults = self._get_default_prompts()
            for default in defaults:
                if default not in seen and len(unique_prompts) < count:
                    unique_prompts.append(default)
        
        return unique_prompts[:count]
    
    def _prompts_for_missing_themes(self, analyses: List[Dict]) -> List[str]:
        """Generate prompts for themes that haven't appeared recently."""
        prompts = []
        
        # Common themes to check
        common_themes = [
            'exercise', 'health', 'family', 'friends', 'hobbies',
            'work', 'goals', 'gratitude', 'creativity', 'learning',
            'nature', 'travel', 'music', 'reading', 'cooking'
        ]
        
        # Get recent themes (last 14 days)
        cutoff_date = (datetime.now() - timedelta(days=14)).isoformat()
        recent_themes = set()
        for a in analyses:
            if a['date'] >= cutoff_date:
                recent_themes.update(t.lower() for t in a.get('themes', []))
        
        # Find missing themes
        missing_themes = [t for t in common_themes if t.lower() not in recent_themes]
        
        for theme in missing_themes[:2]:
            prompts.append(f"What role has {theme} played in your life recently?")
            prompts.append(f"Reflect on your relationship with {theme} this week.")
        
        return prompts
    
    def _followup_prompts(self, analyses: List[Dict]) -> List[str]:
        """Generate prompts to follow up on previous concerns."""
        prompts = []
        
        # Find entries with negative mood or anxiety
        concerns = [
            a for a in analyses[-10:]  # Last 10 entries
            if a['mood_score'] < -1 or a['emotion'] in ['anxiety', 'sadness', 'frustration']
        ]
        
        if concerns:
            latest_concern = concerns[-1]
            highlight = latest_concern.get('highlight', '')
            themes = latest_concern.get('themes', [])
            
            if highlight:
                prompts.append(f"Last time you mentioned: '{highlight}'. How do you feel about this now?")
            
            if themes:
                main_theme = themes[0] if themes else None
                if main_theme:
                    prompts.append(f"You've been thinking about {main_theme} recently. What progress have you made?")
        
        return prompts
    
    def _positive_pattern_prompts(self, analyses: List[Dict]) -> List[str]:
        """Generate prompts to explore positive patterns."""
        prompts = []
        
        # Find entries with positive mood
        positive_entries = [
            a for a in analyses[-20:]
            if a['mood_score'] > 2
        ]
        
        if positive_entries:
            # Find common themes in positive entries
            positive_themes = []
            for a in positive_entries:
                positive_themes.extend(a.get('themes', []))
            
            theme_counts = Counter(positive_themes)
            if theme_counts:
                top_positive_theme = theme_counts.most_common(1)[0][0]
                prompts.append(f"What makes {top_positive_theme} a source of positivity for you?")
                prompts.append(f"How can you incorporate more {top_positive_theme} into your daily life?")
        
        return prompts
    
    def _reflection_prompts(self, analyses: List[Dict]) -> List[str]:
        """Generate reflection prompts on recurring themes."""
        prompts = []
        
        # Find most frequent themes
        all_themes = []
        for a in analyses:
            all_themes.extend(a.get('themes', []))
        
        theme_counts = Counter(all_themes)
        if theme_counts:
            top_theme = theme_counts.most_common(1)[0][0]
            count = theme_counts.most_common(1)[0][1]
            
            if count >= 3:
                prompts.append(f"You've written about {top_theme} {count} times. What patterns do you notice?")
                prompts.append(f"What would you like to change or improve regarding {top_theme}?")
        
        return prompts
    
    def _time_based_prompts(self) -> List[str]:
        """Generate time-based prompts."""
        prompts = []
        day_name = datetime.now().strftime('%A')
        
        if day_name == 'Monday':
            prompts.append("What are your goals and intentions for this week?")
        elif day_name == 'Friday':
            prompts.append("What are you grateful for this week?")
        elif day_name == 'Sunday':
            prompts.append("How would you like next week to be different from this one?")
        
        # Month-based prompts
        month = datetime.now().month
        if month == 1:
            prompts.append("What are your hopes and aspirations for this new year?")
        elif month == 12:
            prompts.append("Reflect on the year that's ending. What are you most proud of?")
        
        return prompts
    
    def _get_default_prompts(self) -> List[str]:
        """Get default prompts when no data is available."""
        return [
            "What are three things you're grateful for today?",
            "Describe a moment today that made you smile.",
            "What challenge did you face today, and how did you handle it?",
            "What are you looking forward to this week?",
            "Reflect on a recent conversation that impacted you.",
            "What did you learn about yourself today?",
            "Describe your current emotional state and what might be influencing it.",
            "What's one thing you'd like to change or improve?",
            "Write about someone who made a difference in your day.",
            "What are your thoughts and feelings right now, without judgment?"
        ]
    
    def get_reflection_questions(self, theme: str) -> List[str]:
        """Get reflection questions about a specific recurring theme."""
        questions = [
            f"What patterns do you notice when you think about {theme}?",
            f"How has your relationship with {theme} changed over time?",
            f"What would you like to change or improve regarding {theme}?",
            f"What positive aspects of {theme} are you grateful for?",
            f"What challenges related to {theme} are you currently facing?",
            f"How does {theme} affect your overall well-being?",
            f"What steps can you take to better manage {theme} in your life?"
        ]
        
        return questions

