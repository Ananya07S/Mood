# Quick Start Guide

## Prerequisites Check

1. **Python 3.10+**: Check with `python --version`
2. **Ollama installed**: Check with `ollama --version`
3. **Llama 3.2 3B model**: Check with `ollama list`

## Installation (5 minutes)

```bash
# 1. Navigate to project directory
cd journal_analyzer

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Ensure Ollama is running
# Windows: Check system tray or run ollama in background
# macOS/Linux: ollama serve

# 6. Verify model is installed
ollama pull llama3.2:3b
```

## Running the App

```bash
# Option 1: Using run.py
python run.py

# Option 2: Direct Streamlit command
streamlit run app.py
```

The app will open at `http://localhost:8501`

## First Steps

1. **Create your first entry**: Go to "New Entry" and write something
2. **View dashboard**: Check "Dashboard" to see your mood tracking
3. **Get insights**: Visit "Insights" for pattern detection
4. **Try prompts**: Use "Prompts" for personalized journal suggestions

## Troubleshooting

**Ollama not working?**
- Run `ollama serve` in a separate terminal
- Verify model: `ollama list`
- Check if model name is `llama3.2:3b`

**Import errors?**
- Make sure virtual environment is activated
- Reinstall: `pip install -r requirements.txt`

**Database errors?**
- Check file permissions
- Ensure no other instance is using the database

## Need Help?

See the full [README.md](README.md) for detailed documentation.

