# Course Integration Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ⚡ SkillForge Platform                        │
│                                                                     │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │                    User Interface                           │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │   │
│  │  │Assessment│  │Dashboard │  │  Courses │  │   Jobs   │  │   │
│  │  │   Page   │  │   Page   │  │   Page   │  │   Page   │  │   │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │                    Flask Backend (app.py)                   │   │
│  │                                                             │   │
│  │  Routes:                                                    │   │
│  │  • /courses                                                 │   │
│  │  • /api/course_recommendations                              │   │
│  │  • /api/search_courses                                      │   │
│  │  • /api/courses_by_platform                                 │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │              Recommendation Engine                          │   │
│  │                                                             │   │
│  │  • Skill Gap Analysis                                       │   │
│  │  • Job Matching                                             │   │
│  │  • Course Recommendations                                   │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │         MultiPlatformCourseService                          │   │
│  │         (coursera_service.py)                               │   │
│  │                                                             │   │
│  │  • Unified course search                                    │   │
│  │  • Platform aggregation                                     │   │
│  │  • Skill-based filtering                                    │   │
│  │  • Recommendation logic                                     │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                ┌─────────────┴─────────────┐                       │
│                ▼                           ▼                       │
│  ┌──────────────────────┐    ┌──────────────────────────┐        │
│  │   Database Courses   │    │   External Course APIs   │        │
│  │   (PostgreSQL)       │    │                          │        │
│  │                      │    │  ┌────────────────────┐  │        │
│  │  • 25+ seeded courses│    │  │    Coursera API    │  │        │
│  │  • Skill mappings    │    │  │  (University       │  │        │
│  │  • Fast local search │    │  │   courses)         │  │        │
│  │  • Always available  │    │  └────────────────────┘  │        │
│  │                      │    │                          │        │
│  │                      │    │  ┌────────────────────┐  │        │
│  │                      │    │  │     Udemy API      │  │        │
│  │                      │    │  │  (Practical        │  │        │
│  │                      │    │  │   courses)         │  │        │
│  │                      │    │  └────────────────────┘  │        │
│  │                      │    │                          │        │
│  │                      │    │  ┌────────────────────┐  │        │
│  │                      │    │  │      edX API       │  │        │
│  │                      │    │  │  (Academic         │  │        │
│  │                      │    │  │   courses)         │  │        │
│  │                      │    │  └────────────────────┘  │        │
│  │                      │    │                          │        │
│  │                      │    │  ┌────────────────────┐  │        │
│  │                      │    │  │  LinkedIn Learning │  │        │
│  │                      │    │  │  (via RapidAPI)    │  │        │
│  │                      │    │  └────────────────────┘  │        │
│  └──────────────────────┘    └──────────────────────────┘        │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Course Recommendation Flow

```
User completes assessment
         │
         ▼
Skill scores calculated
         │
         ▼
Skill gaps identified
         │
         ▼
RecommendationEngine.recommend_courses()
         │
         ├─────────────────────────┐
         ▼                         ▼
Database courses          External API courses
(always available)        (if configured)
         │                         │
         └────────┬────────────────┘
                  ▼
         Combined & ranked results
                  │
                  ▼
         Display to user
```

### 2. Course Search Flow

```
User enters search query
         │
         ▼
API endpoint: /api/search_courses
         │
         ▼
CourseraService.search_courses()
         │
         ├──────────┬──────────┬──────────┬──────────┐
         ▼          ▼          ▼          ▼          ▼
    Coursera    Udemy       edX      LinkedIn   Database
         │          │          │          │          │
         └──────────┴──────────┴──────────┴──────────┘
                              │
                              ▼
                    Aggregated results
                              │
                              ▼
                    Filtered & sorted
                              │
                              ▼
                    Return to frontend
```

### 3. Platform-Specific Search

```
User selects platform filter
         │
         ▼
API: /api/courses_by_platform
         │
         ▼
MultiPlatformCourseService.search_all_platforms()
         │
         ├──────────┬──────────┬──────────┬──────────┐
         ▼          ▼          ▼          ▼          ▼
    Coursera    Udemy       edX      LinkedIn   Database
         │          │          │          │          │
         └──────────┴──────────┴──────────┴──────────┘
                              │
                              ▼
              Organized by platform
                              │
                              ▼
              {
                coursera: [...],
                udemy: [...],
                edx: [...],
                linkedin: [...]
              }
```

## Component Responsibilities

### CourseraService
```python
class CourseraService:
    """
    Responsibilities:
    - Connect to external course APIs
    - Search courses by query, skills, level
    - Map API responses to standard format
    - Handle API errors gracefully
    - Provide fallback to database
    """
```

### MultiPlatformCourseService
```python
class MultiPlatformCourseService:
    """
    Responsibilities:
    - Aggregate courses from all platforms
    - Provide unified search interface
    - Generate personalized recommendations
    - Organize results by platform
    - Remove duplicates
    """
```

### RecommendationEngine (Enhanced)
```python
class RecommendationEngine:
    """
    Responsibilities:
    - Calculate skill gaps
    - Match jobs to candidates
    - Recommend courses (database + external)
    - Rank recommendations by relevance
    - Consider candidate skill levels
    """
```

## Database Schema

```sql
-- Courses Table
CREATE TABLE course (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    provider VARCHAR(200) NOT NULL,
    duration VARCHAR(50) NOT NULL,
    level VARCHAR(50) NOT NULL,
    format_type VARCHAR(50) NOT NULL,
    price VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Skills Table
CREATE TABLE skill (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(50)
);

-- Course-Skill Relationship (Many-to-Many)
CREATE TABLE course_skills (
    course_id INTEGER REFERENCES course(id),
    skill_id INTEGER REFERENCES skill(id),
    PRIMARY KEY (course_id, skill_id)
);
```

## API Response Format

### Standard Course Object
```json
{
    "title": "Machine Learning Specialization",
    "provider": "Coursera (Stanford University)",
    "description": "Master fundamental AI concepts...",
    "duration": "3 months (10 hours/week)",
    "level": "Beginner",
    "format": "Online",
    "price": "Free to audit, $49/month for certificate",
    "url": "https://www.coursera.org/...",
    "rating": 4.9,
    "skills_covered": ["Machine Learning", "Python", "Deep Learning"],
    "source": "coursera",
    "image_url": "https://..."
}
```

### API Endpoint Responses

#### GET /api/course_recommendations
```json
{
    "success": true,
    "courses": [...],
    "total": 25,
    "external_enabled": true
}
```

#### GET /api/search_courses
```json
{
    "success": true,
    "courses": [...],
    "total": 15,
    "platforms": ["coursera", "udemy"]
}
```

#### GET /api/courses_by_platform
```json
{
    "success": true,
    "courses_by_platform": {
        "coursera": [...],
        "udemy": [...],
        "edx": [...],
        "linkedin": [...]
    },
    "total": 20
}
```

## Error Handling Strategy

```
API Call
   │
   ├─ Success ──────────────────────────────────────┐
   │                                                 │
   └─ Failure                                        │
       │                                             │
       ├─ Network Error ──────────────────┐         │
       │                                   │         │
       ├─ API Rate Limit ─────────────────┤         │
       │                                   │         │
       ├─ Invalid API Key ────────────────┤         │
       │                                   │         │
       └─ Timeout ────────────────────────┤         │
                                           │         │
                                           ▼         │
                                    Fallback to      │
                                    Database         │
                                           │         │
                                           └─────────┤
                                                     │
                                                     ▼
                                            Return Results
                                            to User
```

## Configuration Hierarchy

```
1. Environment Variables (.env)
   ├─ COURSERA_API_KEY
   ├─ UDEMY_CLIENT_ID
   ├─ UDEMY_CLIENT_SECRET
   └─ RAPIDAPI_KEY
         │
         ▼
2. Config Class (config.py)
   ├─ Loads from environment
   ├─ Provides defaults
   └─ Validates configuration
         │
         ▼
3. Service Initialization (app.py)
   ├─ Creates service instances
   ├─ Checks if configured
   └─ Enables/disables features
         │
         ▼
4. Runtime Behavior
   ├─ Use external APIs if available
   └─ Fallback to database if not
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────┐
│              Production Server                  │
│                                                 │
│  ┌───────────────────────────────────────────┐ │
│  │         Flask Application                 │ │
│  │         (Gunicorn/uWSGI)                  │ │
│  └───────────────────────────────────────────┘ │
│                     │                           │
│                     ▼                           │
│  ┌───────────────────────────────────────────┐ │
│  │         PostgreSQL Database               │ │
│  │         (Seeded Courses)                  │ │
│  └───────────────────────────────────────────┘ │
│                     │                           │
└─────────────────────┼───────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │   External APIs         │
        │   (Optional)            │
        │                         │
        │  • Coursera             │
        │  • Udemy                │
        │  • edX                  │
        │  • LinkedIn Learning    │
        └─────────────────────────┘
```

## Performance Considerations

### Caching Strategy (Future)
```
Request
   │
   ▼
Check Cache
   │
   ├─ Hit ──────────────────────────────────┐
   │                                         │
   └─ Miss                                   │
       │                                     │
       ▼                                     │
   Fetch from API/Database                  │
       │                                     │
       ▼                                     │
   Store in Cache                           │
       │                                     │
       └─────────────────────────────────────┤
                                             │
                                             ▼
                                      Return Results
```

### Load Balancing
```
Multiple API Requests
         │
         ▼
   Rate Limiter
         │
         ├─────────┬─────────┬─────────┐
         ▼         ▼         ▼         ▼
    Request 1  Request 2  Request 3  Queue
         │         │         │         │
         └─────────┴─────────┴─────────┘
                     │
                     ▼
              Aggregated Results
```

## Security Considerations

1. **API Key Protection**
   - Store in environment variables
   - Never commit to version control
   - Rotate keys regularly

2. **Rate Limiting**
   - Respect API rate limits
   - Implement request throttling
   - Use caching to reduce calls

3. **Input Validation**
   - Sanitize search queries
   - Validate API responses
   - Handle malformed data

4. **Error Messages**
   - Don't expose API keys in errors
   - Log errors securely
   - Show user-friendly messages

## Monitoring & Logging

```python
# Log API calls
logger.info(f"Searching {platform} for '{query}'")

# Log errors
logger.error(f"API call failed: {error}")

# Log performance
logger.debug(f"Search completed in {duration}ms")

# Log usage
logger.info(f"Returned {count} courses from {platforms}")
```

## Summary

This architecture provides:
- ✅ **Scalability**: Easy to add new platforms
- ✅ **Reliability**: Fallback mechanisms
- ✅ **Flexibility**: Works with or without APIs
- ✅ **Performance**: Database caching
- ✅ **Maintainability**: Clear separation of concerns
- ✅ **User Experience**: Fast, relevant results
