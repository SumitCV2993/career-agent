from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class UserProfile(BaseModel):
    user_id: str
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
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class TaskSchedule(BaseModel):
    user_id: str
    daily_connection_requests: int = 20
    daily_profile_views: int = 15
    daily_job_applications: int = 5
    active_hours_start: int = 9
    active_hours_end: int = 18
    message_personalization_level: str = "high"
    target_companies: Optional[List[str]] = None
    exclude_companies: Optional[List[str]] = None
    created_at: datetime = Field(default_factory=datetime.now)

class ConnectionCandidate(BaseModel):
    profile_id: str
    profile_url: str
    name: str
    title: str
    company: str
    industry: str
    relevance_score: float
    connection_reason: str
    shared_interests: List[str] = []

class ConnectionRequest(BaseModel):
    request_id: str
    user_id: str
    target_profile_id: str
    target_name: str
    message: str
    status: str = "pending"  # pending, accepted, rejected
    sent_at: datetime = Field(default_factory=datetime.now)
    accepted_at: Optional[datetime] = None

class ProfileView(BaseModel):
    view_id: str
    user_id: str
    target_profile_id: str
    viewed_at: datetime = Field(default_factory=datetime.now)
    duration_seconds: int

class JobPosting(BaseModel):
    job_id: str
    title: str
    company: str
    location: str
    description: str
    skills_required: List[str]
    posted_date: datetime
    easy_apply: bool = False
    relevance_score: Optional[float] = None

class JobApplication(BaseModel):
    application_id: str
    user_id: str
    job_id: str
    job_title: str
    company: str
    applied_at: datetime = Field(default_factory=datetime.now)
    status: str = "applied"  # applied, viewed, rejected, interviewing

class DailyReport(BaseModel):
    user_id: str
    date: str
    profile_views_viewed: int
    connection_requests_sent: int
    new_connections: int
    posts_engaged: int
    jobs_applied: int
    job_recommendations: List[Dict]
    insights: List[str]
    next_steps: List[str]
    generated_at: datetime = Field(default_factory=datetime.now)

class Engagement(BaseModel):
    engagement_id: str
    user_id: str
    post_id: str
    engagement_type: str  # like, comment
    content: Optional[str] = None
    engaged_at: datetime = Field(default_factory=datetime.now)