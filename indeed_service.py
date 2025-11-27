import os
import requests
from typing import Dict, List, Optional, Tuple

INDEED_API_URL = "https://api.indeed.com/v2/jobs"


class IndeedService:
    """
    Service to interact with Indeed Job Search API.

    This implementation assumes you have an Indeed API key set in the environment
    variable `INDEED_API_KEY`. The API endpoints and parameters might need adjustment
    based on the version of Indeed's API you are using.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("INDEED_API_KEY")

    def is_configured(self) -> bool:
        return bool(self.api_key)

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
        Search for jobs on Indeed that match the provided criteria.

        Args:
            query: Job title or keyword to search for.
            location: Location string (city, region, etc.).
            salary_min: Minimum salary in LPA.
            salary_max: Maximum salary in LPA.
            experience_level: Experience level filter (e.g., "entry", "mid", "senior").
            limit: Maximum number of results to return.

        Returns:
            List of job dictionaries from Indeed.
        """
        if not self.is_configured():
            return []

        params = {
            "api_key": self.api_key,
            "q": query,
            "limit": limit,
        }

        if location:
            params["location"] = location

        if experience_level:
            params["experience_level"] = experience_level

        # Convert salary from LPA to annual salary in currency (assuming INR lakhs)
        # Indeed typically expects annual salary in base currency units.
        if salary_min:
            params["salary_min"] = int(salary_min * 100000)
        if salary_max:
            params["salary_max"] = int(salary_max * 100000)

        try:
            response = requests.get(INDEED_API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Assume Indeed API returns results under 'jobs'
            jobs = data.get("jobs", [])
            return [self._map_indeed_job(job) for job in jobs]
        except Exception as exc:
            print(f"[IndeedService] Error fetching jobs: {exc}")
            return []

    def _map_indeed_job(self, job: Dict) -> Dict:
        """
        Map the Indeed job payload to the application's job structure.
        """
        salary_min, salary_max = self._extract_salary(job)

        return {
            "title": job.get("title"),
            "company": job.get("company", {}).get("name") or job.get("company"),
            "description": job.get("description"),
            "location": job.get("location"),
            "experience_years": self._estimate_experience(job),
            "salary_range": job.get("salary", {}).get("display") if job.get("salary") else None,
            "salary_min": salary_min,
            "salary_max": salary_max,
            "job_url": job.get("url"),
            "source": "indeed",
            "indeed_job_key": job.get("id"),
            "required_skills": job.get("skills") or [],
        }

    def _extract_salary(self, job: Dict) -> Tuple[Optional[float], Optional[float]]:
        salary_data = job.get("salary")
        if not salary_data:
            return None, None

        # Assume salary data has min and max in annual currency units
        salary_min = salary_data.get("min")
        salary_max = salary_data.get("max")

        if salary_min:
            salary_min = round(salary_min / 100000, 2)  # convert to LPA
        if salary_max:
            salary_max = round(salary_max / 100000, 2)

        return salary_min, salary_max

    def _estimate_experience(self, job: Dict) -> int:
        """
        Basic heuristic to estimate experience years from Indeed job data.
        """
        experience = job.get("experience_level")
        if not experience:
            return 2  # default

        experience_map = {
            "entry_level": 1,
            "mid_level": 3,
            "senior_level": 5,
            "manager": 6,
            "director": 8,
        }

        return experience_map.get(experience.lower(), 2)

