"""
Ollama integration for journal entry analysis.
Handles communication with Ollama API and JSON response parsing.
"""

import ollama
import json
import time
from typing import Dict, Optional, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JournalAnalyzer:
    """Analyzes journal entries using Ollama Llama 3.2 3B model."""
    
    def __init__(self, model: str = "llama3.2:3b"):
        """Initialize analyzer with specified model."""
        self.model = model
        self.max_retries = 3
        self.retry_delay = 2
    
    def check_ollama_available(self) -> bool:
        """Check if Ollama is running and model is available."""
        try:
            models_response = ollama.list()
            # Handle different response formats
            if hasattr(models_response, 'models'):
                # Response is a ListResponse object with .models attribute
                model_list = models_response.models
                model_names = [m.model if hasattr(m, 'model') else str(m) for m in model_list]
            elif isinstance(models_response, dict):
                # Older format: dict with 'models' key
                model_list = models_response.get('models', [])
                model_names = [m['name'] if isinstance(m, dict) else (m.model if hasattr(m, 'model') else str(m)) for m in model_list]
            else:
                # Direct list of Model objects
                model_names = [m.model if hasattr(m, 'model') else str(m) for m in models_response]
            return self.model in model_names
        except Exception as e:
            logger.error(f"Error checking Ollama: {e}")
            return False
    
    def analyze_entry(self, entry_text: str) -> Optional[Dict]:
        """
        Analyze a journal entry and extract emotion, mood score, themes, and highlight.
        
        Returns:
            Dict with keys: emotion, mood_score, themes, highlight
            None if analysis fails
        """
        if not entry_text or not entry_text.strip():
            return None
        
        prompt = self._create_analysis_prompt(entry_text)
        
        for attempt in range(self.max_retries):
            try:
                response = ollama.chat(
                    model=self.model,
                    messages=[
                        {
                            'role': 'system',
                            'content': 'You are a journal analysis assistant. Always respond with valid JSON only, no additional text.'
                        },
                        {
                            'role': 'user',
                            'content': prompt
                        }
                    ],
                    options={
                        'temperature': 0.3,  # Lower temperature for more consistent JSON
                        'num_predict': 200
                    }
                )
                
                response_text = response['message']['content'].strip()
                
                # Try to extract JSON from response (in case there's extra text)
                json_text = self._extract_json(response_text)
                
                if json_text:
                    analysis = json.loads(json_text)
                    return self._validate_and_normalize(analysis)
                
            except json.JSONDecodeError as e:
                logger.warning(f"JSON decode error on attempt {attempt + 1}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
            except Exception as e:
                logger.error(f"Error analyzing entry (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
        
        return None
    
    def _create_analysis_prompt(self, entry_text: str) -> str:
        """Create the analysis prompt for Ollama."""
        return f"""Analyze this journal entry. Respond ONLY with valid JSON in this exact format:

{{
  "emotion": "one primary emotion from: joy, sadness, anxiety, contentment, frustration, neutral, mixed",
  "mood_score": number between -5 and 5,
  "themes": ["theme1", "theme2", "theme3", "theme4", "theme5"],
  "highlight": "one sentence summary or key concern"
}}

Entry: {entry_text}"""
    
    def _extract_json(self, text: str) -> Optional[str]:
        """Extract JSON from response text, handling cases where there's extra text."""
        text = text.strip()
        
        # Try to find JSON object
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            json_text = text[start_idx:end_idx + 1]
            return json_text
        
        # If no braces found, try parsing the whole text
        try:
            json.loads(text)
            return text
        except:
            return None
    
    def _validate_and_normalize(self, analysis: Dict) -> Dict:
        """Validate and normalize analysis results."""
        # Validate emotion
        valid_emotions = ['joy', 'sadness', 'anxiety', 'contentment', 'frustration', 'neutral', 'mixed']
        emotion = analysis.get('emotion', 'neutral').lower()
        if emotion not in valid_emotions:
            emotion = 'neutral'
        
        # Validate mood_score
        mood_score = analysis.get('mood_score', 0)
        try:
            mood_score = int(mood_score)
            mood_score = max(-5, min(5, mood_score))  # Clamp to -5 to 5
        except (ValueError, TypeError):
            mood_score = 0
        
        # Validate themes
        themes = analysis.get('themes', [])
        if not isinstance(themes, list):
            themes = []
        themes = [str(t).strip() for t in themes if t][:5]  # Max 5 themes
        
        # Validate highlight
        highlight = analysis.get('highlight', '')
        if not isinstance(highlight, str):
            highlight = str(highlight)
        highlight = highlight.strip()
        
        return {
            'emotion': emotion,
            'mood_score': mood_score,
            'themes': themes,
            'highlight': highlight
        }
    
    def batch_analyze(self, entries: List[Dict], progress_callback=None) -> List[Dict]:
        """
        Analyze multiple entries with progress tracking.
        
        Args:
            entries: List of dicts with 'id' and 'content' keys
            progress_callback: Optional function(id, result) called after each analysis
        
        Returns:
            List of analysis results
        """
        results = []
        
        for entry in entries:
            result = self.analyze_entry(entry.get('content', ''))
            if result:
                result['entry_id'] = entry.get('id')
                results.append(result)
            
            if progress_callback:
                progress_callback(entry.get('id'), result)
        
        return results

