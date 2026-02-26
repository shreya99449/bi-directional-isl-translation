from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime
import uuid


class ISLGesture(BaseModel):
    """ISL Gesture/Sign model"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sign: str  # The word or letter
    type: Literal["word", "letter", "phrase"]
    video_filename: Optional[str] = None  # e.g., "hello.mp4"
    video_url: Optional[str] = None  # Full URL to video
    thumbnail_url: Optional[str] = None
    duration: float = 2.0  # in seconds
    category: str = "general"  # greeting, alphabet, number, etc.
    difficulty: str = "easy"
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class RecognitionRequest(BaseModel):
    """Request for ISL sign recognition"""
    image: str  # base64 encoded image
    session_id: Optional[str] = None
    model_type: Literal["alphabet", "word", "auto"] = "auto"


class RecognitionResponse(BaseModel):
    """Response from ISL sign recognition"""
    recognized_text: str
    confidence: float
    type: str  # alphabet, word, or phrase
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    alternatives: List[dict] = []  # Alternative predictions


class TextToISLRequest(BaseModel):
    """Request for text to ISL conversion"""
    text: str = Field(..., max_length=500)
    language: str = "en"
    session_id: Optional[str] = None


class ISLSign(BaseModel):
    """Individual sign in the sequence"""
    word: str
    type: Literal["word", "letter", "pause"]
    video_url: Optional[str] = None  # Made optional for pause type
    thumbnail_url: Optional[str] = None
    duration: float


class TextToISLResponse(BaseModel):
    """Response for text to ISL conversion"""
    signs: List[ISLSign]
    total_duration: float
    total_signs: int
    session_id: str


class RecognitionHistory(BaseModel):
    """History of ISL recognition sessions"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    recognized_text: str
    confidence: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class TranslationHistory(BaseModel):
    """History of text to ISL translations"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    input_text: str
    signs_count: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)
