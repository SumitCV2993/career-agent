import asyncio
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
from playwright.async_api import async_playwright, Browser, Page
from openai import OpenAI
import numpy as np
from .models import UserProfile, TaskSchedule, DailyReport, ConnectionRequest
from .database import Database
from .linkedin_automation import LinkedInAutomation
from .ai_analyzer import AIAnalyzer

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    def __init__(self):
        self.db = Database()
        self.linkedin = LinkedInAutomation()
        self.ai = AIAnalyzer()
        self.active_sessions = {}
        self.task_status = {}
        
    async def validate_linkedin_session(self, username: str, password: str) -> Optional[str]:
        """Validate LinkedIn credentials and create session"""
        try:
            session_id = await self.linkedin.authenticate(username, password)
            if session_id:
                self.active_sessions[session_id] = {
                    "username": username,
                    "started_at": datetime.now(),
                    "last_activity": datetime.now(),
                    "is_active": True
                }
            return session_id
        except Exception as e:
            logger.error(f"Session validation failed: {e}")
            return None
    
    async def monitor_session(self, session_id: str):
        """Monitor session health and refresh if needed"""
        while session_id in self.active_sessions:
            try:
                if datetime.now() - self.active_sessions[session_id]["last_activity"] > timedelta(minutes=30):
                    # Session stale, refresh
                    await self.linkedin.refresh_session(session_id)
                    self.active_sessions[session_id]["last_activity"] = datetime.now()
                
                await asyncio.sleep(300)  # Check every 5 minutes
            except Exception as e:
                logger.error(f"Session monitoring error: {e}")
                break
    
    async def generate_roadmap(self, profile: UserProfile) -> Dict:
        """Generate personalized career roadmap"""
        return await self.ai.generate_career_roadmap(profile)
    
    async def start_daily_routine(self, user_id: str, schedule: TaskSchedule):
        """Start the daily automated routine"""
        self.task_status[user_id] = {"is_running": True, "current_tasks": []}
        
        while self.task_status[user_id]["is_running"]:
            try:
                # Check if within active hours
                current_hour = datetime.now().hour
                if schedule.active_hours_start <= current_hour < schedule.active_hours_end:
                    
                    # Execute daily tasks with human-like delays
                    tasks = [
                        self.view_profiles(user_id, schedule.daily_profile_views),
                        self.send_connection_requests(user_id, schedule.daily_connection_requests),
                        self.engage_with_content(user_id, random.randint(5, 10)),
                        self.search_jobs(user_id, schedule.daily_job_applications)
                    ]
                    
                    # Shuffle tasks to appear more human-like
                    random.shuffle(tasks)
                    
                    # Execute tasks with delays
                    for task in tasks:
                        if not self.task_status[user_id]["is_running"]:
                            break
                        
                        await task
                        
                        # Random delay between tasks (5-15 minutes)
                        delay = random.randint(300, 900)
                        logger.info(f"Waiting {delay} seconds before next task...")
                        await asyncio.sleep(delay)
                    
                    # Generate daily report
                    await self.generate_daily_report(user_id, datetime.now().strftime("%Y-%m-%d"))
                    
                    # Wait until next day (with jitter)
                    next_run = self.calculate_next_run_time(schedule)
                    wait_seconds = (next_run - datetime.now()).total_seconds()
                    
                    if wait_seconds > 0:
                        logger.info(f"Next run scheduled in {wait_seconds/3600:.2f} hours")
                        await asyncio.sleep(wait_seconds)
                else:
                    # Outside active hours, check again in 30 minutes
                    await asyncio.sleep(1800)
                    
            except Exception as e:
                logger.error(f"Error in daily routine: {e}")
                await asyncio.sleep(3600)  # Wait an hour before retry
    
    async def view_profiles(self, user_id: str, count: int):
        """View profiles of relevant people"""
        try:
            # Get target profiles from AI analysis
            targets = await self.ai.find_relevant_profiles(user_id, count)
            
            for target in targets[:count]:
                # View profile
                await self.linkedin.view_profile(target['profile_url'])
                
                # Random delay between views (2-5 minutes)
                await asyncio.sleep(random.randint(120, 300))
                
                # Update stats
                await self.db.record_profile_view(user_id, target['profile_id'])
                
            logger.info(f"Viewed {len(targets[:count])} profiles")
            
        except Exception as e:
            logger.error(f"Error viewing profiles: {e}")
    
    async def send_connection_requests(self, user_id: str, count: int):
        """Send personalized connection requests"""
        try:
            # Get potential connections from AI
            candidates = await self.ai.find_connection_candidates(user_id, count * 2)
            
            sent_count = 0
            for candidate in candidates:
                if sent_count >= count:
                    break
                
                # Generate personalized message
                message = await self.ai.generate_connection_message(candidate)
                
                # Send request
                success = await self.linkedin.send_connection_request(
                    candidate['profile_url'],
                    message
                )
                
                if success:
                    sent_count += 1
                    await self.db.record_connection_request(
                        user_id,
                        candidate['profile_id'],
                        message
                    )
                    
                    # Random delay between requests (3-7 minutes)
                    delay = random.randint(180, 420)
                    await asyncio.sleep(delay)
                    
            logger.info(f"Sent {sent_count} connection requests")
            
        except Exception as e:
            logger.error(f"Error sending connection requests: {e}")
    
    async def engage_with_content(self, user_id: str, count: int):
        """Like and comment on relevant posts"""
        try:
            # Get relevant posts
            posts = await self.linkedin.get_feed_posts(count * 2)
            
            engaged = 0
            for post in posts:
                if engaged >= count:
                    break
                
                # Randomly choose engagement type
                engagement_type = random.choices(
                    ['like', 'comment'],
                    weights=[0.7, 0.3]
                )[0]
                
                if engagement_type == 'like':
                    success = await self.linkedin.like_post(post['post_id'])
                else:
                    comment = await self.ai.generate_comment(post)
                    success = await self.linkedin.comment_on_post(post['post_id'], comment)
                
                if success:
                    engaged += 1
                    await self.db.record_engagement(user_id, post['post_id'], engagement_type)
                    
                    # Random delay (1-3 minutes)
                    await asyncio.sleep(random.randint(60, 180))
                    
            logger.info(f"Engaged with {engaged} posts")
            
        except Exception as e:
            logger.error(f"Error engaging with content: {e}")
    
    async def search_jobs(self, user_id: str, count: int):
        """Search and apply for relevant jobs"""
        try:
            # Get user profile for job matching
            profile = await self.db.get_profile(user_id)
            
            # Search for jobs
            jobs = await self.linkedin.search_jobs(
                profile.target_roles,
                profile.location,
                count * 3
            )
            
            applied = 0
            for job in jobs:
                if applied >= count:
                    break
                
                # Check if job is relevant
                relevance = await self.ai.assess_job_relevance(job, profile)
                
                if relevance > 0.7:  # 70% relevance threshold
                    # Save job for later application
                    await self.db.save_job_recommendation(user_id, job, relevance)
                    
                    # Apply if Easy Apply available
                    if job.get('easy_apply'):
                        success = await self.linkedin.easy_apply(job['job_id'])
                        
                        if success:
                            applied += 1
                            await self.db.record_application(user_id, job['job_id'])
                            
                            # Random delay between applications (5-10 minutes)
                            await asyncio.sleep(random.randint(300, 600))
                    
            logger.info(f"Applied to {applied} jobs")
            
        except Exception as e:
            logger.error(f"Error searching jobs: {e}")
    
    async def generate_daily_report(self, user_id: str, date: str) -> DailyReport:
        """Generate comprehensive daily report"""
        try:
            # Gather daily stats
            profile_views = await self.db.get_profile_views(user_id, date)
            connection_requests = await self.db.get_connection_requests(user_id, date)
            engagements = await self.db.get_engagements(user_id, date)
            applications = await self.db.get_applications(user_id, date)
            
            # Get AI-generated insights
            insights = await self.ai.generate_insights(
                profile_views,
                connection_requests,
                engagements,
                applications
            )
            
            # Get job recommendations
            job_recommendations = await self.db.get_job_recommendations(user_id, date)
            
            # Get network growth
            network_growth = await self.linkedin.get_network_growth(user_id)
            
            report = DailyReport(
                user_id=user_id,
                date=date,
                profile_views_viewed=len(profile_views),
                connection_requests_sent=len(connection_requests),
                new_connections=network_growth['new_connections'],
                posts_engaged=len(engagements),
                jobs_applied=len(applications),
                job_recommendations=job_recommendations[:5],  # Top 5
                insights=insights,
                next_steps=await self.ai.generate_next_steps(profile_views, connection_requests)
            )
            
            # Save report
            await self.db.save_daily_report(user_id, date, report.dict())
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            raise
    
    def calculate_next_run_time(self, schedule: TaskSchedule) -> datetime:
        """Calculate next run time with human-like jitter"""
        now = datetime.now()
        tomorrow = now + timedelta(days=1)
        
        # Set to tomorrow at start hour with random minutes
        next_run = tomorrow.replace(
            hour=schedule.active_hours_start,
            minute=random.randint(0, 30),
            second=random.randint(0, 59)
        )
        
        return next_run
    
    async def stop_tasks(self, user_id: str):
        """Stop all tasks for user"""
        if user_id in self.task_status:
            self.task_status[user_id]["is_running"] = False
            self.task_status[user_id]["current_tasks"].clear()
            
            # Clean up sessions
            for session_id in list(self.active_sessions.keys()):
                if session_id in self.active_sessions:
                    await self.linkedin.close_session(session_id)
                    del self.active_sessions[session_id]