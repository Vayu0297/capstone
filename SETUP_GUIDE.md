# Complete Setup Guide

Step-by-step guide to set up ⚡ SkillForge with all features.

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- pip (Python package manager)
- Internet connection

## Step-by-Step Setup

### 1. Clone and Install

```bash
# Navigate to project directory
cd SkillForge

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file:

```env
# Database (Required)
DATABASE_URL=postgresql://username:password@localhost:5432/neur_nova

# Flask (Required)
SECRET_KEY=your-secret-key-change-in-production

# Gemini AI (Required for assessments)
GEMINI_API_KEY=your-gemini-api-key

# Optional: External Job APIs
INDEED_API_KEY=your-indeed-key
GOOGLE_API_KEY=your-google-key
SERPAPI_KEY=your-serpapi-key

# Optional: Course APIs
COURSERA_API_KEY=your-coursera-key
UDEMY_CLIENT_ID=your-udemy-id
UDEMY_CLIENT_SECRET=your-udemy-secret
RAPIDAPI_KEY=your-rapidapi-key
```

**Get API Keys:**
- Gemini: https://makersuite.google.com/app/apikey (Free)
- Indeed: https://www.udemy.com/affiliate/
- Coursera: https://www.coursera.org/about/partners
- RapidAPI: https://rapidapi.com/

### 3. Initialize Database

```bash
# Create database and tables
python init_db.py
```

This creates:
- All database tables
- Initial seed data
- Sample jobs and courses

### 4. Set Up Courses (Optional but Recommended)

```bash
# Add 25+ courses from Coursera, Udemy, edX, LinkedIn
python setup_courses.py
```

### 5. Set Up Assessments (Recommended)

**Option A: Quick Setup (5 minutes)**
```bash
# Add all skills
python seed_skills.py

# Generate questions for top 10 skills
python quick_generate_assessments.py
```

**Option B: Complete Setup (1 hour)**
```bash
# Run complete setup wizard
python setup_complete_assessments.py
```

**Option C: Custom Setup**
```bash
# Add skills
python seed_skills.py

# Generate for specific skills
python generate_advanced_assessments.py
```

### 6. Start Application

```bash
python app.py
```

Visit: http://localhost:5000

## Verification

### Test Database Connection
```bash
python -c "from app import app; from models import db; app.app_context().push(); db.session.execute(db.text('SELECT 1')); print('✓ Database OK')"
```

### Test Gemini API
```bash
python test_course_integration.py
```

### Check Data
```bash
python -c "from app import app; from models import Skill, Assessment, Course; app.app_context().push(); print(f'Skills: {Skill.query.count()}'); print(f'Questions: {Assessment.query.count()}'); print(f'Courses: {Course.query.count()}')"
```

## What You Get

### With Minimum Setup
- ✅ User authentication
- ✅ Basic assessments
- ✅ Job recommendations
- ✅ Skill gap analysis
- ✅ Dashboard

### With Course Setup
- ✅ 25+ curated courses
- ✅ Multi-platform recommendations
- ✅ Course filtering
- ✅ Direct enrollment links

### With Assessment Setup
- ✅ 100+ skills
- ✅ 2000+ advanced questions
- ✅ AI-generated content
- ✅ Comprehensive evaluation
- ✅ Skill certification

### With All APIs
- ✅ Live job data (Indeed, Google Jobs)
- ✅ Live course data (Coursera, Udemy, etc.)
- ✅ AI-powered matching
- ✅ Real-time recommendations

## Quick Commands Reference

```bash
# Database
python init_db.py                    # Initialize database
python seed_skills.py                # Add all skills
python setup_courses.py              # Add courses

# Assessments
python quick_generate_assessments.py # Quick (10 skills)
python generate_advanced_assessments.py # Custom
python setup_complete_assessments.py # Complete wizard

# Testing
python test_course_integration.py    # Test integrations
python app.py                        # Start application

# Utilities
python -m flask shell                # Flask shell
python -m pytest                     # Run tests (if available)
```

## Troubleshooting

### Database Issues

**Error**: "Database connection failed"
```bash
# Check PostgreSQL is running
# Windows: Check Services
# Mac: brew services list
# Linux: systemctl status postgresql

# Verify DATABASE_URL in .env
# Create database if needed:
createdb neur_nova
```

### API Key Issues

**Error**: "GEMINI_API_KEY not configured"
```bash
# Add to .env file
echo "GEMINI_API_KEY=your-key-here" >> .env

# Verify it's loaded
python -c "from config import Config; print(Config.GEMINI_API_KEY)"
```

### Import Errors

**Error**: "No module named 'flask'"
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or install individually
pip install Flask Flask-SQLAlchemy psycopg2-binary python-dotenv google-generativeai requests
```

### Port Already in Use

**Error**: "Address already in use"
```bash
# Use different port
python app.py --port 5001

# Or kill existing process
# Windows: netstat -ano | findstr :5000
# Mac/Linux: lsof -ti:5000 | xargs kill
```

## Development Workflow

### Daily Development
```bash
# Start application
python app.py

# In another terminal, watch logs
tail -f app.log  # if logging configured
```

### Adding New Features
```bash
# 1. Make changes to code
# 2. Test locally
python app.py

# 3. Add to git
git add .
git commit -m "Description"
git push
```

### Database Changes
```bash
# After model changes
python init_db.py  # Recreates tables (WARNING: loses data)

# Or use migrations (recommended for production)
# flask db init
# flask db migrate -m "Description"
# flask db upgrade
```

## Production Deployment

### Environment Variables
```env
FLASK_DEBUG=False
SECRET_KEY=strong-random-key-here
DATABASE_URL=postgresql://user:pass@host:5432/db
```

### Using Gunicorn
```bash
# Install
pip install gunicorn

# Run
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Docker
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## Next Steps

After setup:

1. **Explore Features**
   - Take an assessment
   - View job recommendations
   - Browse courses
   - Check market insights

2. **Customize**
   - Add your own jobs
   - Create custom assessments
   - Configure branding

3. **Integrate**
   - Add more API keys
   - Connect to external systems
   - Set up webhooks

4. **Deploy**
   - Choose hosting platform
   - Configure production settings
   - Set up monitoring

## Support Resources

- **Documentation**: See all `*.md` files
- **Assessment Guide**: ASSESSMENT_SYSTEM.md
- **Course Integration**: COURSE_INTEGRATION.md
- **Quick Start**: QUICKSTART_COURSES.md
- **Architecture**: COURSE_ARCHITECTURE.md

## Summary

Minimum setup (10 minutes):
```bash
pip install -r requirements.txt
python init_db.py
python app.py
```

Recommended setup (20 minutes):
```bash
pip install -r requirements.txt
python init_db.py
python setup_courses.py
python seed_skills.py
python quick_generate_assessments.py
python app.py
```

Complete setup (1.5 hours):
```bash
pip install -r requirements.txt
python init_db.py
python setup_courses.py
python setup_complete_assessments.py
python app.py
```

Choose based on your needs and available time!
