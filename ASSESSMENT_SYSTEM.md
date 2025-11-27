# Advanced Assessment System

Complete guide to ⚡ SkillForge's comprehensive assessment system with 100+ skills and AI-generated questions.

## Overview

The assessment system now includes:
- **100+ Skills** across technical and soft skill categories
- **20 Advanced Questions** per skill (2000+ total questions)
- **AI-Generated Content** using Gemini AI
- **Multiple Difficulty Levels** (Beginner, Intermediate, Advanced)
- **Real-World Scenarios** and practical applications

## Quick Start

### Option 1: Quick Setup (Recommended for Testing)

Generate assessments for top 10 priority skills (~5 minutes):

```bash
# 1. Add skills to database
python seed_skills.py

# 2. Generate questions for priority skills
python quick_generate_assessments.py

# 3. Start application
python app.py
```

This creates 200 questions for:
- Python
- Java
- SQL
- Machine Learning
- Data Science
- JavaScript
- AWS
- React
- Statistics
- Docker

### Option 2: Complete Setup (Full System)

Generate assessments for all 100+ skills (~1 hour):

```bash
# Run the complete setup wizard
python setup_complete_assessments.py
```

The wizard will guide you through:
1. Prerequisites check
2. Skills seeding (100+ skills)
3. Question generation (choose quick or full)
4. Verification

### Option 3: Custom Setup

Generate questions for specific skills:

```bash
# 1. Add all skills
python seed_skills.py

# 2. Run custom generator
python generate_advanced_assessments.py

# Follow prompts to select specific skills
```

## Skills Included

### Programming Languages (13 skills)
- Python, Java, JavaScript, TypeScript
- C++, C#, Go, Rust
- PHP, Ruby, Swift, Kotlin, Scala

### Data Science & Analytics (12 skills)
- Data Science, Data Analysis
- Machine Learning, Deep Learning
- Statistics, Predictive Analytics
- Data Mining, Big Data
- Data Visualization, Business Intelligence
- A/B Testing, Statistical Modeling

### Databases (11 skills)
- SQL, PostgreSQL, MySQL
- MongoDB, Redis, Elasticsearch
- Database Design, NoSQL
- Oracle, Cassandra, DynamoDB

### Web Development (12 skills)
- React, Angular, Vue.js
- Node.js, HTML/CSS
- REST API, GraphQL
- Express.js, Django, Flask, Spring Boot

### Cloud & DevOps (12 skills)
- AWS, Azure, GCP
- Docker, Kubernetes
- DevOps, CI/CD
- Microservices, System Design
- Terraform, Jenkins, GitLab CI

### Data Engineering (8 skills)
- Apache Spark, Hadoop
- ETL, Data Engineering
- Data Warehousing, Airflow
- Kafka, Data Pipelines

### AI & ML Tools (9 skills)
- TensorFlow, PyTorch
- Scikit-learn, Keras
- Natural Language Processing
- Computer Vision, Neural Networks
- Reinforcement Learning, MLOps

### Data Science Libraries (7 skills)
- Pandas, NumPy
- Matplotlib, Seaborn
- R Programming, SciPy, Plotly

### Visualization Tools (4 skills)
- Tableau, Power BI
- Looker, D3.js

### Soft Skills (12 skills)
- Problem Solving, Communication
- Teamwork, Leadership
- Project Management, Agile, Scrum
- Critical Thinking, Time Management
- Presentation Skills, Stakeholder Management
- Strategic Thinking

### Security (5 skills)
- Cybersecurity, Network Security
- Application Security, Penetration Testing
- Security Architecture

### Other Technical (9 skills)
- Git, Linux
- Distributed Systems, Algorithms
- Data Structures, System Architecture
- API Design, Testing
- Performance Optimization

### Mobile Development (5 skills)
- iOS, Android
- React Native, Flutter
- Mobile Development

### Business & Domain (6 skills)
- Product Management, Business Analysis
- Financial Analysis, Marketing Analytics
- Risk Management, Domain Knowledge

## Question Quality

### Advanced Level Questions

All questions are generated at **advanced level** with:

✅ **Deep Understanding** - Tests expertise, not just basics  
✅ **Real-World Scenarios** - Practical application focus  
✅ **Complex Edge Cases** - Handles nuanced situations  
✅ **Architecture & Design** - System-level thinking  
✅ **Performance & Scalability** - Production considerations  
✅ **Best Practices** - Industry standards  
✅ **Trade-offs** - Decision-making abilities  

### Example Question Types

**Python (Advanced)**
```
Question: In a multi-threaded Python application using the GIL, 
which approach would provide the best performance for CPU-intensive tasks?

A) Using threading.Thread with multiple threads
B) Using multiprocessing.Process with separate processes
C) Using asyncio with coroutines
D) Using concurrent.futures.ThreadPoolExecutor

Correct: B
Explanation: Due to Python's GIL, multiprocessing provides true 
parallelism for CPU-intensive tasks, while threading is limited 
by the GIL.
```

**Machine Learning (Advanced)**
```
Question: When dealing with imbalanced datasets in classification, 
which technique is most effective for improving model performance?

A) Simply increasing the number of epochs
B) Using SMOTE (Synthetic Minority Over-sampling Technique)
C) Removing the minority class samples
D) Using a larger batch size

Correct: B
Explanation: SMOTE generates synthetic samples for the minority 
class, helping the model learn better decision boundaries.
```

## API Configuration

### Required: Gemini API Key

Get your free API key:
1. Visit https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Create API key
4. Add to `.env`:

```env
GEMINI_API_KEY=your-api-key-here
```

### Rate Limits

- **Free tier**: 60 requests per minute
- **Each skill**: 1 request (generates 20 questions)
- **Quick setup**: 10 requests (~1 minute)
- **Full setup**: 100+ requests (~10-15 minutes with delays)

The scripts include automatic delays to respect rate limits.

## Scripts Reference

### seed_skills.py
```bash
python seed_skills.py
```
- Adds 100+ skills to database
- Organizes by category
- Idempotent (safe to run multiple times)
- No API calls required

### quick_generate_assessments.py
```bash
python quick_generate_assessments.py
```
- Generates questions for top 10 priority skills
- 20 questions per skill (200 total)
- Takes ~5 minutes
- Requires Gemini API key

### generate_advanced_assessments.py
```bash
python generate_advanced_assessments.py
```
- Interactive menu for custom generation
- Options:
  1. All skills (100+)
  2. Top 10 priority skills
  3. Custom selection
  4. Show statistics
- Configurable questions per skill
- Progress tracking

### setup_complete_assessments.py
```bash
python setup_complete_assessments.py
```
- Complete setup wizard
- Checks prerequisites
- Guides through all steps
- Shows current status
- Verifies completion

## Database Schema

### Skills Table
```sql
CREATE TABLE skill (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(50),  -- Technical, Soft, Analytics, Domain
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Assessments Table
```sql
CREATE TABLE assessment (
    id SERIAL PRIMARY KEY,
    skill_id INTEGER REFERENCES skill(id),
    question TEXT NOT NULL,
    options TEXT[] NOT NULL,  -- Array of 4 options
    correct_answer INTEGER NOT NULL,  -- Index 0-3
    points INTEGER DEFAULT 10,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Usage in Application

### Taking an Assessment

1. Visit `/assessment`
2. Select a skill from dropdown (100+ options)
3. Click "Generate Questions" or use existing
4. Answer 20 multiple-choice questions
5. Submit for scoring

### Scoring System

- **Each question**: 10 points
- **Total per skill**: 200 points
- **Percentage score**: (earned / total) × 100
- **Pass threshold**: 70% (140 points)

### Results

After assessment:
- **Overall Score**: Average across all skills
- **Skill Breakdown**: Individual skill percentages
- **Certification**: Available for skills ≥70%
- **Job Recommendations**: Based on skill profile
- **Course Recommendations**: For skill gaps

## Customization

### Adding New Skills

```python
from app import app
from models import db, Skill

with app.app_context():
    skill = Skill(name="New Skill", category="Technical")
    db.session.add(skill)
    db.session.commit()
```

### Generating Questions for New Skill

```python
from gemini_service import generate_assessment_questions
from models import Assessment

questions = generate_assessment_questions(
    topic="New Skill",
    num_questions=20,
    difficulty="advanced"
)

for q in questions:
    assessment = Assessment(
        skill_id=skill.id,
        question=q['question'],
        options=q['options'],
        correct_answer=q['correct_answer'],
        points=10
    )
    db.session.add(assessment)

db.session.commit()
```

### Changing Difficulty Level

Edit `generate_advanced_assessments.py`:

```python
questions = generate_assessment_questions(
    topic=skill_name,
    num_questions=20,
    difficulty="intermediate"  # or "beginner"
)
```

## Troubleshooting

### "GEMINI_API_KEY not configured"

**Solution**: Add API key to `.env` file
```env
GEMINI_API_KEY=your-key-here
```

### "Rate limit exceeded"

**Solution**: Wait 1 minute and retry. The scripts include automatic delays.

### "No questions generated"

**Possible causes**:
1. API key invalid - Check key in Google AI Studio
2. Network issue - Check internet connection
3. API service down - Try again later

**Solution**: Script will retry once automatically

### "Database connection failed"

**Solution**: 
```bash
# Initialize database
python init_db.py

# Check DATABASE_URL in .env
# Ensure PostgreSQL is running
```

### Questions seem too easy/hard

**Solution**: Adjust difficulty in generation script:
- `difficulty="beginner"` - Basic concepts
- `difficulty="intermediate"` - Practical application
- `difficulty="advanced"` - Expert level (default)

## Performance Considerations

### Generation Time

- **1 skill**: ~3-5 seconds
- **10 skills**: ~5 minutes (with delays)
- **100 skills**: ~1 hour (with delays)

### Database Size

- **100 skills**: ~50 KB
- **2000 questions**: ~2-3 MB
- **Total**: Minimal impact

### API Costs

- **Gemini API**: Free tier sufficient
- **60 requests/minute**: Adequate for generation
- **No ongoing costs**: Questions stored in database

## Best Practices

1. **Start Small**: Use quick setup first
2. **Test Questions**: Review generated questions
3. **Iterate**: Add more skills gradually
4. **Monitor API**: Watch rate limits
5. **Backup Database**: Before large generations
6. **Review Quality**: Check question relevance
7. **Update Regularly**: Refresh questions periodically

## Future Enhancements

- [ ] Question difficulty adaptation
- [ ] Timed assessments
- [ ] Question explanations display
- [ ] Skill prerequisites
- [ ] Learning paths
- [ ] Progress tracking
- [ ] Retake functionality
- [ ] Question feedback system
- [ ] Multi-language support
- [ ] Custom question pools

## Support

For issues:
1. Check this documentation
2. Review error messages
3. Check API key configuration
4. Verify database connection
5. Check application logs

## Summary

The advanced assessment system provides:

✅ **100+ Skills** - Comprehensive coverage  
✅ **2000+ Questions** - Extensive question bank  
✅ **AI-Generated** - High-quality, relevant questions  
✅ **Advanced Level** - Tests real expertise  
✅ **Easy Setup** - Automated scripts  
✅ **Flexible** - Customizable and extensible  
✅ **Production-Ready** - Tested and reliable  

Ready to assess candidates across the full spectrum of technical and soft skills!
