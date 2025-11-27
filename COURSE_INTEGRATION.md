# Course Integration Guide

This guide explains how to integrate and use courses from multiple learning platforms (Coursera, Udemy, edX, LinkedIn Learning) in ⚡ SkillForge.

## Overview

⚡ SkillForge now supports course recommendations from multiple platforms:
- **Coursera** - University courses and professional certificates
- **Udemy** - Practical skill-based courses
- **edX** - Academic courses from top universities
- **LinkedIn Learning** - Professional development courses

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Add the following to your `.env` file:

```env
# Coursera API
COURSERA_API_KEY=your-coursera-api-key

# Udemy API
UDEMY_CLIENT_ID=your-udemy-client-id
UDEMY_CLIENT_SECRET=your-udemy-client-secret

# RapidAPI (for LinkedIn Learning)
RAPIDAPI_KEY=your-rapidapi-key

# Optional: SerpAPI for Google Jobs
SERPAPI_KEY=your-serpapi-key
```

### 3. Seed Database with Courses

Run the seed script to populate the database with courses from all platforms:

```bash
python seed_courses.py
```

This will add 25+ curated courses from:
- Coursera (5 courses)
- Udemy (5 courses)
- edX (4 courses)
- LinkedIn Learning (5 courses)
- Additional popular courses (6 courses)

## Getting API Keys

### Coursera API

1. Visit [Coursera for Developers](https://www.coursera.org/about/partners)
2. Apply for API access
3. Once approved, get your API key from the developer portal

**Note**: Coursera API access is typically for partners. For testing, you can use the seeded courses.

### Udemy API

1. Sign up for [Udemy Affiliate Program](https://www.udemy.com/affiliate/)
2. Go to API section in your affiliate dashboard
3. Create API credentials (Client ID and Secret)

### RapidAPI (LinkedIn Learning)

1. Sign up at [RapidAPI](https://rapidapi.com/)
2. Subscribe to [LinkedIn Learning API](https://rapidapi.com/search/linkedin-learning)
3. Copy your API key from the dashboard

### SerpAPI (Optional)

1. Sign up at [SerpAPI](https://serpapi.com/)
2. Get your API key from the dashboard
3. Used for Google Jobs integration

## Features

### 1. Course Search

Search courses across all platforms:

```python
from coursera_service import CourseraService

service = CourseraService()
courses = service.search_courses(
    query="Python programming",
    level="beginner",
    limit=10,
    platforms=['coursera', 'udemy', 'edx']
)
```

### 2. Personalized Recommendations

Get course recommendations based on skill gaps:

```python
from coursera_service import MultiPlatformCourseService

service = MultiPlatformCourseService()
courses = service.get_recommended_courses(
    skill_gaps=['Python', 'Machine Learning'],
    candidate_skills={'JavaScript': 85, 'SQL': 60},
    limit=20
)
```

### 3. Platform-Specific Search

Search specific platforms:

```python
# Search only Coursera
coursera_courses = service.search_courses(
    query="Data Science",
    platforms=['coursera']
)

# Search only Udemy
udemy_courses = service.search_courses(
    query="Web Development",
    platforms=['udemy']
)
```

## API Endpoints

### GET /api/course_recommendations

Get personalized course recommendations based on candidate profile.

**Query Parameters:**
- `gaps` (optional): List of skill gaps

**Response:**
```json
{
  "success": true,
  "courses": [...],
  "total": 25,
  "external_enabled": true
}
```

### GET /api/search_courses

Search courses across platforms.

**Query Parameters:**
- `query` (required): Search query
- `platform` (optional): Platform filter (coursera, udemy, edx, linkedin, all)
- `level` (optional): Course level (beginner, intermediate, advanced)
- `limit` (optional): Maximum results (default: 20)

**Response:**
```json
{
  "success": true,
  "courses": [...],
  "total": 15,
  "platforms": ["coursera", "udemy"]
}
```

### GET /api/courses_by_platform

Get courses organized by platform.

**Query Parameters:**
- `query` (optional): Search query (default: "programming")
- `limit` (optional): Results per platform (default: 5)

**Response:**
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

## Course Data Structure

Each course object contains:

```python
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
    "source": "coursera"
}
```

## Frontend Integration

The courses page (`/courses`) now displays:

1. **Personalized Recommendations** - Based on skill gaps
2. **Platform Tabs** - Filter by Coursera, Udemy, edX, LinkedIn
3. **Search Functionality** - Search across all platforms
4. **Course Cards** - With ratings, duration, price, and skills

## Fallback Behavior

If external APIs are not configured:
- System uses seeded courses from database
- All features work with local data
- No external API calls are made

## Testing Without API Keys

You can test the system without API keys:

1. Run `python seed_courses.py` to add courses to database
2. The system will use local database courses
3. All features work with seeded data

## Best Practices

1. **Rate Limiting**: Be mindful of API rate limits
2. **Caching**: Consider caching course data to reduce API calls
3. **Error Handling**: The service includes fallback mechanisms
4. **Cost**: Some APIs have usage costs - monitor your usage

## Troubleshooting

### Issue: "External course services not configured"

**Solution**: Add at least one API key to your `.env` file

### Issue: No courses returned

**Solution**: 
1. Check API keys are valid
2. Verify internet connection
3. Check API rate limits
4. Use seeded courses as fallback

### Issue: Slow course loading

**Solution**:
1. Reduce `limit` parameter
2. Search specific platforms instead of all
3. Implement caching (future enhancement)

## Future Enhancements

- [ ] Course caching system
- [ ] User course bookmarks
- [ ] Course completion tracking
- [ ] Integration with more platforms (Pluralsight, Skillshare)
- [ ] Course reviews and ratings
- [ ] Learning path builder
- [ ] Course price comparison

## Support

For issues or questions:
1. Check this documentation
2. Review API provider documentation
3. Check application logs for errors
4. Contact development team

## License

This integration is part of the ⚡ SkillForge platform. Refer to main project license.
