"""
AI-Powered Job Matching Service
Uses Gemini AI to analyze job descriptions and match them with candidate profiles
"""

import os
import json
from typing import Dict, List, Optional
from config import Config

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class AIMatchingService:
    """
    AI-powered job matching service using Gemini AI.
    Analyzes job descriptions and candidate profiles to provide intelligent matching.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or Config.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
        self.model = None
        
        if self.api_key and GEMINI_AVAILABLE:
            try:
                genai.configure(api_key=self.api_key)
                # Use gemini-1.5-pro or fallback to gemini-pro
                try:
                    self.model = genai.GenerativeModel('gemini-1.5-pro')
                except:
                    self.model = genai.GenerativeModel('gemini-pro')
            except Exception as e:
                print(f"[AIMatchingService] Failed to initialize Gemini: {e}")
                self.model = None

    def is_configured(self) -> bool:
        """Check if AI matching is available"""
        return self.model is not None

    def analyze_job_match(
        self,
        candidate_profile: Dict,
        job: Dict,
    ) -> Dict:
        """
        Use AI to analyze how well a job matches a candidate profile.
        
        Args:
            candidate_profile: Candidate profile with skills, scores, CTC, etc.
            job: Job dictionary with title, description, requirements, etc.
            
        Returns:
            Dictionary with AI analysis including:
            - match_score: Overall match score (0-100)
            - reasoning: AI explanation of the match
            - strengths: What makes this a good match
            - concerns: Potential issues or gaps
            - recommendations: Suggestions for the candidate
        """
        if not self.is_configured():
            # Fallback to rule-based matching
            return self._fallback_match(candidate_profile, job)

        try:
            prompt = self._build_analysis_prompt(candidate_profile, job)
            response = self.model.generate_content(prompt)
            
            # Parse AI response
            analysis = self._parse_ai_response(response.text)
            return analysis
        except Exception as e:
            print(f"[AIMatchingService] Error in AI analysis: {e}")
            return self._fallback_match(candidate_profile, job)

    def batch_analyze_jobs(
        self,
        candidate_profile: Dict,
        jobs: List[Dict],
        limit: int = 10,
    ) -> List[Dict]:
        """
        Analyze multiple jobs and return sorted by match score.
        
        Args:
            candidate_profile: Candidate profile
            jobs: List of job dictionaries
            limit: Maximum number of jobs to analyze
            
        Returns:
            List of jobs with AI analysis, sorted by match score
        """
        analyzed_jobs = []
        
        for job in jobs[:limit]:
            analysis = self.analyze_job_match(candidate_profile, job)
            job_with_analysis = {
                **job,
                **analysis,
            }
            analyzed_jobs.append(job_with_analysis)
        
        # Sort by match score
        analyzed_jobs.sort(key=lambda x: x.get('match_score', 0), reverse=True)
        return analyzed_jobs

    def _build_analysis_prompt(self, candidate_profile: Dict, job: Dict) -> str:
        """Build prompt for Gemini AI analysis"""
        candidate_skills = candidate_profile.get('skills', {})
        skill_names = [skill for skill, score in candidate_skills.items() if score >= 60]
        expected_ctc = candidate_profile.get('expected_ctc')
        current_ctc = candidate_profile.get('current_ctc')
        
        prompt = f"""Analyze how well this job matches the candidate profile and provide a detailed assessment.

CANDIDATE PROFILE:
- Skills: {', '.join(skill_names) if skill_names else 'None specified'}
- Skill Scores: {json.dumps({k: v for k, v in candidate_skills.items() if v >= 60}, indent=2)}
- Expected CTC: {expected_ctc} LPA (if specified)
- Current CTC: {current_ctc} LPA (if specified)
- Overall Score: {candidate_profile.get('overall_score', 0)}%

JOB DETAILS:
- Title: {job.get('title', 'N/A')}
- Company: {job.get('company', 'N/A')}
- Location: {job.get('location', 'N/A')}
- Salary Range: {job.get('salary_range', 'Not specified')}
- Required Skills: {', '.join(job.get('required_skills', []))}
- Description: {job.get('description', '')[:500]}...

Please provide a JSON response with the following structure:
{{
    "match_score": <number between 0-100>,
    "reasoning": "<brief explanation of why this score>",
    "strengths": ["<strength 1>", "<strength 2>", ...],
    "concerns": ["<concern 1>", "<concern 2>", ...],
    "recommendations": ["<recommendation 1>", "<recommendation 2>", ...],
    "skill_match_percentage": <percentage of required skills matched>,
    "salary_match": "<excellent/good/fair/poor>",
    "overall_fit": "<excellent/good/fair/poor>"
}}

Consider:
1. Skill alignment (how many required skills does the candidate have?)
2. Skill proficiency (are the candidate's skill scores sufficient?)
3. Salary expectations vs job offering
4. Experience level match
5. Location preferences (if applicable)
6. Career growth potential

Return ONLY valid JSON, no additional text."""
        
        return prompt

    def _parse_ai_response(self, response_text: str) -> Dict:
        """Parse AI response into structured format"""
        try:
            # Clean response (remove markdown code blocks if present)
            text = response_text.strip()
            if text.startswith('```json'):
                text = text[7:]
            if text.startswith('```'):
                text = text[3:]
            if text.endswith('```'):
                text = text[:-3]
            text = text.strip()
            
            # Parse JSON
            analysis = json.loads(text)
            
            # Ensure all required fields
            return {
                'match_score': analysis.get('match_score', 0),
                'reasoning': analysis.get('reasoning', 'Analysis completed'),
                'strengths': analysis.get('strengths', []),
                'concerns': analysis.get('concerns', []),
                'recommendations': analysis.get('recommendations', []),
                'skill_match_percentage': analysis.get('skill_match_percentage', 0),
                'salary_match': analysis.get('salary_match', 'unknown'),
                'overall_fit': analysis.get('overall_fit', 'fair'),
            }
        except Exception as e:
            print(f"[AIMatchingService] Error parsing AI response: {e}")
            return self._fallback_match({}, {})

    def _fallback_match(self, candidate_profile: Dict, job: Dict) -> Dict:
        """Fallback rule-based matching when AI is not available"""
        candidate_skills = candidate_profile.get('skills', {})
        skill_names = [skill for skill, score in candidate_skills.items() if score >= 60]
        required_skills = job.get('required_skills', [])
        
        # Calculate skill match
        if required_skills:
            matched = set(skill_names) & set(required_skills)
            skill_match_pct = (len(matched) / len(required_skills)) * 100
            matched_list = list(matched)
        else:
            skill_match_pct = 50  # Neutral if no skills specified
            matched_list = []
            matched = set()
        
        # Calculate overall match score
        match_score = skill_match_pct * 0.7  # 70% weight on skills
        
        # Add salary match if available
        expected_ctc = candidate_profile.get('expected_ctc')
        salary_min = job.get('salary_min')
        salary_max = job.get('salary_max')
        
        if expected_ctc and salary_min and salary_max:
            if salary_min <= expected_ctc <= salary_max:
                match_score += 30  # Perfect salary match
            else:
                # Partial credit for close matches
                diff = min(abs(expected_ctc - salary_min), abs(expected_ctc - salary_max))
                salary_bonus = max(0, 30 - (diff * 2))
                match_score += salary_bonus
        
        match_score = min(100, match_score)
        
        # Build reasoning and lists safely
        if required_skills:
            reasoning = f'Rule-based matching: {len(matched)}/{len(required_skills)} skills matched'
            strengths = [f"Has {skill}" for skill in matched_list[:3]]
            concerns = [f"Missing {skill}" for skill in set(required_skills) - set(skill_names)][:3]
        else:
            reasoning = 'Rule-based matching: No required skills specified'
            strengths = ['General match based on job title']
            concerns = []
        
        return {
            'match_score': round(match_score, 2),
            'reasoning': reasoning,
            'strengths': strengths,
            'concerns': concerns,
            'recommendations': ['Consider improving missing skills', 'Review salary expectations'],
            'skill_match_percentage': round(skill_match_pct, 2),
            'salary_match': 'good' if expected_ctc and salary_min and salary_max and salary_min <= expected_ctc <= salary_max else 'unknown',
            'overall_fit': 'excellent' if match_score >= 80 else 'good' if match_score >= 60 else 'fair',
        }

