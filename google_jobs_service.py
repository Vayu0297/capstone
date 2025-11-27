"""
Google Jobs API Service
Fetches job listings from Google Jobs Search API
"""

import os
import requests
from typing import Dict, List, Optional, Tuple
import json

GOOGLE_JOBS_API_URL = "https://www.googleapis.com/customsearch/v1"


class GoogleJobsService:
    """
    Service to interact with Google Jobs Search API.
    
    Google Jobs can be accessed via:
    1. Custom Search API (requires API key and Custom Search Engine ID)
    2. SerpAPI (third-party service)
    3. Web scraping (not recommended for production)
    
    This implementation uses Custom Search API approach.
    """

    def __init__(self, api_key: Optional[str] = None, search_engine_id: Optional[str] = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.search_engine_id = search_engine_id or os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        # Alternative: Use SerpAPI if available
        self.serpapi_key = os.getenv("SERPAPI_KEY")

    def is_configured(self) -> bool:
        """Check if service is configured with API keys"""
        return bool((self.api_key and self.search_engine_id) or self.serpapi_key)

    def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        salary_min: Optional[float] = None,
        salary_max: Optional[float] = None,
        experience_level: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict]:
        """
        Search for jobs using Google Jobs API.
        
        Args:
            query: Job title or keyword to search for
            location: Location string (city, region, etc.)
            salary_min: Minimum salary in LPA
            salary_max: Maximum salary in LPA
            experience_level: Experience level filter
            limit: Maximum number of results to return
            
        Returns:
            List of job dictionaries from Google Jobs
        """
        if not self.is_configured():
            return []

        # Try SerpAPI first if available (more reliable for Google Jobs)
        if self.serpapi_key:
            return self._search_via_serpapi(query, location, salary_min, salary_max, experience_level, limit)
        
        # Fallback to Custom Search API
        if self.api_key and self.search_engine_id:
            return self._search_via_custom_search(query, location, limit)
        
        return []

    def _search_via_serpapi(
        self,
        query: str,
        location: Optional[str],
        salary_min: Optional[float],
        salary_max: Optional[float],
        experience_level: Optional[str],
        limit: int,
    ) -> List[Dict]:
        """Search jobs using SerpAPI (recommended for Google Jobs)"""
        try:
            params = {
                "api_key": self.serpapi_key,
                "engine": "google_jobs",
                "q": query,
                "num": limit,
            }
            
            if location:
                params["location"] = location
            
            if salary_min:
                params["salary_min"] = int(salary_min * 100000)  # Convert to annual
            if salary_max:
                params["salary_max"] = int(salary_max * 100000)
            
            response = requests.get("https://serpapi.com/search", params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            jobs = data.get("jobs_results", [])
            return [self._map_google_job(job) for job in jobs[:limit]]
        except Exception as exc:
            print(f"[GoogleJobsService] Error fetching jobs via SerpAPI: {exc}")
            return []

    def _search_via_custom_search(
        self,
        query: str,
        location: Optional[str],
        limit: int,
    ) -> List[Dict]:
        """Search jobs using Google Custom Search API"""
        try:
            # Build search query
            search_query = f"{query} jobs"
            if location:
                search_query += f" in {location}"
            
            params = {
                "key": self.api_key,
                "cx": self.search_engine_id,
                "q": search_query,
                "num": min(limit, 10),  # Custom Search API max is 10 per request
            }
            
            response = requests.get(GOOGLE_JOBS_API_URL, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            items = data.get("items", [])
            jobs = []
            for item in items[:limit]:
                # Map Custom Search results to job format
                job = {
                    "title": item.get("title", "").replace(" - Google Jobs", ""),
                    "company": self._extract_company_from_title(item.get("title", "")),
                    "description": item.get("snippet", ""),
                    "location": location or "Not specified",
                    "job_url": item.get("link", ""),
                    "source": "google_jobs",
                    "required_skills": [],
                    "salary_range": None,
                    "salary_min": None,
                    "salary_max": None,
                    "experience_years": 2,  # Default
                }
                jobs.append(job)
            
            return jobs
        except Exception as exc:
            print(f"[GoogleJobsService] Error fetching jobs via Custom Search: {exc}")
            return []

    def _map_google_job(self, job: Dict) -> Dict:
        """Map Google Jobs API response to application job structure"""
        salary_min, salary_max = self._extract_salary(job)
        
        return {
            "title": job.get("title", ""),
            "company": job.get("company_name", ""),
            "description": job.get("description", ""),
            "location": job.get("location", ""),
            "experience_years": self._estimate_experience(job),
            "salary_range": job.get("salary", {}).get("display") if job.get("salary") else None,
            "salary_min": salary_min,
            "salary_max": salary_max,
            "job_url": job.get("apply_options", [{}])[0].get("link") if job.get("apply_options") else job.get("related_links", [{}])[0].get("link") if job.get("related_links") else None,
            "source": "google_jobs",
            "required_skills": self._extract_skills(job),
        }

    def _extract_salary(self, job: Dict) -> Tuple[Optional[float], Optional[float]]:
        """Extract salary range from Google Jobs data"""
        salary_data = job.get("salary")
        if not salary_data:
            return None, None
        
        # Google Jobs salary format varies
        salary_str = salary_data.get("display", "") if isinstance(salary_data, dict) else str(salary_data)
        
        # Try to parse salary string (e.g., "₹5,00,000 - ₹10,00,000 per year")
        import re
        numbers = re.findall(r'[\d,]+', salary_str.replace(',', ''))
        if len(numbers) >= 2:
            try:
                min_sal = float(numbers[0]) / 100000  # Convert to LPA
                max_sal = float(numbers[1]) / 100000
                return min_sal, max_sal
            except:
                pass
        
        return None, None

    def _extract_skills(self, job: Dict) -> List[str]:
        """Extract required skills from job description"""
        description = job.get("description", "")
        # Basic keyword extraction (can be enhanced with NLP)
        common_skills = [
            "Python", "JavaScript", "Java", "SQL", "React", "Node.js",
            "Machine Learning", "Data Science", "AWS", "Docker", "Kubernetes",
            "Problem Solving", "Communication", "Teamwork"
        ]
        
        found_skills = []
        desc_lower = description.lower()
        for skill in common_skills:
            if skill.lower() in desc_lower:
                found_skills.append(skill)
        
        return found_skills

    def _estimate_experience(self, job: Dict) -> int:
        """Estimate experience years from job data"""
        title = job.get("title", "").lower()
        description = job.get("description", "").lower()
        
        if any(word in title or word in description for word in ["senior", "lead", "principal", "architect"]):
            return 5
        elif any(word in title or word in description for word in ["junior", "entry", "intern", "fresher"]):
            return 1
        elif any(word in title or word in description for word in ["mid", "intermediate"]):
            return 3
        
        return 2  # Default

    def _extract_company_from_title(self, title: str) -> str:
        """Extract company name from job title in Custom Search results"""
        # Remove common suffixes
        title = title.replace(" - Google Jobs", "").replace(" - Jobs", "")
        # Try to extract company (usually after dash or before location)
        parts = title.split(" - ")
        if len(parts) > 1:
            return parts[-1].split(" in ")[0].strip()
        return "Not specified"

