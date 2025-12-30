# Journal Analyzer - Technical Documentation

## Table of Contents
1. [Conceptual Overview](#conceptual-overview)
2. [System Architecture](#system-architecture)
3. [Data Flow](#data-flow)
4. [Core Components](#core-components)
5. [AI Analysis Pipeline](#ai-analysis-pipeline)
6. [Pattern Detection & Insights](#pattern-detection--insights)
7. [Database Design](#database-design)
8. [User Interface Architecture](#user-interface-architecture)
9. [Technical Stack Deep Dive](#technical-stack-deep-dive)

---

## Conceptual Overview

### What is Journal Analyzer?

Journal Analyzer is a **personal analytics platform** that combines:
- **Traditional journaling** (text entry, editing, searching)
- **AI-powered sentiment analysis** (emotion detection, mood scoring)
- **Pattern recognition** (trends, correlations, insights)
- **Data visualization** (charts, timelines, heatmaps)

### Core Philosophy

The system operates on the principle that **quantitative analysis of qualitative data** (journal entries) can reveal patterns that humans might miss. By converting free-form text into structured data (emotions, moods, themes), we enable:

1. **Temporal Analysis**: How mood changes over time
2. **Correlational Analysis**: What themes correlate with positive/negative moods
3. **Predictive Insights**: Patterns that might indicate future trends
4. **Reflective Prompts**: AI-generated questions based on detected patterns

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Web Interface                  │
│  (Frontend: Pages, Forms, Visualizations, User Actions)    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Database   │  │  Analyzer   │  │   Insights   │      │
│  │   Manager    │  │   (Ollama)  │  │  Generator   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │Visualizations│  │   Prompts    │  │   Patterns   │      │
│  │  (Plotly)    │  │  Generator   │  │   Detector   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────┬──────────────────────────────────────┘
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
┌──────────────────┐        ┌──────────────────┐
│   SQLite DB      │        │   Ollama API     │
│  (Local Storage) │        │  (Local LLM)     │
└──────────────────┘        └──────────────────┘
```

### Component Interaction Flow

1. **User Input** → Streamlit captures journal entry
2. **Storage** → Database saves entry to SQLite
3. **Analysis** → Analyzer sends entry to Ollama for processing
4. **Structured Data** → Analysis results stored in database
5. **Visualization** → Plotly generates charts from stored data
6. **Insights** → Pattern detection algorithms analyze trends
7. **Display** → Streamlit renders everything to user

---

## Data Flow

### Entry Creation Flow

```
User writes entry
    │
    ▼
[Streamlit Form] → Validates input
    │
    ▼
[Database.add_entry()] → Saves to SQLite
    │
    ├─→ Entry stored in 'entries' table
    │
    ▼
[Analyzer.analyze_entry()] → Sends to Ollama
    │
    ├─→ Creates structured prompt
    ├─→ Calls ollama.chat() API
    ├─→ Parses JSON response
    └─→ Validates & normalizes data
    │
    ▼
[Database.add_analysis()] → Stores results
    │
    ├─→ Emotion, mood_score, themes, highlight
    └─→ Linked to entry via entry_id
    │
    ▼
[UI Updates] → Shows analysis results
```

### Analysis Request Flow

```
User requests analysis
    │
    ▼
[check_ollama_available()] → Verifies Ollama is running
    │
    ├─→ Calls ollama.list()
    ├─→ Checks if 'llama3.2:3b' exists
    └─→ Returns boolean
    │
    ▼
[analyze_entry(entry_text)] → Processes entry
    │
    ├─→ Creates prompt template
    │   └─→ Includes: emotion options, mood scale, format spec
    ├─→ Calls ollama.chat()
    │   ├─→ Model: llama3.2:3b
    │   ├─→ System message: JSON-only instruction
    │   ├─→ User message: Entry + prompt
    │   └─→ Temperature: 0.3 (for consistency)
    ├─→ Receives response
    ├─→ Extracts JSON (handles extra text)
    ├─→ Parses JSON
    └─→ Validates & normalizes
    │
    ▼
[Returns structured dict]
    ├─→ emotion: str
    ├─→ mood_score: int (-5 to 5)
    ├─→ themes: List[str]
    └─→ highlight: str
```

---

## Core Components

### 1. Database Module (`database.py`)

**Purpose**: Manages all data persistence using SQLite.

**Key Classes**:
- `Database`: Main database manager

**Responsibilities**:
- **Schema Management**: Creates tables (entries, analysis, insights, tags)
- **CRUD Operations**: Create, Read, Update, Delete entries
- **Query Operations**: Search, filter, aggregate data
- **Data Export**: JSON/CSV export functionality
- **Backup/Restore**: Database backup management

**Technical Details**:
- Uses `sqlite3.Row` factory for dict-like access
- Implements foreign key constraints (CASCADE deletes)
- Stores JSON arrays as text (themes field)
- Uses ISO format for timestamps

**Key Methods**:
```python
add_entry(date, content) → entry_id
get_analysis(entry_id) → Dict
get_mood_data(days) → List[Dict]
get_theme_frequency(limit) → List[Tuple]
```

### 2. Analyzer Module (`analyzer.py`)

**Purpose**: Interfaces with Ollama to analyze journal entries.

**Key Classes**:
- `JournalAnalyzer`: Main analysis engine

**Responsibilities**:
- **Model Management**: Checks Ollama availability
- **Prompt Engineering**: Creates structured prompts for LLM
- **Response Parsing**: Extracts JSON from LLM responses
- **Error Handling**: Retries, validation, graceful degradation
- **Data Normalization**: Ensures consistent output format

**Technical Details**:
- Uses `ollama` Python library (HTTP client)
- Implements retry logic (3 attempts, 2s delay)
- JSON extraction handles malformed responses
- Validates emotion against allowed list
- Clamps mood_score to -5..5 range

**Prompt Template**:
```
Analyze this journal entry. Respond ONLY with valid JSON:
{
  "emotion": "one primary emotion",
  "mood_score": number between -5 and 5,
  "themes": ["theme1", "theme2", ...],
  "highlight": "one sentence summary"
}
Entry: [user's text]
```

**Why Llama 3.2 3B?**
- Small enough to run locally (2GB)
- Fast inference (~1-3 seconds)
- Good at structured output with proper prompting
- Privacy-preserving (no external API calls)

### 3. Insights Module (`insights.py`)

**Purpose**: Detects patterns and generates insights from analyzed data.

**Key Classes**:
- `InsightGenerator`: Pattern detection engine

**Responsibilities**:
- **Pattern Detection**: Finds correlations and trends
- **Summary Generation**: Weekly/monthly summaries
- **Alert System**: Detects concerning patterns
- **Streak Calculation**: Tracks consecutive mood states

**Pattern Detection Algorithms**:

1. **Theme-Mood Correlation**:
   ```python
   For each theme:
       Collect all mood_scores where theme appears
       Calculate average mood
       If avg > 2: positive_pattern
       If avg < -2: negative_pattern
   ```

2. **Day-of-Week Analysis**:
   ```python
   Group entries by day of week
   Calculate average mood per day
   Compare to overall average
   Flag significant deviations
   ```

3. **Frequency Analysis**:
   ```python
   Count theme occurrences
   Track monthly frequency
   Identify trending topics
   ```

**Alert Types**:
- **Negative Streak**: 5+ consecutive days with mood < 0
- **Missing Entries**: 3+ days without journaling
- **Mood Change**: >3 point shift day-over-day

### 4. Visualizations Module (`visualizations.py`)

**Purpose**: Generates interactive charts using Plotly.

**Key Functions**:
- `create_mood_timeline()`: Line chart over time
- `create_emotion_distribution()`: Bar chart of emotions
- `create_mood_heatmap()`: Day-of-week visualization
- `create_theme_frequency_chart()`: Horizontal bar chart
- `create_theme_timeline()`: Timeline for specific theme

**Technical Details**:
- Uses Plotly for interactive charts
- Converts database data to pandas DataFrames
- Handles empty data gracefully
- Custom color schemes for emotions
- Hover tooltips with detailed info

**Why Plotly?**
- Interactive (zoom, pan, hover)
- Works well with Streamlit
- Professional appearance
- Good performance with moderate data

### 5. Prompts Module (`prompts.py`)

**Purpose**: Generates personalized journal prompts.

**Key Classes**:
- `PromptGenerator`: AI prompt generation

**Strategies**:

1. **Missing Themes**: Prompts for themes not mentioned recently
2. **Follow-up**: Questions about previous concerns
3. **Positive Patterns**: Explores what makes you happy
4. **Reflection**: Deep questions about recurring themes
5. **Time-based**: Context-aware prompts (Monday goals, Friday gratitude)

**Algorithm**:
```python
1. Analyze last N entries
2. Extract themes, emotions, concerns
3. Identify gaps (missing themes)
4. Find patterns (positive/negative)
5. Generate contextual prompts
6. Remove duplicates
7. Return top N prompts
```

### 6. Main Application (`app.py`)

**Purpose**: Streamlit web interface orchestrating all components.

**Architecture**:
- **Session State**: Maintains state across reruns
- **Page Routing**: Sidebar navigation
- **Component Integration**: Connects all modules
- **Error Handling**: User-friendly error messages

**Pages**:

1. **New Entry**:
   - Form for entry creation
   - Auto-save drafts
   - Auto-analysis on save
   - Analysis display

2. **Dashboard**:
   - Mood timeline
   - Emotion distribution
   - Mood heatmap
   - Theme frequency
   - Alerts display

3. **Insights**:
   - Pattern detection results
   - Weekly/monthly summaries
   - Trend analysis

4. **Prompts**:
   - Generated prompts
   - Theme-based questions
   - Reflection prompts

5. **All Entries**:
   - Entry list with search
   - Edit/delete functionality
   - Re-analysis option

6. **Settings**:
   - Data export (JSON/CSV)
   - Backup/restore
   - Database info

---

## AI Analysis Pipeline

### How Ollama Processes Entries

1. **Input**: Raw journal entry text
   ```
   "Today was stressful. Work deadlines are piling up, 
   but I managed to go for a run which helped clear my mind."
   ```

2. **Prompt Construction**:
   - System message: "Respond with JSON only"
   - User message: Structured prompt + entry text
   - Temperature: 0.3 (low for consistency)

3. **LLM Processing**:
   - Llama 3.2 3B processes the text
   - Identifies emotional content
   - Extracts themes
   - Generates mood score
   - Creates summary

4. **Response Parsing**:
   ```json
   {
     "emotion": "anxiety",
     "mood_score": -2,
     "themes": ["work", "stress", "exercise", "health"],
     "highlight": "Work stress is affecting mood, but exercise provides relief"
   }
   ```

5. **Validation**:
   - Emotion in allowed list? ✓
   - Mood score in range? ✓
   - Themes list valid? ✓
   - Normalize and store

### Why This Approach Works

- **Structured Output**: JSON format ensures consistent parsing
- **System Prompt**: Guides LLM to follow format strictly
- **Low Temperature**: Reduces randomness, increases consistency
- **Validation Layer**: Catches and corrects LLM errors
- **Retry Logic**: Handles transient failures

---

## Pattern Detection & Insights

### Pattern Detection Algorithms

#### 1. Theme-Mood Correlation

**Concept**: Identify which themes correlate with positive/negative moods.

**Algorithm**:
```python
theme_mood_map = defaultdict(list)

For each analyzed entry:
    For each theme in entry.themes:
        theme_mood_map[theme].append(entry.mood_score)

For each theme:
    avg_mood = mean(theme_mood_map[theme])
    if avg_mood > 2:
        insight: "Mood improves when mentioning {theme}"
    elif avg_mood < -2:
        insight: "Mood declines when mentioning {theme}"
```

**Example**:
- "exercise" appears in 10 entries
- Average mood when exercise mentioned: +3.2
- Insight: "Your mood improves on days you mention 'exercise'"

#### 2. Temporal Patterns

**Day-of-Week Analysis**:
```python
day_mood_map = defaultdict(list)

For each entry:
    day = entry.date.strftime('%A')
    day_mood_map[day].append(entry.mood_score)

For each day:
    avg_mood = mean(day_mood_map[day])
    overall_avg = mean(all_mood_scores)
    
    if avg_mood < overall_avg - 1:
        insight: "Mood lower on {day}s"
```

**Weekly Trends**:
```python
Split entries into first_half and second_half of week
first_avg = mean(first_half.mood_scores)
second_avg = mean(second_half.mood_scores)

if second_avg > first_avg + 0.5:
    trend = "improving"
elif second_avg < first_avg - 0.5:
    trend = "declining"
else:
    trend = "stable"
```

#### 3. Frequency Analysis

**Theme Tracking**:
```python
theme_counts = Counter(all_themes)
monthly_counts = count_themes_in_current_month()

For top themes:
    total_count = theme_counts[theme]
    monthly_count = monthly_counts[theme]
    insight: "Written about {theme} {total_count} times ({monthly_count} this month)"
```

### Alert System

**Negative Streak Detection**:
```python
streak = 0
For last 7 entries (reverse order):
    if entry.mood_score < 0:
        streak += 1
    else:
        break

if streak >= 5:
    alert: "Negative mood persisted for {streak} days"
```

**Missing Entry Detection**:
```python
last_entry_date = most_recent_entry.date
days_since = (today - last_entry_date).days

if days_since >= 3:
    alert: "Haven't journaled in {days_since} days"
```

---

## Database Design

### Schema Overview

```
entries
├── id (PK)
├── date (TEXT, ISO format)
├── content (TEXT)
├── created_at (TEXT)
└── updated_at (TEXT)

analysis
├── id (PK)
├── entry_id (FK → entries.id)
├── emotion (TEXT)
├── mood_score (INTEGER, -5 to 5)
├── themes (TEXT, JSON array)
├── highlight (TEXT)
└── analyzed_at (TEXT)

insights
├── id (PK)
├── date (TEXT)
├── insight_text (TEXT)
├── insight_type (TEXT)
└── created_at (TEXT)

tags
├── id (PK)
├── entry_id (FK → entries.id)
└── tag (TEXT)
```

### Design Decisions

1. **ISO Date Format**: Stored as TEXT for flexibility, easy sorting
2. **JSON Themes**: Stored as TEXT, parsed when needed (SQLite limitation)
3. **CASCADE Deletes**: Deleting entry automatically deletes analysis
4. **No Normalization**: Simple schema for single-user app
5. **Indexes**: SQLite auto-indexes PRIMARY KEY and FOREIGN KEY

### Query Patterns

**Mood Timeline**:
```sql
SELECT e.date, a.mood_score, a.emotion
FROM analysis a
JOIN entries e ON a.entry_id = e.id
WHERE date(e.date) >= date('now', '-30 days')
ORDER BY e.date ASC
```

**Theme Frequency**:
```sql
SELECT themes FROM analysis
-- Then Python processes JSON arrays
```

**Entries by Theme**:
```sql
SELECT e.*, a.themes
FROM entries e
JOIN analysis a ON e.id = a.entry_id
WHERE a.themes LIKE '%"work"%'
```

---

## User Interface Architecture

### Streamlit Architecture

**Session State Management**:
```python
st.session_state = {
    'db': Database(),
    'analyzer': JournalAnalyzer(),
    'insight_gen': InsightGenerator(),
    'prompt_gen': PromptGenerator(),
    'draft_content': "",
    'dark_mode': False
}
```

**Why Session State?**
- Persists across reruns
- Avoids reinitialization overhead
- Maintains user context

**Page Routing**:
```python
page = st.sidebar.radio("Navigation", [...])
if page == "New Entry":
    new_entry_page()
elif page == "Dashboard":
    dashboard_page()
# etc.
```

### Component Lifecycle

1. **App Start**: Initialize session state
2. **User Action**: Button click, form submit
3. **Streamlit Rerun**: Re-executes script
4. **State Preserved**: Session state maintained
5. **UI Updates**: New content rendered

### Error Handling Strategy

- **Graceful Degradation**: App works without Ollama
- **User-Friendly Messages**: Clear error explanations
- **Retry Logic**: Automatic retries for transient failures
- **Validation**: Input validation before processing

---

## Technical Stack Deep Dive

### Python 3.10+

**Why Python 3.10+?**
- Type hints support (`Dict`, `List`, `Optional`)
- Pattern matching (not used but available)
- Better error messages
- Performance improvements

### SQLite

**Why SQLite?**
- **Zero Configuration**: No server setup
- **File-based**: Easy backup/restore
- **ACID Compliant**: Data integrity
- **Lightweight**: Perfect for single-user app
- **Portable**: Database file can be moved

**Limitations**:
- No JSON type (store as TEXT)
- Single writer (fine for single user)
- No network access (local only)

### Streamlit

**Why Streamlit?**
- **Rapid Development**: Minimal code for web UI
- **Python Native**: No HTML/CSS/JS needed
- **Interactive**: Built-in widgets
- **Auto-rerun**: Reactive updates
- **Deployment**: Easy to share

**How It Works**:
1. Script runs top-to-bottom
2. Widgets create UI elements
3. User interaction triggers rerun
4. Script re-executes with new state
5. UI updates automatically

### Ollama

**What is Ollama?**
- Local LLM runtime
- Runs models on your machine
- HTTP API for interaction
- No internet required

**Architecture**:
```
Ollama Service (Background Process)
    │
    ├─→ Model Storage (~/.ollama/models/)
    ├─→ Inference Engine
    └─→ HTTP API (localhost:11434)
            │
            └─→ Python ollama library (HTTP client)
```

**Why Local?**
- **Privacy**: Data never leaves your machine
- **Speed**: No network latency
- **Cost**: No API fees
- **Offline**: Works without internet

### Plotly

**Why Plotly?**
- **Interactive**: Zoom, pan, hover
- **Professional**: Publication-quality charts
- **Streamlit Integration**: `st.plotly_chart()` works seamlessly
- **Flexible**: Many chart types

**Rendering Flow**:
```
Plotly Figure Object
    │
    ├─→ Converts to JSON
    ├─→ Sends to browser
    └─→ JavaScript renders interactive chart
```

---

## Data Processing Pipeline

### Complete Flow Example

**User writes**: "Had a great day! Finished my project and went hiking with friends."

1. **Storage**:
   ```python
   entry_id = db.add_entry("2025-12-30T13:00:00", "Had a great day!...")
   # Stored in entries table
   ```

2. **Analysis Request**:
   ```python
   analysis = analyzer.analyze_entry(entry_text)
   ```

3. **Ollama Processing**:
   - Prompt sent to llama3.2:3b
   - Model analyzes sentiment, themes
   - Returns JSON response

4. **Response Parsing**:
   ```python
   {
     "emotion": "joy",
     "mood_score": 4,
     "themes": ["work", "achievement", "friends", "nature", "exercise"],
     "highlight": "Completed project and enjoyed outdoor activity with friends"
   }
   ```

5. **Storage**:
   ```python
   db.add_analysis(entry_id, "joy", 4, ["work", ...], "Completed...")
   # Stored in analysis table
   ```

6. **Visualization Update**:
   - Mood timeline adds new point
   - Emotion distribution updates
   - Theme frequency recalculated

7. **Pattern Detection**:
   - Checks if "friends" correlates with positive mood
   - Updates weekly summary
   - Generates insights

---

## Security & Privacy

### Privacy-First Design

1. **Local Storage**: All data on your machine
2. **No External APIs**: Only local Ollama
3. **No Tracking**: No analytics, no telemetry
4. **User Control**: Export/delete anytime

### Data Protection

- **SQLite Encryption**: Can be added (not implemented)
- **Backup System**: User-controlled backups
- **Export Options**: Full data export available

---

## Performance Considerations

### Optimization Strategies

1. **Lazy Loading**: Only load data when needed
2. **Caching**: Streamlit caches expensive operations
3. **Batch Processing**: Process multiple entries efficiently
4. **Database Indexing**: Fast queries on date fields

### Scalability

**Current Limits**:
- Designed for single user
- Handles thousands of entries efficiently
- SQLite performs well up to ~100MB database

**Future Scaling**:
- Could migrate to PostgreSQL for multi-user
- Add pagination for large entry lists
- Implement background job queue for analysis

---

## Future Enhancements

### Potential Improvements

1. **Encryption**: Password-protected entries
2. **Multi-user**: User accounts and authentication
3. **Cloud Sync**: Optional cloud backup
4. **Mobile App**: Native mobile interface
5. **Advanced ML**: Mood prediction models
6. **Export Formats**: PDF reports, email summaries
7. **Calendar View**: Visual calendar of entries
8. **Search**: Full-text search with filters

---

## Conclusion

Journal Analyzer demonstrates how **modern AI tools** (LLMs) can be integrated into **traditional applications** (journaling) to create **powerful personal analytics platforms**. The architecture balances:

- **Simplicity**: Easy to understand and modify
- **Functionality**: Rich feature set
- **Privacy**: Local-first design
- **Performance**: Fast and responsive
- **Extensibility**: Easy to add features

The system transforms unstructured journal entries into structured, analyzable data, enabling users to discover patterns in their emotional and mental states that might otherwise go unnoticed.

---

**Key Takeaways**:

1. **LLMs as Data Processors**: Convert unstructured text to structured data
2. **Local AI**: Privacy-preserving AI without cloud dependencies
3. **Pattern Recognition**: Algorithms can find insights in personal data
4. **Visualization**: Charts make patterns visible and understandable
5. **User-Centric Design**: Features that actually help users understand themselves

This architecture can be adapted for many personal analytics applications beyond journaling.

