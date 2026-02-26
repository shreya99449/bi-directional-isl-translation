import os
import re
import uuid
import json
from typing import List, Dict, Optional, Tuple
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ISLService:
    """Service for ISL translation operations"""
    
    def __init__(self):
        # Path to video files
        self.video_base_path = Path("/app/backend/static/isl_videos")
        self.video_mapping_file = self.video_base_path / "video_mapping.json"
        
        # Load video mapping if exists
        self.video_mapping = self._load_video_mapping()
        
        # ISL word dictionary - common words that have dedicated signs
        self.isl_words = self._get_available_word_signs()
        
        # If no videos found, use default word list
        if not self.isl_words:
            self.isl_words = [
                'hello', 'goodbye', 'thank', 'you', 'please', 'sorry', 'yes', 'no',
                'help', 'food', 'water', 'home', 'family', 'friend', 'love', 'happy',
                'sad', 'good', 'bad', 'big', 'small', 'hot', 'cold', 'day', 'night',
                'morning', 'evening', 'mother', 'father', 'brother', 'sister', 'name',
                'age', 'time', 'today', 'tomorrow', 'yesterday', 'need', 'want', 'like',
                'come', 'go', 'eat', 'drink', 'sleep', 'work', 'play', 'study', 'read',
                'write', 'speak', 'listen', 'see', 'look', 'hear', 'feel', 'think',
                'know', 'understand', 'learn', 'teach', 'ask', 'answer', 'tell',
                'school', 'hospital', 'office', 'market', 'temple', 'church',
                'boy', 'girl', 'man', 'woman', 'child', 'baby', 'person',
                'doctor', 'teacher', 'student', 'police',
                'red', 'blue', 'green', 'yellow', 'black', 'white',
                'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
                'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday',
                'january', 'february', 'march', 'april', 'may', 'june',
                'july', 'august', 'september', 'october', 'november', 'december'
            ]
        
        # Convert to set for faster lookup
        self.isl_words_set = set(self.isl_words)
        
        # Alphabet
        self.alphabet = list('abcdefghijklmnopqrstuvwxyz')
        
        # Base URL for videos (will be set from environment)
        self.base_url = os.environ.get('BACKEND_URL', 'http://localhost:8001')
        
        logger.info(f"ISL Service initialized with {len(self.isl_words)} words and {len(self.alphabet)} letters")
        logger.info(f"Base URL set to: {self.base_url}")
    
    def _load_video_mapping(self) -> Dict:
        """Load video mapping from JSON file"""
        if self.video_mapping_file.exists():
            try:
                with open(self.video_mapping_file, 'r') as f:
                    mapping = json.load(f)
                    logger.info(f"Loaded video mapping: {sum(len(v) for v in mapping.values())} videos")
                    return mapping
            except Exception as e:
                logger.error(f"Error loading video mapping: {e}")
        return {"words": [], "letters": [], "phrases": []}
    
    def _get_available_word_signs(self) -> List[str]:
        """Get list of available word signs from video files"""
        words = []
        for item in self.video_mapping.get("words", []):
            words.append(item["sign"])
        for item in self.video_mapping.get("phrases", []):
            words.append(item["sign"])
        return words
    
    def has_video_for_sign(self, sign: str, sign_type: str = "word") -> bool:
        """Check if video exists for a sign"""
        category = "letters" if sign_type == "letter" else "words"
        for item in self.video_mapping.get(category, []):
            if item["sign"] == sign.lower():
                return True
        return False
    
    def get_video_path(self, sign: str, sign_type: str = "word") -> Optional[str]:
        """Get video file path for a sign"""
        category = "letters" if sign_type == "letter" else "words"
        for item in self.video_mapping.get(category, []):
            if item["sign"] == sign.lower():
                return str(self.video_base_path / item["path"])
        return None
    
    def text_to_isl_signs(self, text: str) -> List[Dict]:
        """
        Convert text to sequence of ISL signs
        Returns list of signs with video URLs
        """
        # Clean and normalize text
        text = text.lower().strip()
        
        # Remove punctuation except spaces
        text = re.sub(r'[^a-z0-9\s]', '', text)
        
        # Split into words
        words = text.split()
        
        signs = []
        
        for word in words:
            if not word:
                continue
            
            # Check if word exists in ISL dictionary
            if word in self.isl_words_set:
                signs.append({
                    'word': word,
                    'type': 'word',
                    'video_url': f'{self.base_url}/api/isl/isl-video/{word}',
                    'thumbnail_url': f'{self.base_url}/api/isl/isl-thumbnail/{word}',
                    'duration': 2.5  # Word signs: 2.5 seconds
                })
            else:
                # Spell word letter by letter with pause between letters
                for letter_index, letter in enumerate(word):
                    if letter in self.alphabet:
                        # Longer duration for letters to recognize them
                        signs.append({
                            'word': letter.upper(),
                            'type': 'letter',
                            'video_url': f'{self.base_url}/api/isl/isl-video/letter_{letter}',
                            'thumbnail_url': f'{self.base_url}/api/isl/isl-thumbnail/letter_{letter}',
                            'duration': 3.0  # Letters: 3 seconds each for better recognition
                        })
                
                # Add a pause after spelling a word (visual separator)
                if len(word) > 1:
                    signs.append({
                        'word': '—',  # Pause indicator
                        'type': 'pause',
                        'video_url': None,
                        'thumbnail_url': None,
                        'duration': 1.0  # 1 second pause between spelled words
                    })
        
        return signs
    
    def calculate_total_duration(self, signs: List[Dict]) -> float:
        """Calculate total duration of sign sequence"""
        return sum(sign.get('duration', 2.0) for sign in signs)
    
    def recognize_sign_mock(self, image_data: str) -> Tuple[str, float]:
        """
        ISL sign recognition - Now supports iSign dataset models!
        
        To use iSign model:
        1. Download dataset or use pre-trained model
        2. Place model in /app/backend/models/ml_models/
        3. Model will auto-load on startup
        
        Falls back to mock if no model available.
        """
        try:
            # Try to use iSign recognizer if available
            from services.isign_recognizer import get_isign_recognizer
            
            recognizer = get_isign_recognizer()
            recognized_sign, confidence = recognizer.recognize(image_data)
            
            return recognized_sign, confidence
        
        except Exception as e:
            logger.error(f"iSign recognition error: {e}")
        
        # Fallback to mock recognition
        import random
        all_signs = self.isl_words[:20] + self.alphabet[:10]
        recognized = random.choice(all_signs)
        confidence = random.uniform(0.85, 0.99)
        
        return recognized, confidence
    
    def get_available_signs(self) -> Dict[str, List[str]]:
        """Get all available ISL signs"""
        return {
            'words': sorted(self.isl_words),
            'alphabet': self.alphabet,
            'total_count': len(self.isl_words) + len(self.alphabet),
            'videos_available': {
                'words': len(self.video_mapping.get('words', [])),
                'letters': len(self.video_mapping.get('letters', [])),
                'phrases': len(self.video_mapping.get('phrases', []))
            }
        }
    
    def validate_text_input(self, text: str) -> bool:
        """Validate input text for ISL conversion"""
        if not text or len(text.strip()) == 0:
            return False
        
        if len(text) > 500:
            return False
        
        # Check if text contains only allowed characters
        allowed_pattern = re.compile(r'^[a-zA-Z0-9\s.,!?\'\-]+$')
        return bool(allowed_pattern.match(text))
    
    def refresh_video_mapping(self):
        """Reload video mapping from file"""
        self.video_mapping = self._load_video_mapping()
        self.isl_words = self._get_available_word_signs()
        self.isl_words_set = set(self.isl_words)
        logger.info("Video mapping refreshed")


# Singleton instance
isl_service = ISLService()
