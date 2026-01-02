"""
Simple script to run the Journal Analyzer application.
"""

import subprocess
import sys
import os

def main():
    """Run the Streamlit app."""
    # Change to the directory containing app.py
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Run streamlit
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])

if __name__ == "__main__":
    main()

