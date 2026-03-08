import json
from typing import Optional, List, Dict
from datetime import datetime
import aiosqlite
import asyncio
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = "linkedin_agent.db"):
        self.db_path = db_path
        self.connection = None
        
    async def initialize(self):
        """Initialize database tables"""
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    current_role TEXT NOT NULL,
                    skills TEXT NOT NULL,
                    experience_years INTEGER,
                    target_roles TEXT,
                    industries TEXT,
                    location TEXT,
                    linkedin_url TEXT,
                    openai_api_key TEXT,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                )
            """)
            
            # Task schedules table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS task_schedules (
                    user_id TEXT PRIMARY KEY,
                    daily_connection_requests INTEGER,
                    daily_profile_views INTEGER,
                    daily_job_applications INTEGER,
                    active_hours_start INTEGER,
                    active_hours_end INTEGER,
                    message_personalization_level TEXT,
                    target_companies TEXT,
                    exclude_companies TEXT,
                    created_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Connection requests table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS connection_requests (
                    request_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    target_profile_id TEXT NOT NULL,
                    target_name TEXT,
                    message TEXT,
                    status TEXT,
                    sent_at TIMESTAMP,
                    accepted_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Profile views table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS profile_views (
                    view_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    target_profile_id TEXT NOT NULL,
                    viewed_at TIMESTAMP,
                    duration_seconds INTEGER,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Job applications table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS job_applications (
                    application_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    job_id TEXT NOT NULL,
                    job_title TEXT,
                    company TEXT,
                    applied_at TIMESTAMP,
                    status TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Daily reports table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS daily_reports (
                    report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    report_date TEXT NOT NULL,
                    report_data TEXT NOT NULL,
                    generated_at TIMESTAMP,
                    UNIQUE(user_id, report_date)
                )
            """)
            
            # Job recommendations table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS job_recommendations (
                    recommendation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    job_data TEXT NOT NULL,
                    relevance_score REAL,
                    created_at TIMESTAMP,
                    viewed BOOLEAN DEFAULT 0
                )
            """)
            
            # Engagements table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS engagements (
                    engagement_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    post_id TEXT NOT NULL,
                    engagement_type TEXT,
                    content TEXT,
                    engaged_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            await db.commit()
    
    async def save_profile(self, profile):
        """Save user profile"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO users 
                (user_id, full_name, email, current_role, skills, experience_years, 
                 target_roles, industries, location, linkedin_url, openai_api_key, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                profile.user_id,
                profile.full_name,
                profile.email,
                profile.current_role,
                json.dumps(profile.skills),
                profile.experience_years,
                json.dumps(profile.target_roles),
                json.dumps(profile.industries),
                profile.location,
                profile.linkedin_url,
                profile.openai_api_key,
                profile.created_at.isoformat() if profile.created_at else datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def get_profile(self, user_id: str):
        """Get user profile"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return {
                        'user_id': row[0],
                        'full_name': row[1],
                        'email': row[2],
                        'current_role': row[3],
                        'skills': json.loads(row[4]),
                        'experience_years': row[5],
                        'target_roles': json.loads(row[6]),
                        'industries': json.loads(row[7]),
                        'location': row[8],
                        'linkedin_url': row[9],
                        'openai_api_key': row[10]
                    }
                return None
    
    async def save_roadmap(self, user_id: str, roadmap: Dict):
        """Save career roadmap"""
        # This could be stored in a separate table or as JSON in users table
        # For now, we'll just log it
        logger.info(f"Roadmap saved for user {user_id}")
    
    async def save_task_config(self, user_id: str, schedule):
        """Save task configuration"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO task_schedules 
                (user_id, daily_connection_requests, daily_profile_views, daily_job_applications,
                 active_hours_start, active_hours_end, message_personalization_level,
                 target_companies, exclude_companies, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                schedule.user_id,
                schedule.daily_connection_requests,
                schedule.daily_profile_views,
                schedule.daily_job_applications,
                schedule.active_hours_start,
                schedule.active_hours_end,
                schedule.message_personalization_level,
                json.dumps(schedule.target_companies) if schedule.target_companies else None,
                json.dumps(schedule.exclude_companies) if schedule.exclude_companies else None,
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def get_daily_report(self, user_id: str, date: str) -> Optional[Dict]:
        """Get daily report for specific date"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT report_data FROM daily_reports WHERE user_id = ? AND report_date = ?",
                (user_id, date)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return json.loads(row[0])
                return None
    
    async def save_daily_report(self, user_id: str, date: str, report_data: Dict):
        """Save daily report"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO daily_reports (user_id, report_date, report_data, generated_at)
                VALUES (?, ?, ?, ?)
            """, (
                user_id,
                date,
                json.dumps(report_data),
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def record_connection_request(self, user_id: str, target_profile_id: str, message: str):
        """Record a connection request"""
        import uuid
        request_id = str(uuid.uuid4())
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO connection_requests 
                (request_id, user_id, target_profile_id, message, status, sent_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                request_id,
                user_id,
                target_profile_id,
                message,
                'pending',
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def record_profile_view(self, user_id: str, target_profile_id: str):
        """Record a profile view"""
        import uuid
        view_id = str(uuid.uuid4())
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO profile_views (view_id, user_id, target_profile_id, viewed_at, duration_seconds)
                VALUES (?, ?, ?, ?, ?)
            """, (
                view_id,
                user_id,
                target_profile_id,
                datetime.now().isoformat(),
                60  # Default duration
            ))
            await db.commit()
    
    async def record_application(self, user_id: str, job_id: str):
        """Record a job application"""
        import uuid
        application_id = str(uuid.uuid4())
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO job_applications (application_id, user_id, job_id, applied_at, status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                application_id,
                user_id,
                job_id,
                datetime.now().isoformat(),
                'applied'
            ))
            await db.commit()
    
    async def record_engagement(self, user_id: str, post_id: str, engagement_type: str):
        """Record an engagement"""
        import uuid
        engagement_id = str(uuid.uuid4())
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO engagements (engagement_id, user_id, post_id, engagement_type, engaged_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                engagement_id,
                user_id,
                post_id,
                engagement_type,
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def save_job_recommendation(self, user_id: str, job: Dict, relevance: float):
        """Save a job recommendation"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO job_recommendations (user_id, job_data, relevance_score, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                user_id,
                json.dumps(job),
                relevance,
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def get_job_recommendations(self, user_id: str, date: str) -> List[Dict]:
        """Get job recommendations for a date"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT job_data FROM job_recommendations WHERE user_id = ? AND date(created_at) = date(?) ORDER BY relevance_score DESC LIMIT 10",
                (user_id, date)
            ) as cursor:
                rows = await cursor.fetchall()
                return [json.loads(row[0]) for row in rows]
    
    async def get_connection_requests(self, user_id: str, date: str) -> List[Dict]:
        """Get connection requests for a date"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT * FROM connection_requests WHERE user_id = ? AND date(sent_at) = date(?)",
                (user_id, date)
            ) as cursor:
                rows = await cursor.fetchall()
                return [{
                    'request_id': row[0],
                    'user_id': row[1],
                    'target_profile_id': row[2],
                    'target_name': row[3],
                    'message': row[4],
                    'status': row[5],
                    'sent_at': row[6]
                } for row in rows]
    
    async def get_profile_views(self, user_id: str, date: str) -> List[Dict]:
        """Get profile views for a date"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT * FROM profile_views WHERE user_id = ? AND date(viewed_at) = date(?)",
                (user_id, date)
            ) as cursor:
                rows = await cursor.fetchall()
                return [{
                    'view_id': row[0],
                    'user_id': row[1],
                    'target_profile_id': row[2],
                    'viewed_at': row[3],
                    'duration_seconds': row[4]
                } for row in rows]
    
    async def get_applications(self, user_id: str, date: str) -> List[Dict]:
        """Get job applications for a date"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT * FROM job_applications WHERE user_id = ? AND date(applied_at) = date(?)",
                (user_id, date)
            ) as cursor:
                rows = await cursor.fetchall()
                return [{
                    'application_id': row[0],
                    'user_id': row[1],
                    'job_id': row[2],
                    'job_title': row[3],
                    'company': row[4],
                    'applied_at': row[5],
                    'status': row[6]
                } for row in rows]
    
    async def get_engagements(self, user_id: str, date: str) -> List[Dict]:
        """Get engagements for a date"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT * FROM engagements WHERE user_id = ? AND date(engaged_at) = date(?)",
                (user_id, date)
            ) as cursor:
                rows = await cursor.fetchall()
                return [{
                    'engagement_id': row[0],
                    'user_id': row[1],
                    'post_id': row[2],
                    'engagement_type': row[3],
                    'content': row[4],
                    'engaged_at': row[5]
                } for row in rows]
    
    async def get_network_stats(self, user_id: str) -> Dict:
        """Get network statistics"""
        async with aiosqlite.connect(self.db_path) as db:
            # Get total connections
            async with db.execute(
                "SELECT COUNT(*) FROM connection_requests WHERE user_id = ? AND status = 'accepted'",
                (user_id,)
            ) as cursor:
                total_connections = (await cursor.fetchone())[0]
            
            # Get pending requests
            async with db.execute(
                "SELECT COUNT(*) FROM connection_requests WHERE user_id = ? AND status = 'pending'",
                (user_id,)
            ) as cursor:
                pending_requests = (await cursor.fetchone())[0]
            
            # Get this week's new connections
            async with db.execute(
                "SELECT COUNT(*) FROM connection_requests WHERE user_id = ? AND status = 'accepted' AND accepted_at >= date('now', '-7 days')",
                (user_id,)
            ) as cursor:
                weekly_new = (await cursor.fetchone())[0]
            
            return {
                'total_connections': total_connections,
                'pending_requests': pending_requests,
                'weekly_new': weekly_new
            }