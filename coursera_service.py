"""
Coursera API Service
Fetches courses from Coursera and other learning platforms
"""

import os
import requests
from typing import Dict, List, Optional
import json


class CourseraService:
    """
    Service to interact with Coursera API and other learning platforms.
    
    Supports:
    - Coursera API
    - Udemy API
    - edX API
    - LinkedIn Learning
    """

    def __init__(self, coursera_api_key: Optional[str] = None):
        self.coursera_api_key = coursera_api_key or os.getenv("COURSERA_API_KEY")
        self.udemy_client_id = os.getenv("UDEMY_CLIENT_ID")
        self.udemy_client_secret = os.getenv("UDEMY_CLIENT_SECRET")
        self.rapidapi_key = os.getenv("RAPIDAPI_KEY")  # For multiple APIs

    def is_configured(self) -> bool:
        """Check if at least one platform is configured"""
        return bool(
            self.coursera_api_key or 
            (self.udemy_client_id and self.udemy_client_secret) or
            self.rapidapi_key
        )

    def search_courses(
        self,
        query: str,
        skills: Optional[List[str]] = None,
        level: Optional[str] = None,
        limit: int = 20,
        platforms: Optional[List[str]] = None,
    ) -> List[Dict]:
        """
        Search for courses across multiple platforms.
        
        Args:
            query: Search query or topic
            skills: List of skills to match
            level: Course level (beginner, intermediate, advanced)
            limit: Maximum number of results per platform
            platforms: List of platforms to search (coursera, udemy, edx, linkedin)
            
        Returns:
            List of course dictionaries
        """
        all_courses = []
        
        if platforms is None:
            platforms = ['coursera', 'udemy', 'edx', 'linkedin']
        
        # Search Coursera
        if 'coursera' in platforms and self.coursera_api_key:
            coursera_courses = self._search_coursera(query, skills, level, limit)
            all_courses.extend(coursera_courses)
        
        # Search Udemy
        if 'udemy' in platforms and self.udemy_client_id:
            udemy_courses = self._search_udemy(query, skills, level, limit)
            all_courses.extend(udemy_courses)
        
        # Search edX
        if 'edx' in platforms:
            edx_courses = self._search_edx(query, skills, level, limit)
            all_courses.extend(edx_courses)
        
        # Search LinkedIn Learning
        if 'linkedin' in platforms and self.rapidapi_key:
            linkedin_courses = self._search_linkedin(query, skills, level, limit)
            all_courses.extend(linkedin_courses)
        
        return all_courses[:limit * len(platforms)]

    def _search_coursera(
        self,
        query: str,
        skills: Optional[List[str]],
        level: Optional[str],
        limit: int,
    ) -> List[Dict]:
        """Search courses on Coursera"""
        try:
            # Coursera API v2
            url = "https://api.coursera.org/api/courses.v1"
            
            params = {
                "q": "search",
                "query": query,
                "limit": limit,
                "fields": "name,description,workload,photoUrl,partners.v1(name),instructors.v1(fullName)",
            }
            
            headers = {
                "Authorization": f"Bearer {self.coursera_api_key}"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            courses = []
            for course in data.get("elements", [])[:limit]:
                mapped_course = self._map_coursera_course(course, skills)
                if mapped_course:
                    courses.append(mapped_course)
            
            return courses
        except Exception as exc:
            print(f"[CourseraService] Error fetching Coursera courses: {exc}")
            return []

    def _search_udemy(
        self,
        query: str,
        skills: Optional[List[str]],
        level: Optional[str],
        limit: int,
    ) -> List[Dict]:
        """Search courses on Udemy"""
        try:
            url = "https://www.udemy.com/api-2.0/courses/"
            
            params = {
                "search": query,
                "page_size": limit,
                "ordering": "relevance",
            }
            
            if level:
                level_map = {
                    "beginner": "beginner",
                    "intermediate": "intermediate",
                    "advanced": "expert"
                }
                params["instructional_level"] = level_map.get(level.lower(), "all")
            
            auth = (self.udemy_client_id, self.udemy_client_secret)
            response = requests.get(url, params=params, auth=auth, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            courses = []
            for course in data.get("results", [])[:limit]:
                mapped_course = self._map_udemy_course(course, skills)
                if mapped_course:
                    courses.append(mapped_course)
            
            return courses
        except Exception as exc:
            print(f"[CourseraService] Error fetching Udemy courses: {exc}")
            return []

    def _search_edx(
        self,
        query: str,
        skills: Optional[List[str]],
        level: Optional[str],
        limit: int,
    ) -> List[Dict]:
        """Search courses on edX (using public API or web scraping)"""
        try:
            # edX public catalog API
            url = "https://www.edx.org/api/v1/catalog/search"
            
            params = {
                "q": query,
                "page_size": limit,
            }
            
            if level:
                params["level"] = level.capitalize()
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            courses = []
            for course in data.get("results", [])[:limit]:
                mapped_course = self._map_edx_course(course, skills)
                if mapped_course:
                    courses.append(mapped_course)
            
            return courses
        except Exception as exc:
            print(f"[CourseraService] Error fetching edX courses: {exc}")
            return []

    def _search_linkedin(
        self,
        query: str,
        skills: Optional[List[str]],
        level: Optional[str],
        limit: int,
    ) -> List[Dict]:
        """Search courses on LinkedIn Learning (via RapidAPI)"""
        try:
            url = "https://linkedin-learning-courses.p.rapidapi.com/search"
            
            headers = {
                "X-RapidAPI-Key": self.rapidapi_key,
                "X-RapidAPI-Host": "linkedin-learning-courses.p.rapidapi.com"
            }
            
            params = {
                "query": query,
                "limit": limit,
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            courses = []
            for course in data.get("courses", [])[:limit]:
                mapped_course = self._map_linkedin_course(course, skills)
                if mapped_course:
                    courses.append(mapped_course)
            
            return courses
        except Exception as exc:
            print(f"[CourseraService] Error fetching LinkedIn courses: {exc}")
            return []

    def _map_coursera_course(self, course: Dict, skills: Optional[List[str]]) -> Dict:
        """Map Coursera course to application format"""
        return {
            "title": course.get("name", ""),
            "provider": "Coursera",
            "description": course.get("description", "")[:500],
            "duration": f"{course.get('workload', 'N/A')} hours",
            "level": self._extract_level(course.get("description", "")),
            "format": "Online",
            "price": "Varies (Free to audit, paid for certificate)",
            "url": f"https://www.coursera.org/learn/{course.get('slug', '')}",
            "rating": course.get("averageRating", 4.5),
            "skills_covered": skills or self._extract_skills_from_description(course.get("description", "")),
            "image_url": course.get("photoUrl", ""),
            "source": "coursera",
        }

    def _map_udemy_course(self, course: Dict, skills: Optional[List[str]]) -> Dict:
        """Map Udemy course to application format"""
        price = course.get("price", "")
        if price:
            price_str = f"${price}"
        else:
            price_str = "Free"
        
        return {
            "title": course.get("title", ""),
            "provider": "Udemy",
            "description": course.get("headline", "")[:500],
            "duration": f"{course.get('content_info', 'N/A')}",
            "level": course.get("instructional_level_simple", "All Levels"),
            "format": "Online",
            "price": price_str,
            "url": f"https://www.udemy.com{course.get('url', '')}",
            "rating": course.get("avg_rating", 4.0),
            "skills_covered": skills or [course.get("title", "").split()[0]],
            "image_url": course.get("image_480x270", ""),
            "source": "udemy",
        }

    def _map_edx_course(self, course: Dict, skills: Optional[List[str]]) -> Dict:
        """Map edX course to application format"""
        return {
            "title": course.get("title", ""),
            "provider": "edX",
            "description": course.get("short_description", "")[:500],
            "duration": f"{course.get('weeks_to_complete', 'N/A')} weeks",
            "level": course.get("level", "Intermediate"),
            "format": "Online",
            "price": "Free (verified certificate available)",
            "url": course.get("marketing_url", ""),
            "rating": 4.3,  # Default rating
            "skills_covered": skills or course.get("subjects", []),
            "image_url": course.get("image", {}).get("src", ""),
            "source": "edx",
        }

    def _map_linkedin_course(self, course: Dict, skills: Optional[List[str]]) -> Dict:
        """Map LinkedIn Learning course to application format"""
        return {
            "title": course.get("title", ""),
            "provider": "LinkedIn Learning",
            "description": course.get("description", "")[:500],
            "duration": course.get("duration", "N/A"),
            "level": course.get("level", "All Levels"),
            "format": "Online",
            "price": "LinkedIn Premium subscription",
            "url": course.get("url", ""),
            "rating": course.get("rating", 4.4),
            "skills_covered": skills or [course.get("title", "").split()[0]],
            "image_url": course.get("image", ""),
            "source": "linkedin",
        }

    def _extract_level(self, description: str) -> str:
        """Extract course level from description"""
        desc_lower = description.lower()
        if any(word in desc_lower for word in ["beginner", "introductory", "basics", "fundamentals"]):
            return "Beginner"
        elif any(word in desc_lower for word in ["advanced", "expert", "mastery"]):
            return "Advanced"
        else:
            return "Intermediate"

    def _extract_skills_from_description(self, description: str) -> List[str]:
        """Extract skills from course description"""
        common_skills = [
            "Python", "JavaScript", "Java", "SQL", "React", "Node.js",
            "Machine Learning", "Data Science", "AWS", "Docker", "Kubernetes",
            "Problem Solving", "Communication", "Teamwork", "Leadership",
            "Data Analysis", "Statistics", "Deep Learning", "TensorFlow",
            "PyTorch", "HTML", "CSS", "Angular", "Vue.js", "MongoDB",
            "PostgreSQL", "Git", "Agile", "Scrum", "DevOps", "CI/CD"
        ]
        
        found_skills = []
        desc_lower = description.lower()
        for skill in common_skills:
            if skill.lower() in desc_lower:
                found_skills.append(skill)
        
        return found_skills[:5]  # Return top 5 skills


class MultiPlatformCourseService:
    """
    Unified service for fetching courses from multiple platforms
    """
    
    def __init__(self):
        self.coursera_service = CourseraService()
    
    def search_all_platforms(
        self,
        query: str,
        skills: Optional[List[str]] = None,
        level: Optional[str] = None,
        limit_per_platform: int = 5,
    ) -> Dict[str, List[Dict]]:
        """
        Search all platforms and return organized results
        
        Returns:
            Dictionary with platform names as keys and course lists as values
        """
        results = {
            "coursera": [],
            "udemy": [],
            "edx": [],
            "linkedin": [],
        }
        
        if self.coursera_service.is_configured():
            all_courses = self.coursera_service.search_courses(
                query=query,
                skills=skills,
                level=level,
                limit=limit_per_platform,
            )
            
            # Organize by platform
            for course in all_courses:
                platform = course.get("source", "other")
                if platform in results:
                    results[platform].append(course)
        
        return results
    
    def get_recommended_courses(
        self,
        skill_gaps: List[str],
        candidate_skills: Dict[str, float],
        limit: int = 20,
    ) -> List[Dict]:
        """
        Get recommended courses based on skill gaps and current skills
        
        Args:
            skill_gaps: List of skills that need improvement
            candidate_skills: Dictionary of current skill scores
            limit: Maximum number of courses to return
            
        Returns:
            List of recommended courses sorted by relevance
        """
        all_courses = []
        
        # Search for courses for each skill gap
        for skill in skill_gaps[:5]:  # Top 5 gaps
            courses = self.coursera_service.search_courses(
                query=skill,
                skills=[skill],
                limit=4,  # 4 courses per skill
            )
            all_courses.extend(courses)
        
        # Remove duplicates
        seen_titles = set()
        unique_courses = []
        for course in all_courses:
            title = course.get("title", "")
            if title not in seen_titles:
                seen_titles.add(title)
                unique_courses.append(course)
        
        return unique_courses[:limit]
