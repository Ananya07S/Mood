# 📔 Journal Analyzer

A comprehensive journaling application with AI-powered analysis, mood tracking, and personalized insights. Built with Python, Streamlit, and Ollama (Llama 3.2 3B).

## ✨ Features

### Core Functionality
- **Journal Entry Management**: Create, edit, delete, and search journal entries with Markdown support
- **Auto-save Drafts**: Your work is automatically saved as you type
- **AI-Powered Analysis**: Automatic analysis of each entry using Ollama Llama 3.2 3B model
  - Primary emotion detection (joy, sadness, anxiety, contentment, frustration, neutral, mixed)
  - Mood score (-5 to +5 scale)
  - Theme extraction (3-5 keywords per entry)
  - One-sentence highlight or concern

### Mood Tracking Dashboard
- **Mood Timeline**: Interactive line chart showing mood scores over time
- **Emotion Distribution**: Bar chart of emotion frequency
- **Mood Heatmap**: Visual representation of mood by day of week
- **Mood Streaks**: Track consecutive positive/negative days

### Theme Analysis
- **Word Cloud**: Visual representation of most frequent themes
- **Theme Frequency Chart**: Top 10 recurring themes
- **Theme Timeline**: Track when specific topics appear in your journal
- **Theme-based Entry Filtering**: Click on a theme to see all related entries

### Insights & Patterns
- **Automatic Pattern Detection**: 
  - Mood correlation with themes
  - Day-of-week patterns
  - Theme frequency analysis
- **Weekly Summary Reports**:
  - Average mood for the week
  - Most common emotions
  - Top 3 themes
  - Mood trend (improving/declining/stable)
- **Monthly Summary**: Deeper analysis with best/worst days and emotion distribution

### Personalized Prompts
- **AI-Generated Prompts**: 3-5 personalized prompts based on:
  - Themes that haven't appeared recently
  - Following up on previous concerns
  - Exploring positive patterns
  - Reflection questions about recurring themes
- **Time-based Prompts**: Context-aware prompts based on day of week and month

### Pattern Alerts
- **Negative Mood Streak**: Alert if negative mood persists 5+ consecutive days
- **Missing Entries**: Reminder if you haven't journaled in 3+ days
- **Mood Change Alerts**: Notification for significant mood shifts (>3 points)

### Privacy & Security
- **Local Storage**: All data stored locally in SQLite database
- **No External APIs**: Only communicates with local Ollama instance
- **Data Export**: Export to JSON or CSV
- **Backup & Restore**: Create and restore database backups

## 🚀 Installation

### Prerequisites
- Python 3.10 or higher
- Ollama installed and running
- Llama 3.2 3B model downloaded

### Step 1: Install Ollama

**Windows:**
1. Download Ollama from [https://ollama.ai](https://ollama.ai)
2. Install and run Ollama
3. Verify installation by opening a terminal and running: `ollama --version`

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Download Llama 3.2 3B Model

Open a terminal and run:
```bash
ollama pull llama3.2:3b
```

Verify the model is installed:
```bash
ollama list
```

You should see `llama3.2:3b` in the list.

### Step 3: Install Python Dependencies

1. Navigate to the project directory:
```bash
cd journal_analyzer
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## 📖 Usage

### Starting the Application

1. Ensure Ollama is running:
   - **Windows**: Ollama should be running in the background (check system tray)
   - **macOS/Linux**: Run `ollama serve` in a terminal

2. Start the Streamlit app:
```bash
streamlit run app.py
```

3. The application will open in your default web browser at `http://localhost:8501`

### Creating Your First Entry

1. Navigate to **"New Entry"** in the sidebar
2. Select the date and time (defaults to current)
3. Write your journal entry (Markdown supported)
4. Click **"Save Entry"**
5. The entry will be automatically analyzed if Ollama is available

### Viewing Your Dashboard

1. Click **"Dashboard"** in the sidebar
2. View your mood timeline, emotion distribution, and theme frequency
3. Adjust the time range (30/60/90/180 days) to see different periods

### Getting Insights

1. Navigate to **"Insights"** page
2. View automatically detected patterns
3. Generate weekly or monthly summaries
4. Review alerts and recommendations

### Using Prompts

1. Go to **"Prompts"** page
2. Click **"Generate New Prompts"** for personalized suggestions
3. Select a theme to get reflection questions

### Managing Entries

1. Visit **"All Entries"** to see all your journal entries
2. Use the search bar to find specific entries
3. Click on an entry to expand and view details
4. Use **Edit** or **Delete** buttons to manage entries
5. Use **Re-analyze** to update analysis if needed

### Exporting Data

1. Go to **"Settings"**
2. Click **"Export to JSON"** or **"Export to CSV"**
3. Download your data for backup or analysis

## 🏗️ Project Structure

```
journal_analyzer/
├── app.py                 # Main Streamlit application
├── database.py            # SQLite database operations
├── analyzer.py            # Ollama integration & analysis
├── insights.py            # Pattern detection & insight generation
├── visualizations.py      # Plotly chart generation
├── prompts.py             # Personalized prompt generation
├── requirements.txt       # Python dependencies
├── README.md              # This file
└── .gitignore            # Git ignore rules
```

## 🗄️ Database Schema

### entries
- `id`: Primary key
- `date`: Entry date/time (ISO format)
- `content`: Journal entry text
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

### analysis
- `id`: Primary key
- `entry_id`: Foreign key to entries
- `emotion`: Primary emotion detected
- `mood_score`: Mood score (-5 to +5)
- `themes`: JSON array of themes
- `highlight`: One-sentence summary
- `analyzed_at`: Analysis timestamp

### insights
- `id`: Primary key
- `date`: Insight date
- `insight_text`: Insight content
- `insight_type`: Type of insight
- `created_at`: Creation timestamp

### tags
- `id`: Primary key
- `entry_id`: Foreign key to entries
- `tag`: Tag name

## 🔧 Configuration

### Changing the Model

To use a different Ollama model, edit `analyzer.py`:

```python
def __init__(self, model: str = "llama3.2:3b"):
    self.model = model
```

Change `"llama3.2:3b"` to your preferred model.

### Database Location

By default, the database is stored as `journal_data.db` in the project directory. To change this, modify `database.py`:

```python
def __init__(self, db_path: str = "journal_data.db"):
    self.db_path = db_path
```

## 🐛 Troubleshooting

### Ollama Not Available

**Problem**: Sidebar shows "Ollama not available" warning.

**Solutions**:
1. Ensure Ollama is running: `ollama serve`
2. Verify model is installed: `ollama list`
3. Check if model name matches: `llama3.2:3b`
4. Restart Ollama service

### Analysis Fails

**Problem**: Entries are saved but not analyzed.

**Solutions**:
1. Check Ollama is running and accessible
2. Verify model is downloaded: `ollama pull llama3.2:3b`
3. Check terminal/console for error messages
4. Try re-analyzing from "All Entries" page

### Database Errors

**Problem**: Database-related errors.

**Solutions**:
1. Ensure write permissions in project directory
2. Check if database file is locked (close other instances)
3. Restore from backup if needed (Settings page)

### Import Errors

**Problem**: Module not found errors.

**Solutions**:
1. Ensure you're in the correct directory
2. Activate virtual environment
3. Reinstall dependencies: `pip install -r requirements.txt`

## 📝 Notes

- **Privacy**: All data is stored locally. No data is sent to external servers except your local Ollama instance.
- **Performance**: Analysis may take a few seconds per entry. Be patient!
- **Backup**: Regularly export your data or create backups from the Settings page.
- **Markdown**: You can use Markdown formatting in entries (bold, italic, lists, etc.)

## 🎨 Screenshots

*Screenshots will be added in future updates*

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- AI analysis powered by [Ollama](https://ollama.ai/) and [Llama 3.2](https://llama.meta.com/)
- Visualizations using [Plotly](https://plotly.com/)

## 📧 Support

For issues, questions, or suggestions, please open an issue on the project repository.

---

**Happy Journaling! 📔✨**

