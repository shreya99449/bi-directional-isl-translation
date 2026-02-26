from fastapi import APIRouter, HTTPException, Path as FastAPIPath, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from motor.motor_asyncio import AsyncIOMotorClient
import os
import uuid
import logging
from pathlib import Path
import io
from datetime import datetime
import shutil

from models.isl_models import (
    RecognitionRequest,
    RecognitionResponse,
    TextToISLRequest,
    TextToISLResponse,
    ISLSign,
    RecognitionHistory,
    TranslationHistory
)
from services.isl_service import isl_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/isl", tags=["ISL"])

# Get MongoDB client from environment
mongo_url = os.environ.get('MONGO_URL')
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'isl_db')]


@router.post("/text-to-isl", response_model=TextToISLResponse)
async def convert_text_to_isl(request: TextToISLRequest):
    """
    Convert text to ISL sign sequence
    """
    try:
        # Validate input
        if not isl_service.validate_text_input(request.text):
            raise HTTPException(
                status_code=400,
                detail="Invalid text input. Please use only letters, numbers, and basic punctuation."
            )
        
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Convert text to ISL signs
        signs_data = isl_service.text_to_isl_signs(request.text)
        
        # Calculate total duration
        total_duration = isl_service.calculate_total_duration(signs_data)
        
        # Convert to response model
        signs = [ISLSign(**sign) for sign in signs_data]
        
        # Save to history
        history = TranslationHistory(
            session_id=session_id,
            input_text=request.text,
            signs_count=len(signs)
        )
        await db.translation_history.insert_one(history.dict())
        
        return TextToISLResponse(
            signs=signs,
            total_duration=total_duration,
            total_signs=len(signs),
            session_id=session_id
        )
    
    except Exception as e:
        logger.error(f"Error in text-to-isl conversion: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/recognize-sign", response_model=RecognitionResponse)
async def recognize_isl_sign(request: RecognitionRequest):
    """
    Recognize ISL sign from image
    Currently using mock recognition - will be replaced with actual ML model
    """
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Perform recognition (currently mock)
        recognized_text, confidence = isl_service.recognize_sign_mock(request.image)
        
        # Determine type
        sign_type = "alphabet" if len(recognized_text) == 1 else "word"
        
        # Save to history
        history = RecognitionHistory(
            session_id=session_id,
            recognized_text=recognized_text,
            confidence=confidence
        )
        await db.recognition_history.insert_one(history.dict())
        
        return RecognitionResponse(
            recognized_text=recognized_text,
            confidence=confidence,
            type=sign_type,
            alternatives=[]
        )
    
    except Exception as e:
        logger.error(f"Error in sign recognition: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/isl-video/{sign_name}")
async def get_isl_video(sign_name: str = FastAPIPath(..., description="Name of the ISL sign")):
    """
    Serve ISL sign video file
    """
    try:
        # Determine if it's a letter or word
        sign_type = "letter" if sign_name.startswith("letter_") else "word"
        actual_sign = sign_name.replace("letter_", "") if sign_type == "letter" else sign_name
        
        # Try to get actual video file
        video_path = isl_service.get_video_path(actual_sign, sign_type)
        
        if video_path and Path(video_path).exists():
            # Serve actual video file
            return FileResponse(
                video_path,
                media_type="video/mp4",
                headers={"Cache-Control": "public, max-age=3600"}
            )
        else:
            # Return placeholder SVG if video not found
            svg_content = f'''<svg width="400" height="300" xmlns="http://www.w3.org/2000/svg">
                <rect width="400" height="300" fill="#1e293b"/>
                <text x="200" y="130" font-family="Arial" font-size="48" fill="#60a5fa" text-anchor="middle">✋</text>
                <text x="200" y="180" font-family="Arial" font-size="24" fill="#94a3b8" text-anchor="middle">{sign_name.replace('_', ' ').upper()}</text>
                <text x="200" y="210" font-family="Arial" font-size="14" fill="#64748b" text-anchor="middle">ISL Sign Animation</text>
                <text x="200" y="280" font-family="Arial" font-size="12" fill="#475569" text-anchor="middle">Video not yet available - Add to /backend/static/isl_videos/</text>
            </svg>'''
            
            return StreamingResponse(
                io.BytesIO(svg_content.encode()),
                media_type="image/svg+xml",
                headers={"Cache-Control": "public, max-age=3600"}
            )
    
    except Exception as e:
        logger.error(f"Error serving video: {str(e)}")
        raise HTTPException(status_code=404, detail="Video not found")


@router.get("/isl-thumbnail/{sign_name}")
async def get_isl_thumbnail(sign_name: str = FastAPIPath(..., description="Name of the ISL sign")):
    """
    Serve ISL sign thumbnail image
    """
    try:
        # Create a simple placeholder SVG thumbnail
        svg_content = f'''<svg width="200" height="150" xmlns="http://www.w3.org/2000/svg">
            <rect width="200" height="150" fill="#334155"/>
            <text x="100" y="70" font-family="Arial" font-size="36" fill="#60a5fa" text-anchor="middle">✋</text>
            <text x="100" y="110" font-family="Arial" font-size="14" fill="#cbd5e1" text-anchor="middle">{sign_name.replace('_', ' ')}</text>
        </svg>'''
        
        return StreamingResponse(
            io.BytesIO(svg_content.encode()),
            media_type="image/svg+xml",
            headers={"Cache-Control": "public, max-age=3600"}
        )
    
    except Exception as e:
        logger.error(f"Error serving thumbnail: {str(e)}")
        raise HTTPException(status_code=404, detail="Thumbnail not found")


@router.get("/available-signs")
async def get_available_signs():
    """
    Get list of all available ISL signs
    """
    try:
        signs = isl_service.get_available_signs()
        return JSONResponse(content=signs)
    
    except Exception as e:
        logger.error(f"Error getting available signs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/recognition")
async def get_recognition_history(session_id: str = None, limit: int = 50):
    """
    Get recognition history
    """
    try:
        query = {}
        if session_id:
            query['session_id'] = session_id
        
        history = await db.recognition_history.find(query).sort('timestamp', -1).limit(limit).to_list(limit)
        return JSONResponse(content={'history': history, 'count': len(history)})
    
    except Exception as e:
        logger.error(f"Error getting recognition history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/translation")
async def get_translation_history(session_id: str = None, limit: int = 50):
    """
    Get translation history
    """
    try:
        query = {}
        if session_id:
            query['session_id'] = session_id
        
        history = await db.translation_history.find(query).sort('timestamp', -1).limit(limit).to_list(limit)
        return JSONResponse(content={'history': history, 'count': len(history)})
    
    except Exception as e:
        logger.error(f"Error getting translation history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_isl_stats():
    """
    Get ISL service statistics
    """
    try:
        recognition_count = await db.recognition_history.count_documents({})
        translation_count = await db.translation_history.count_documents({})
        
        signs_info = isl_service.get_available_signs()
        
        return JSONResponse(content={
            'total_recognitions': recognition_count,
            'total_translations': translation_count,
            'available_words': len(signs_info['words']),
            'available_letters': len(signs_info['alphabet']),
            'total_signs': signs_info['total_count'],
            'videos_available': signs_info['videos_available']
        })
    
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refresh-mapping")
async def refresh_video_mapping():
    """
    Refresh video mapping from filesystem
    Useful after adding new video files
    """
    try:
        # Run the scan script to regenerate mapping
        import subprocess
        result = subprocess.run(
            ["python", "/app/backend/scripts/download_isl_videos.py"],
            capture_output=True,
            text=True
        )
        
        # Refresh the service
        isl_service.refresh_video_mapping()
        signs_info = isl_service.get_available_signs()
        
        return JSONResponse(content={
            'message': 'Video mapping refreshed successfully',
            'videos_available': signs_info['videos_available'],
            'total_signs': signs_info['total_count']
        })
    
    except Exception as e:
        logger.error(f"Error refreshing mapping: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-video")
async def upload_video(file: UploadFile = File(...), category: str = Form("words")):
    """
    Upload ISL video file
    Category: words, letters, or phrases
    """
    try:
        # Validate file type
        if not file.content_type or "video" not in file.content_type:
            raise HTTPException(status_code=400, detail="File must be a video")
        
        # Validate category
        if category not in ["words", "letters", "phrases"]:
            raise HTTPException(status_code=400, detail="Invalid category")
        
        # Create category directory if it doesn't exist
        video_dir = Path("/app/backend/static/isl_videos") / category
        video_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file
        file_path = video_dir / file.filename.lower()
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Uploaded video: {file.filename} to category: {category}")
        
        return JSONResponse(content={
            "message": "Video uploaded successfully",
            "filename": file.filename,
            "category": category,
            "path": str(file_path.relative_to(Path("/app/backend/static/isl_videos")))
        })
    
    except Exception as e:
        logger.error(f"Error uploading video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
