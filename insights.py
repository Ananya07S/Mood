"""
Insight generation and pattern detection for journal entries.
Identifies patterns, trends, and generates actionable insights.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import Counter, defaultdict
from database import Database
import statistics


class InsightGenerator:
    """Generates insights and detects patterns from journal data."""
    
    def __init__(self, db: Database):
        """Initialize with database connection."""
        self.db = db
    
    def generate_weekly_summary(self, week_start: Optional[datetime] = None) -> Dict:
        """Generate weekly summary report."""
        if not week_start:
            # Get Monday of current week
            today = datetime.now()
            days_since_monday = today.weekday()
            week_start = today - timedelta(days=days_since_monday)
        
        week_end = week_start + timedelta(days=6)
        week_start_str = week_start.strftime('%Y-%m-%d')
        week_end_str = week_end.strftime('%Y-%m-%d')
        
        # Get all analyses for the week
        analyses = self.db.get_all_analyses()
        week_analyses = [
            a for a in analyses
            if week_start_str <= a['date'] <= week_end_str
        ]
        
        if not week_analyses:
            return {
                'week_start': week_start_str,
                'week_end': week_end_str,
                'message': 'No entries found for this week.'
            }
        
        # Calculate metrics
        mood_scores = [a['mood_score'] for a in week_analyses]
        avg_mood = statistics.mean(mood_scores) if mood_scores else 0
        
        # Most common emotions
        emotions = [a['emotion'] for a in week_analyses]
        emotion_counts = Counter(emotions)
        most_common_emotion = emotion_counts.most_common(1)[0][0] if emotion_counts else 'neutral'
        
        # Top themes
        all_themes = []
        for a in week_analyses:
            all_themes.extend(a.get('themes', []))
        theme_counts = Counter(all_themes)
        top_themes = [theme for theme, count in theme_counts.most_common(3)]
        
        # Mood trend
        if len(mood_scores) >= 2:
            first_half = mood_scores[:len(mood_scores)//2]
            second_half = mood_scores[len(mood_scores)//2:]
            first_avg = statistics.mean(first_half)
            second_avg = statistics.mean(second_half)
            
            if second_avg > first_avg + 0.5:
                trend = 'improving'
            elif second_avg < first_avg - 0.5:
                trend = 'declining'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'week_start': week_start_str,
            'week_end': week_end_str,
            'entry_count': len(week_analyses),
            'average_mood': round(avg_mood, 2),
            'most_common_emotion': most_common_emotion,
            'top_themes': top_themes,
            'mood_trend': trend,
            'mood_scores': mood_scores
        }
    
    def generate_monthly_summary(self, month: Optional[int] = None, year: Optional[int] = None) -> Dict:
        """Generate monthly summary report."""
        if not month or not year:
            now = datetime.now()
            month = now.month
            year = now.year
        
        # Get all analyses for the month
        analyses = self.db.get_all_analyses()
        month_analyses = [
            a for a in analyses
            if datetime.fromisoformat(a['date']).month == month
            and datetime.fromisoformat(a['date']).year == year
        ]
        
        if not month_analyses:
            return {
                'month': month,
                'year': year,
                'message': 'No entries found for this month.'
            }
        
        # Calculate metrics
        mood_scores = [a['mood_score'] for a in month_analyses]
        avg_mood = statistics.mean(mood_scores) if mood_scores else 0
        
        # Emotion distribution
        emotions = [a['emotion'] for a in month_analyses]
        emotion_counts = Counter(emotions)
        
        # Top themes
        all_themes = []
        for a in month_analyses:
            all_themes.extend(a.get('themes', []))
        theme_counts = Counter(all_themes)
        top_themes = [theme for theme, count in theme_counts.most_common(5)]
        
        # Best and worst days
        best_day = max(month_analyses, key=lambda x: x['mood_score'])
        worst_day = min(month_analyses, key=lambda x: x['mood_score'])
        
        return {
            'month': month,
            'year': year,
            'entry_count': len(month_analyses),
            'average_mood': round(avg_mood, 2),
            'emotion_distribution': dict(emotion_counts),
            'top_themes': top_themes,
            'best_day': {
                'date': best_day['date'],
                'mood_score': best_day['mood_score'],
                'highlight': best_day.get('highlight', '')
            },
            'worst_day': {
                'date': worst_day['date'],
                'mood_score': worst_day['mood_score'],
                'highlight': worst_day.get('highlight', '')
            }
        }
    
    def detect_patterns(self) -> List[Dict]:
        """Detect patterns and generate insights."""
        insights = []
        analyses = self.db.get_all_analyses()
        
        if len(analyses) < 3:
            return insights
        
        # Pattern 1: Mood correlation with themes
        theme_mood_map = defaultdict(list)
        for a in analyses:
            for theme in a.get('themes', []):
                theme_mood_map[theme].append(a['mood_score'])
        
        for theme, scores in theme_mood_map.items():
            if len(scores) >= 3:
                avg_mood = statistics.mean(scores)
                if avg_mood > 2:
                    insights.append({
                        'type': 'positive_pattern',
                        'text': f"Your mood improves on days you mention '{theme}' (average mood: {avg_mood:.1f})",
                        'theme': theme
                    })
                elif avg_mood < -2:
                    insights.append({
                        'type': 'negative_pattern',
                        'text': f"Your mood tends to be lower on days you mention '{theme}' (average mood: {avg_mood:.1f})",
                        'theme': theme
                    })
        
        # Pattern 2: Day of week patterns
        day_mood_map = defaultdict(list)
        for a in analyses:
            date_obj = datetime.fromisoformat(a['date'])
            day_name = date_obj.strftime('%A')
            day_mood_map[day_name].append(a['mood_score'])
        
        for day, scores in day_mood_map.items():
            if len(scores) >= 3:
                avg_mood = statistics.mean(scores)
                overall_avg = statistics.mean([a['mood_score'] for a in analyses])
                if avg_mood < overall_avg - 1:
                    insights.append({
                        'type': 'day_pattern',
                        'text': f"Your average mood on {day}s is lower than other days ({avg_mood:.1f} vs {overall_avg:.1f})",
                        'day': day
                    })
        
        # Pattern 3: Theme frequency
        all_themes = []
        for a in analyses:
            all_themes.extend(a.get('themes', []))
        theme_counts = Counter(all_themes)
        
        for theme, count in theme_counts.most_common(5):
            if count >= 3:
                month_count = sum(1 for a in analyses 
                                 if datetime.fromisoformat(a['date']).month == datetime.now().month
                                 and theme in a.get('themes', []))
                insights.append({
                    'type': 'frequency',
                    'text': f"You've written about '{theme}' {count} times total ({month_count} this month)",
                    'theme': theme,
                    'count': count
                })
        
        return insights
    
    def check_alerts(self) -> List[Dict]:
        """Check for pattern alerts (negative streaks, missing entries, etc.)."""
        alerts = []
        analyses = self.db.get_all_analyses()
        
        if not analyses:
            return alerts
        
        # Sort by date
        analyses.sort(key=lambda x: x['date'])
        
        # Alert 1: Negative mood streak (5+ consecutive days)
        negative_streak = 0
        for a in reversed(analyses[-7:]):  # Check last 7 days
            if a['mood_score'] < 0:
                negative_streak += 1
            else:
                negative_streak = 0
            
            if negative_streak >= 5:
                alerts.append({
                    'type': 'negative_streak',
                    'severity': 'high',
                    'text': f'Negative mood persisted for {negative_streak} consecutive days. Consider reaching out for support.',
                    'days': negative_streak
                })
                break
        
        # Alert 2: Missing entries (3+ days without journaling)
        if analyses:
            last_entry_date = datetime.fromisoformat(analyses[-1]['date'])
            days_since_entry = (datetime.now() - last_entry_date).days
            
            if days_since_entry >= 3:
                alerts.append({
                    'type': 'missing_entries',
                    'severity': 'medium',
                    'text': f"You haven't journaled in {days_since_entry} days. Regular journaling helps track patterns.",
                    'days': days_since_entry
                })
        
        # Alert 3: Significant mood changes
        if len(analyses) >= 2:
            recent = analyses[-2:]
            mood_change = recent[1]['mood_score'] - recent[0]['mood_score']
            
            if abs(mood_change) >= 3:
                direction = 'improved' if mood_change > 0 else 'declined'
                alerts.append({
                    'type': 'mood_change',
                    'severity': 'medium',
                    'text': f'Significant mood {direction} detected ({mood_change:+.1f} points day-over-day)',
                    'change': mood_change
                })
        
        return alerts
    
    def get_mood_streak(self) -> Dict:
        """Calculate current mood streak (positive/negative days in a row)."""
        analyses = self.db.get_all_analyses()
        
        if not analyses:
            return {'type': 'none', 'days': 0}
        
        # Sort by date descending
        analyses.sort(key=lambda x: x['date'], reverse=True)
        
        if not analyses:
            return {'type': 'none', 'days': 0}
        
        streak_type = 'positive' if analyses[0]['mood_score'] > 0 else 'negative' if analyses[0]['mood_score'] < 0 else 'neutral'
        streak_days = 1
        
        for i in range(1, len(analyses)):
            current_mood = analyses[i]['mood_score']
            if (streak_type == 'positive' and current_mood > 0) or \
               (streak_type == 'negative' and current_mood < 0) or \
               (streak_type == 'neutral' and current_mood == 0):
                streak_days += 1
            else:
                break
        
        return {
            'type': streak_type,
            'days': streak_days
        }

