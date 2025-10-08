from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
import json
from datetime import datetime
import uuid
import base64
import os
import hashlib
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from database import db
from models import Job, JobCreate, JobStatus
from auth_routes import auth_router
from lava_routes import lava_router
from auth import require_user
from config import CORS_ORIGINS
from logging_config import setup_logging, RequestLoggerMiddleware

# Configure structured logging for Grafana/Loki
logger = setup_logging()

class SomeActionRequest(BaseModel):
    param1: str

# Image models are now defined in models.py

app = FastAPI(title="Thumbnail Editor API")

# Add request logging middleware
app.add_middleware(RequestLoggerMiddleware)

# Constants for image storage
STATIC_DIR = Path(__file__).parent / "static"
IMAGES_DIR = STATIC_DIR / "images"
MAX_IMAGE_SIZE = 50 * 1024 * 1024  # 50MB limit
ALLOWED_IMAGE_TYPES = {'image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'}

# Ensure directories exist
STATIC_DIR.mkdir(exist_ok=True)
IMAGES_DIR.mkdir(exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# Include auth routes
app.include_router(auth_router, prefix="/api")

# Include lava webhook routes
app.include_router(lava_router, prefix="/api")

@app.on_event("startup")
async def startup():
    logger.info("Starting backend service", extra={"operation": "startup"})
    await db.connect()
    logger.info("Database connected", extra={"operation": "startup"})

@app.on_event("shutdown")
async def shutdown():
    logger.info("Shutting down backend service", extra={"operation": "shutdown"})
    await db.disconnect()
    logger.info("Database disconnected", extra={"operation": "shutdown"})

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# Credits validation helper function
async def validate_user_credits(user_id: int, operation_name: str):
    """Validate that user has sufficient credits for an operation"""
    try:
        # Get total credits for the user
        total_credits = await db.get_user_total_credits(user_id)
        
        # Count non-failed jobs (these consume credits)
        non_failed_jobs_count = await db.count_user_non_failed_jobs(user_id)
        
        # Calculate remaining credits
        remaining_credits = total_credits - non_failed_jobs_count
        
        logger.info(f"Credits check for user {user_id}: total={total_credits}, used={non_failed_jobs_count}, remaining={remaining_credits}")
        
        if remaining_credits <= 0:
            logger.warning(f"Insufficient credits for user {user_id}: {remaining_credits} remaining for {operation_name}")
            raise HTTPException(
                status_code=402,  # Payment Required
                detail=f"Insufficient credits. You have {remaining_credits} credits remaining but need 1 credit for {operation_name}"
            )
            
        return remaining_credits
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validating credits for user {user_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Unable to validate credits")

@app.post("/api/jobs/some-action", response_model=Job)
async def some_action(request: SomeActionRequest, user = Depends(require_user)):
    """Does some action"""
    try:
        # Validate user has sufficient credits before submitting job
        await validate_user_credits(user["id"], "some action")

        # Create job record in database
        job_id = str(uuid.uuid4())
        job_create = JobCreate(
            type="some_action",
            user_id=user["id"],
            input_data={
                "param1": request.param1
            }
        )
        
        created_job = await db.create_job(job_id, job_create)
        
        logger.info(
            "Some action job created",
            extra={
                "job_id": job_id,
                "user_id": user["id"],
                "job_type": "some_action"
            }
        )
        return created_job
        
    except Exception as e:
        logger.error(f"Some action job failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/jobs/{job_id}/status", response_model=Job)
async def get_job_status(job_id: str):
    """Get the status of a submitted job"""
    try:
        job = await db.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return job
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job status for {job_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/jobs/{job_id}/poll")
async def poll_job_status(job_id: str):
    try:
        # 1. Get job from database
        job = await db.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        updated_job = await db.update_job_status(job.id, JobStatus.COMPLETED, dict(test="text"))
        
        # 2. Check if job is already completed
        if updated_job.status in [JobStatus.COMPLETED, JobStatus.FAILED]:
            return {
                "job_id": updated_job.id,
                "status": updated_job.status.value,
                "result_data": updated_job.result_data,
                "error_message": updated_job.error_message,
                "message": "Job already completed"
            }
        
        return {
            "job_id": updated_job.id,
            "status": updated_job.status.value,
            "result_data": updated_job.result_data,
            "error_message": updated_job.error_message,
            "queue_position": updated_job.queue_position,
            "message": f"Job status updated to {updated_job.status.value}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error polling job {job_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/credits/remaining")
async def get_remaining_credits(user = Depends(require_user)):
    """Get the remaining credits for the authenticated user"""
    try:
        user_id = user["id"]
        
        # Get total credits for the user
        total_credits = await db.get_user_total_credits(user_id)
        
        # Count non-failed jobs (these consume credits)
        non_failed_jobs_count = await db.count_user_non_failed_jobs(user_id)
        
        # Calculate remaining credits
        remaining_credits = total_credits - non_failed_jobs_count
        
        return {
            "remaining_credits": remaining_credits
        }
        
    except Exception as e:
        logger.error(f"Error calculating remaining credits for user {user.get('id', 'unknown')}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
