# Quick Start: Course Integration

Get courses from Coursera, Udemy, edX, and LinkedIn Learning in 5 minutes!

## 🚀 Quick Setup (No API Keys Required)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Initialize Database
```bash
python init_db.py
```

### Step 3: Add Courses
```bash
python setup_courses.py
```

This adds 25+ curated courses from all platforms to your database.

### Step 4: Test Integration
```bash
python test_course_integration.py
```

### Step 5: Start Application
```bash
python app.py
```

Visit: http://localhost:5000/courses

**That's it!** You now have courses from Coursera, Udemy, edX, and LinkedIn Learning.

---

## 🔑 Optional: Live API Integration

Want real-time course data? Add API keys to `.env`:

### Coursera API
```env
COURSERA_API_KEY=your-key-here
```
Get key: https://www.coursera.org/about/partners

### Udemy API
```env
UDEMY_CLIENT_ID=your-client-id
UDEMY_CLIENT_SECRET=your-client-secret
```
Get keys: https://www.udemy.com/affiliate/

### LinkedIn Learning (via RapidAPI)
```env
RAPIDAPI_KEY=your-key-here
```
Get key: https://rapidapi.com/

---

## 📚 Available Courses (Pre-seeded)

### Coursera (5 courses)
- Machine Learning Specialization (Stanford)
- Python for Everybody (University of Michigan)
- Google Data Analytics Professional Certificate
- Deep Learning Specialization (DeepLearning.AI)
- AWS Fundamentals Specialization

### Udemy (5 courses)
- The Complete JavaScript Course 2024
- React - The Complete Guide 2024
- Python for Data Science and Machine Learning Bootcamp
- Docker and Kubernetes: The Complete Guide
- The Complete SQL Bootcamp

### edX (4 courses)
- CS50's Introduction to Computer Science (Harvard)
- Data Science Professional Certificate (IBM)
- Introduction to Artificial Intelligence (MIT)
- Agile Development Specialization (UVA)

### LinkedIn Learning (5 courses)
- Learning Python
- Excel Essential Training
- Communicating with Confidence
- DevOps Foundations
- Strategic Thinking

### Additional (6 courses)
- Full Stack Web Development Bootcamp
- Tableau Desktop Specialist Certification
- Cybersecurity Fundamentals
- Product Management Essentials
- And more...

---

## 🎯 Usage Examples

### In Python Code

```python
from coursera_service import CourseraService, MultiPlatformCourseService

# Search courses
service = CourseraService()
courses = service.search_courses(
    query="Python",
    level="beginner",
    limit=10
)

# Get recommendations
multi_service = MultiPlatformCourseService()
recommended = multi_service.get_recommended_courses(
    skill_gaps=['Python', 'Machine Learning'],
    candidate_skills={'JavaScript': 85},
    limit=20
)
```

### Via API Endpoints

```bash
# Get course recommendations
curl http://localhost:5000/api/course_recommendations

# Search courses
curl "http://localhost:5000/api/search_courses?query=Python&platform=coursera"

# Get courses by platform
curl "http://localhost:5000/api/courses_by_platform?query=programming&limit=5"
```

### In Web Interface

1. Complete assessment at http://localhost:5000/assessment
2. View dashboard at http://localhost:5000/dashboard
3. Browse courses at http://localhost:5000/courses
4. Filter by platform, level, or search

---

## 🔧 Troubleshooting

### "No courses found"
**Solution**: Run `python setup_courses.py`

### "Database connection failed"
**Solution**: 
1. Start PostgreSQL
2. Check DATABASE_URL in .env
3. Run `python init_db.py`

### "External APIs not configured"
**Solution**: This is normal! The system works with seeded courses. Add API keys only if you want live data.

### Slow course loading
**Solution**: 
1. Use database courses (faster)
2. Reduce search limit
3. Search specific platforms

---

## 📊 Features

✅ **25+ Pre-seeded Courses** - Works without API keys  
✅ **Multi-Platform Search** - Coursera, Udemy, edX, LinkedIn  
✅ **Personalized Recommendations** - Based on skill gaps  
✅ **Platform Filtering** - Filter by source  
✅ **Level Filtering** - Beginner, Intermediate, Advanced  
✅ **Direct Links** - Enroll directly on platform  
✅ **Ratings & Reviews** - See course quality  
✅ **Price Information** - Know costs upfront  

---

## 🎓 Course Data Structure

Each course includes:
- **Title**: Course name
- **Provider**: Platform and institution
- **Description**: What you'll learn
- **Duration**: Time commitment
- **Level**: Beginner/Intermediate/Advanced
- **Price**: Cost information
- **Skills**: What skills you'll gain
- **Rating**: Course quality (1-5)
- **URL**: Direct enrollment link
- **Source**: Platform (coursera/udemy/edx/linkedin)

---

## 📖 More Information

- Full documentation: [COURSE_INTEGRATION.md](COURSE_INTEGRATION.md)
- API setup guide: [COURSE_INTEGRATION.md#getting-api-keys](COURSE_INTEGRATION.md#getting-api-keys)
- Main README: [README.md](README.md)

---

## 💡 Tips

1. **Start without API keys** - Use seeded courses first
2. **Add API keys later** - When you need live data
3. **Monitor API usage** - Some APIs have rate limits
4. **Cache results** - Reduce API calls (future feature)
5. **Update regularly** - Run seed script for new courses

---

## 🆘 Need Help?

1. Check [COURSE_INTEGRATION.md](COURSE_INTEGRATION.md)
2. Run `python test_course_integration.py`
3. Check application logs
4. Review API provider documentation

---

**Happy Learning! 🎉**
