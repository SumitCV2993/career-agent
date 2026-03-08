from openai import OpenAI
from typing import List, Dict, Optional
import json
import logging
from .models import UserProfile, ConnectionCandidate, JobPosting

logger = logging.getLogger(__name__)

class AIAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        self.client = OpenAI(api_key=api_key)
        
    async def generate_career_roadmap(self, profile: UserProfile) -> Dict:
        """Generate personalized career roadmap"""
        try:
            prompt = f"""
            Create a detailed 6-month career roadmap for a {profile.current_role} with {profile.experience_years} years of experience.
            
            Current Skills: {', '.join(profile.skills)}
            Target Roles: {', '.join(profile.target_roles)}
            Industries: {', '.join(profile.industries)}
            Location: {profile.location}
            
            Provide a JSON response with:
            1. skill_gaps: List of skills to learn
            2. learning_resources: Recommended courses/certifications
            3. networking_targets: Types of people to connect with
            4. job_search_strategy: Timeline and approach
            5. monthly_milestones: Key achievements for each month
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert career coach specializing in tech careers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error generating roadmap: {e}")
            return self._get_default_roadmap(profile)
    
    async def find_relevant_profiles(self, user_id: str, count: int) -> List[Dict]:
        """Find relevant profiles to view"""
        try:
            # In production, this would query LinkedIn based on user's interests
            # For now, return mock data
            mock_profiles = [
                {
                    'profile_id': f'profile_{i}',
                    'profile_url': f'https://www.linkedin.com/in/profile{i}',
                    'name': f'Professional {i}',
                    'title': 'Senior Software Engineer',
                    'relevance_score': 0.85
                }
                for i in range(count)
            ]
            
            return mock_profiles
            
        except Exception as e:
            logger.error(f"Error finding profiles: {e}")
            return []
    
    async def find_connection_candidates(self, user_id: str, count: int) -> List[ConnectionCandidate]:
        """Find potential connections"""
        try:
            # Get user profile for targeting
            profile = await self._get_user_profile(user_id)
            
            # Generate connection candidates based on profile
            candidates = []
            roles = [
                "Engineering Manager", "Tech Lead", "Senior Developer",
                "Hiring Manager", "Recruiter", "CTO"
            ]
            
            for i in range(count):
                role = roles[i % len(roles)]
                candidates.append(
                    ConnectionCandidate(
                        profile_id=f'candidate_{i}',
                        profile_url=f'https://www.linkedin.com/in/candidate{i}',
                        name=f'Candidate {i}',
                        title=f'{role} at Tech Company',
                        company=f'Company {i}',
                        industry=profile.industries[i % len(profile.industries)],
                        relevance_score=0.7 + (i * 0.05),
                        connection_reason=f"Works in {profile.industries[i % len(profile.industries)]} industry",
                        shared_interests=["Tech", "Innovation", "Software Development"]
                    )
                )
            
            return candidates
            
        except Exception as e:
            logger.error(f"Error finding connection candidates: {e}")
            return []
    
    async def generate_connection_message(self, candidate: ConnectionCandidate) -> str:
        """Generate personalized connection message"""
        try:
            prompt = f"""
            Generate a personalized LinkedIn connection request message for:
            
            Name: {candidate.name}
            Title: {candidate.title}
            Company: {candidate.company}
            Industry: {candidate.industry}
            
            Connection Reason: {candidate.connection_reason}
            
            The message should:
            - Be professional and friendly
            - Reference their work/industry
            - Explain why you want to connect
            - Be under 300 characters
            
            Do not use placeholders like [Name]. Write a complete message.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a professional networking assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=150
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating message: {e}")
            return f"Hi {candidate.name.split()[0]}, I came across your profile and was impressed by your work in {candidate.industry}. I'd love to connect and learn more about your experience at {candidate.company}."
    
    async def generate_comment(self, post: Dict) -> str:
        """Generate a thoughtful comment on a post"""
        try:
            # In production, this would analyze the post content
            comments = [
                "Great insights! Thanks for sharing.",
                "This is really valuable information. Appreciate you posting this.",
                "Interesting perspective. I've been following this trend closely.",
                "Thanks for highlighting this. It's an important topic in our field.",
                "Really well said. This resonates with my experience."
            ]
            
            import random
            return random.choice(comments)
            
        except Exception as e:
            logger.error(f"Error generating comment: {e}")
            return "Great post! Thanks for sharing."
    
    async def assess_job_relevance(self, job: Dict, profile: UserProfile) -> float:
        """Assess how relevant a job is to the user"""
        try:
            prompt = f"""
            Rate the relevance of this job for the candidate on a scale of 0 to 1.
            
            Job:
            Title: {job.get('title', 'Unknown')}
            Company: {job.get('company', 'Unknown')}
            
            Candidate:
            Current Role: {profile.current_role}
            Skills: {', '.join(profile.skills)}
            Target Roles: {', '.join(profile.target_roles)}
            
            Return only a number between 0 and 1.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a job matching expert. Return only a number."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=10
            )
            
            score = float(response.choices[0].message.content.strip())
            return min(max(score, 0), 1)  # Clamp between 0 and 1
            
        except Exception as e:
            logger.error(f"Error assessing job relevance: {e}")
            return 0.5
    
    async def generate_insights(self, profile_views: List, connections: List, engagements: List, applications: List) -> List[str]:
        """Generate insights from daily activity"""
        try:
            insights = []
            
            # Analyze profile views
            if len(profile_views) > 20:
                insights.append("Your profile is getting good visibility. Consider updating your headline to capture more attention.")
            elif len(profile_views) < 5:
                insights.append("Profile views are low. Try engaging with more content to increase visibility.")
            
            # Analyze connections
            if len(connections) > 10:
                insights.append("Great networking day! Your connection requests are being well-received.")
            
            # Analyze applications
            if len(applications) > 3:
                insights.append("You've applied to several jobs. Follow up with hiring managers on LinkedIn.")
            
            # Add default insights if none generated
            if not insights:
                insights = [
                    "Consistent activity helps build your professional brand.",
                    "Consider sharing industry insights to establish thought leadership.",
                    "Engage with content from your target companies to get noticed."
                ]
            
            return insights
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return ["Continue building your network consistently."]
    
    async def generate_next_steps(self, profile_views: List, connections: List) -> List[str]:
        """Generate recommended next steps"""
        try:
            steps = [
                "Send follow-up messages to new connections",
                "Share a post about your recent learnings",
                "Research target companies for deeper engagement",
                "Update your skills section with recent technologies",
                "Join relevant LinkedIn groups in your industry"
            ]
            
            # Customize based on activity
            import random
            return random.sample(steps, min(3, len(steps)))
            
        except Exception as e:
            logger.error(f"Error generating next steps: {e}")
            return ["Continue daily networking activities"]
    
    def _get_default_roadmap(self, profile: UserProfile) -> Dict:
        """Provide default roadmap if AI fails"""
        return {
            "skill_gaps": ["System Design", "Cloud Architecture", "Leadership"],
            "learning_resources": [
                "AWS Certification",
                "System Design Interview Course",
                "Technical Leadership Workshops"
            ],
            "networking_targets": [
                "Tech Leads in your industry",
                "Engineering Managers",
                "Technical Recruiters"
            ],
            "job_search_strategy": "Focus on companies in your target industries. Apply to 3-5 jobs per week while networking.",
            "monthly_milestones": [
                "Month 1: Update profile and start networking",
                "Month 2: Begin skill development",
                "Month 3: Start applying to target companies",
                "Month 4: Interview preparation",
                "Month 5: Active interviews",
                "Month 6: Offer evaluation and decision"
            ]
        }
    
    async def _get_user_profile(self, user_id: str) -> UserProfile:
        """Get user profile from database"""
        # This would query your database
        # Return a default profile for now
        return UserProfile(
            user_id=user_id,
            full_name="Test User",
            email="test@example.com",
            current_role="Software Engineer",
            skills=["Python", "JavaScript", "React"],
            experience_years=5,
            target_roles=["Senior Software Engineer", "Tech Lead"],
            industries=["Technology", "Finance"],
            location="San Francisco",
            openai_api_key=""
        )