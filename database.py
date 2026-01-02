"""
Database operations for Journal Analyzer application.
Handles SQLite database initialization, CRUD operations, and data queries.
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import os


class Database:
    """Manages SQLite database operations for journal entries and analysis."""
    
    def __init__(self, db_path: str = "journal_data.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Create database tables if they don't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Entries table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        # Analysis table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_id INTEGER NOT NULL,
                emotion TEXT NOT NULL,
                mood_score INTEGER NOT NULL,
                themes TEXT NOT NULL,
                highlight TEXT,
                analyzed_at TEXT NOT NULL,
                FOREIGN KEY (entry_id) REFERENCES entries(id) ON DELETE CASCADE
            )
        """)
        
        # Insights table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                insight_text TEXT NOT NULL,
                insight_type TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        
        # Tags table (for manual categorization)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_id INTEGER NOT NULL,
                tag TEXT NOT NULL,
                FOREIGN KEY (entry_id) REFERENCES entries(id) ON DELETE CASCADE,
                UNIQUE(entry_id, tag)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def add_entry(self, date: str, content: str) -> int:
        """Add a new journal entry. Returns entry ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        
        cursor.execute("""
            INSERT INTO entries (date, content, created_at, updated_at)
            VALUES (?, ?, ?, ?)
        """, (date, content, now, now))
        
        entry_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return entry_id
    
    def update_entry(self, entry_id: int, content: str):
        """Update an existing journal entry."""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        
        cursor.execute("""
            UPDATE entries
            SET content = ?, updated_at = ?
            WHERE id = ?
        """, (content, now, entry_id))
        
        conn.commit()
        conn.close()
    
    def delete_entry(self, entry_id: int):
        """Delete a journal entry and its associated analysis."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        
        conn.commit()
        conn.close()
    
    def get_entry(self, entry_id: int) -> Optional[Dict]:
        """Get a single entry by ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM entries WHERE id = ?", (entry_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_entries(self, limit: Optional[int] = None, order_by: str = "date DESC") -> List[Dict]:
        """Get all entries, optionally limited and ordered."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = f"SELECT * FROM entries ORDER BY {order_by}"
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def search_entries(self, search_term: str) -> List[Dict]:
        """Search entries by content."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM entries
            WHERE content LIKE ?
            ORDER BY date DESC
        """, (f"%{search_term}%",))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def add_analysis(self, entry_id: int, emotion: str, mood_score: int, 
                     themes: List[str], highlight: str):
        """Add analysis results for an entry."""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        
        # Check if analysis already exists
        cursor.execute("SELECT id FROM analysis WHERE entry_id = ?", (entry_id,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing analysis
            cursor.execute("""
                UPDATE analysis
                SET emotion = ?, mood_score = ?, themes = ?, highlight = ?, analyzed_at = ?
                WHERE entry_id = ?
            """, (emotion, mood_score, json.dumps(themes), highlight, now, entry_id))
        else:
            # Insert new analysis
            cursor.execute("""
                INSERT INTO analysis (entry_id, emotion, mood_score, themes, highlight, analyzed_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (entry_id, emotion, mood_score, json.dumps(themes), highlight, now))
        
        conn.commit()
        conn.close()
    
    def get_analysis(self, entry_id: int) -> Optional[Dict]:
        """Get analysis for a specific entry."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM analysis WHERE entry_id = ?", (entry_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            result = dict(row)
            result['themes'] = json.loads(result['themes'])
            return result
        return None
    
    def get_all_analyses(self, limit: Optional[int] = None) -> List[Dict]:
        """Get all analyses with entry information."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT a.*, e.date, e.content
            FROM analysis a
            JOIN entries e ON a.entry_id = e.id
            ORDER BY e.date DESC
        """
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            result = dict(row)
            result['themes'] = json.loads(result['themes'])
            results.append(result)
        
        return results
    
    def get_mood_data(self, days: int = 30) -> List[Dict]:
        """Get mood scores for the last N days."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT e.date, a.mood_score, a.emotion
            FROM analysis a
            JOIN entries e ON a.entry_id = e.id
            WHERE date(e.date) >= date('now', '-' || ? || ' days')
            ORDER BY e.date ASC
        """, (days,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_theme_frequency(self, limit: int = 10) -> List[Tuple[str, int]]:
        """Get most frequent themes."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT themes FROM analysis")
        rows = cursor.fetchall()
        
        theme_counts = {}
        for row in rows:
            themes = json.loads(row['themes'])
            for theme in themes:
                theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
        sorted_themes = sorted(theme_counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_themes[:limit]
    
    def get_entries_by_theme(self, theme: str) -> List[Dict]:
        """Get all entries that contain a specific theme."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT e.*, a.themes
            FROM entries e
            JOIN analysis a ON e.id = a.entry_id
            WHERE a.themes LIKE ?
            ORDER BY e.date DESC
        """, (f'%"{theme}"%',))
        
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            result = dict(row)
            result['themes'] = json.loads(result['themes'])
            results.append(result)
        
        return results
    
    def add_insight(self, date: str, insight_text: str, insight_type: str):
        """Add a generated insight."""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        
        cursor.execute("""
            INSERT INTO insights (date, insight_text, insight_type, created_at)
            VALUES (?, ?, ?, ?)
        """, (date, insight_text, insight_type, now))
        
        conn.commit()
        conn.close()
    
    def get_recent_insights(self, limit: int = 10) -> List[Dict]:
        """Get recent insights."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM insights
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def add_tag(self, entry_id: int, tag: str):
        """Add a tag to an entry."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO tags (entry_id, tag) VALUES (?, ?)", (entry_id, tag))
            conn.commit()
        except sqlite3.IntegrityError:
            # Tag already exists
            pass
        finally:
            conn.close()
    
    def get_entry_tags(self, entry_id: int) -> List[str]:
        """Get all tags for an entry."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT tag FROM tags WHERE entry_id = ?", (entry_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [row['tag'] for row in rows]
    
    def export_data(self) -> Dict:
        """Export all data as dictionary for JSON export."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get all entries with their analyses
        cursor.execute("""
            SELECT e.*, a.emotion, a.mood_score, a.themes, a.highlight
            FROM entries e
            LEFT JOIN analysis a ON e.id = a.entry_id
            ORDER BY e.date DESC
        """)
        
        rows = cursor.fetchall()
        entries = []
        for row in rows:
            entry = dict(row)
            if entry['themes']:
                entry['themes'] = json.loads(entry['themes'])
            entries.append(entry)
        
        # Get insights
        cursor.execute("SELECT * FROM insights ORDER BY created_at DESC")
        insights = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'entries': entries,
            'insights': insights,
            'export_date': datetime.now().isoformat()
        }
    
    def backup_database(self, backup_path: str):
        """Create a backup of the database."""
        import shutil
        shutil.copy2(self.db_path, backup_path)
    
    def restore_database(self, backup_path: str):
        """Restore database from backup."""
        import shutil
        if os.path.exists(backup_path):
            shutil.copy2(backup_path, self.db_path)
            # Reinitialize to ensure schema is correct
            self.init_database()

