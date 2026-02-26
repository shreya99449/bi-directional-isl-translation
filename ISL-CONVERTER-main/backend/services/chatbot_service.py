import os
import logging
from typing import List, Dict
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

logger = logging.getLogger(__name__)


class ChatbotService:
    """Service for managing ISL chatbot conversations"""
    
    def __init__(self):
        self.api_key = os.getenv('EMERGENT_LLM_KEY', '')
        
        if not self.api_key:
            logger.warning("EMERGENT_LLM_KEY not found in environment")
        
        # System message with context about Beyond ISL app
        self.system_message = """You are an AI assistant for Beyond, an Indian Sign Language (ISL) translator application.

Your role is to help users understand:
1. Indian Sign Language (ISL) - history, importance, usage, learning tips
2. Beyond app features:
   - ISL to Text: Camera-based sign recognition that converts ISL gestures to text
   - Text to ISL: Converts typed or spoken text into animated ISL sign videos
   - 151+ ISL signs available (125 words, 26 letters)
   - Playback speed controls (0.5x, 1x, 1.5x)
   - Letter signs show for 3 seconds each for easy recognition
3. ISL education and accessibility
4. Tips for learning and practicing ISL
5. How to use the Beyond app effectively

Be helpful, concise, and encouraging. If asked about technical issues, guide users to appropriate solutions.
Always be respectful and supportive of the deaf and hard-of-hearing community."""
    
    def create_chat_instance(self, session_id: str) -> LlmChat:
        """Create a new LlmChat instance for a session"""
        chat = LlmChat(
            api_key=self.api_key,
            session_id=session_id,
            system_message=self.system_message
        )
        # Use GPT-4o-mini for faster responses and lower cost
        chat.with_model("openai", "gpt-4o-mini")
        return chat
    
    async def send_message(self, session_id: str, message: str, chat_history: List[Dict] = None) -> str:
        """Send a message and get response"""
        try:
            # Create new chat instance for this request
            chat = self.create_chat_instance(session_id)
            
            # If there's chat history, restore context
            # (Note: LlmChat maintains its own history per session)
            
            # Send user message
            user_message = UserMessage(text=message)
            response = await chat.send_message(user_message)
            
            return response
        
        except Exception as e:
            logger.error(f"Error in chatbot service: {str(e)}")
            return f"I apologize, but I encountered an error. Please try again. Error: {str(e)}"


# Singleton instance
chatbot_service = ChatbotService()
