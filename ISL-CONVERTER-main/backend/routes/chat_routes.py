from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import uuid
from datetime import datetime

from models.chat_models import ChatRequest, ChatResponse, ChatMessage
from services.chatbot_service import chatbot_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["Chat"])

# Get MongoDB client from environment
mongo_url = os.environ.get('MONGO_URL')
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'isl_db')]


@router.post("/send", response_model=ChatResponse)
async def send_chat_message(request: ChatRequest):
    """
    Send a message to the chatbot and get a response
    """
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Get chat history for context
        chat_history_doc = await db.chat_history.find_one({"session_id": session_id})
        chat_history = []
        if chat_history_doc:
            chat_history = chat_history_doc.get('messages', [])
        
        # Save user message to database
        user_message = ChatMessage(
            session_id=session_id,
            role="user",
            content=request.message
        )
        await db.chat_messages.insert_one(user_message.dict())
        
        # Get response from chatbot
        response_text = await chatbot_service.send_message(
            session_id=session_id,
            message=request.message,
            chat_history=chat_history
        )
        
        # Save assistant message to database
        assistant_message = ChatMessage(
            session_id=session_id,
            role="assistant",
            content=response_text
        )
        await db.chat_messages.insert_one(assistant_message.dict())
        
        # Update chat history
        await db.chat_history.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "updated_at": datetime.utcnow()
                },
                "$push": {
                    "messages": {
                        "$each": [
                            user_message.dict(),
                            assistant_message.dict()
                        ]
                    }
                },
                "$setOnInsert": {
                    "created_at": datetime.utcnow()
                }
            },
            upsert=True
        )
        
        return ChatResponse(
            response=response_text,
            session_id=session_id
        )
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str, limit: int = 50):
    """
    Get chat history for a session
    """
    try:
        messages = await db.chat_messages.find(
            {"session_id": session_id}
        ).sort("timestamp", 1).limit(limit).to_list(limit)
        
        return JSONResponse(content={
            "session_id": session_id,
            "messages": messages,
            "count": len(messages)
        })
    
    except Exception as e:
        logger.error(f"Error getting chat history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """
    Clear chat history for a session
    """
    try:
        await db.chat_messages.delete_many({"session_id": session_id})
        await db.chat_history.delete_one({"session_id": session_id})
        
        return JSONResponse(content={
            "message": "Chat history cleared",
            "session_id": session_id
        })
    
    except Exception as e:
        logger.error(f"Error clearing chat history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
