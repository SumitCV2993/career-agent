from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import asyncio
import uuid
from datetime import datetime, timedelta
import logging
from agent.orchestrator import AgentOrchestrator
from agent.models import UserProfile, TaskSchedule, DailyReport
from agent.database import Database
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="LinkedIn Career Agent API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database and orchestrator
db = Database()
orchestrator = AgentOrchestrator()

# Pydantic models
class UserProfileCreate(BaseModel):
    full_name: str
    email: str
    current_role: str
    skills: List[str]
    experience_years: int
    target_roles: List[str]
    industries: List[str]
    location: str
    linkedin_url: Optional[str] = None
    openai_api_key: str

class LinkedInCredentials(BaseModel):
    username: str
    password: str

class TaskConfig(BaseModel):
    daily_connection_requests: int = Field(20, ge=5, le=50)
    daily_profile_views: int = Field(15, ge=5, le=30)
    daily_job_applications: int = Field(5, ge=1, le=10)
    active_hours_start: int = Field(9, ge=0, le=23)
    active_hours_end: int = Field(18, ge=0, le=23)
    message_personalization_level: str = Field("high", pattern="^(low|medium|high)$")
    target_companies: Optional[List[str]] = None
    exclude_companies: Optional[List[str]] = None

# API Endpoints
@app.post("/api/profile/create")
async def create_profile(profile: UserProfileCreate):
    """Create a new user profile"""
    try:
        user_id = str(uuid.uuid4())
        profile_data = UserProfile(
            user_id=user_id,
            **profile.dict()
        )
        await db.save_profile(profile_data)
        
        # Generate initial career roadmap
        roadmap = await orchestrator.generate_roadmap(profile_data)
        await db.save_roadmap(user_id, roadmap)
        
        return {
            "status": "success",
            "user_id": user_id,
            "message": "Profile created successfully",
            "roadmap": roadmap
        }
    except Exception as e:
        logger.error(f"Error creating profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/auth/linkedin")
async def authenticate_linkedin(
    credentials: LinkedInCredentials,
    background_tasks: BackgroundTasks
):
    """Authenticate LinkedIn account"""
    try:
        # Validate credentials
        session_id = await orchestrator.validate_linkedin_session(
            credentials.username,
            credentials.password
        )
        
        if session_id:
            # Start session monitoring
            background_tasks.add_task(
                orchestrator.monitor_session,
                session_id
            )
            return {
                "status": "success",
                "session_id": session_id,
                "message": "LinkedIn authenticated successfully"
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except Exception as e:
        logger.error(f"LinkedIn auth error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks/configure/{user_id}")
async def configure_tasks(user_id: str, config: TaskConfig):
    """Configure daily task settings"""
    try:
        task_schedule = TaskSchedule(
            user_id=user_id,
            **config.dict()
        )
        await db.save_task_config(user_id, task_schedule)
        
        # Start the automated tasks
        asyncio.create_task(
            orchestrator.start_daily_routine(user_id, task_schedule)
        )
        
        return {
            "status": "success",
            "message": "Tasks configured and started"
        }
    except Exception as e:
        logger.error(f"Error configuring tasks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/reports/daily/{user_id}")
async def get_daily_report(user_id: str, date: Optional[str] = None):
    """Get daily highlights report"""
    try:
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        report = await db.get_daily_report(user_id, date)
        
        if not report:
            # Generate report if not exists
            report = await orchestrator.generate_daily_report(user_id, date)
            await db.save_daily_report(user_id, date, report)
        
        return report
    except Exception as e:
        logger.error(f"Error getting report: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/network/stats/{user_id}")
async def get_network_stats(user_id: str):
    """Get network growth statistics"""
    try:
        stats = await db.get_network_stats(user_id)
        return stats
    except Exception as e:
        logger.error(f"Error getting network stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks/stop/{user_id}")
async def stop_tasks(user_id: str):
    """Stop all automated tasks"""
    try:
        await orchestrator.stop_tasks(user_id)
        return {
            "status": "success",
            "message": "Tasks stopped successfully"
        }
    except Exception as e:
        logger.error(f"Error stopping tasks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)