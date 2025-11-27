# ⚡ SkillForge - Smart Competency Diagnostic Platform

A comprehensive employment platform that provides AI-powered job matching, skill gap analysis, personalized training recommendations, and skills verification. SkillForge helps job seekers identify their strengths, bridge skill gaps, and connect with suitable employment opportunities.

## 🌟 Features

### 1. **AI-Powered Job/Training Recommendation System**
- Analyzes candidate profiles using multiple data points (skills, experience, preferences)
- Recommends suitable job opportunities based on competency scores
- Suggests relevant courses from **Coursera, Udemy, edX, and LinkedIn Learning**
- Real-time course search across multiple platforms

### 2. **Skill Gap Analysis and Recommendations**
- Assesses candidate competencies against job role requirements
- Identifies areas for improvement
- Provides tailored recommendations for online courses and training programs

### 3. **Adaptive Learning Pathways**
- Personalized learning paths based on candidate progress
- Mix of micro-courses, webinars, and hands-on projects
- Content relevant to current job market demands

### 4. **Real-Time Job Market Insights**
- Dashboard displaying trending jobs, skills in demand, and salary benchmarks
- Data analytics providing insights into job market trends
- Forecasts future skill requirements

### 5. **Skills Verification and Certification**
- System for verifying skills and certifying competencies
- Assessments to validate skill levels
- Digital certificates for skills scoring 70% or above

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- PostgreSQL 12 or higher

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SkillForge
   ```

2. **Set up PostgreSQL Database**
   - Install PostgreSQL from [postgresql.org](https://www.postgresql.org/download/)
   - Create a database: `CREATE DATABASE "neur nova";`
   - See [DATABASE_SETUP.md](DATABASE_SETUP.md) for detailed instructions

3. **Configure Environment Variables**
   - Copy `.env.example` to `.env`
   - Update database connection string:
     ```env
     DATABASE_URL=postgresql://username:password@localhost:5432/neur nova
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Initialize Database**
   ```bash
   python init_db.py
   ```
   This will create tables and seed initial data.

6. **Add Courses from Multiple Platforms**
   ```bash
   python setup_courses.py
   ```
   This will add 25+ curated courses from Coursera, Udemy, edX, and LinkedIn Learning.

7. **Set Up Advanced Assessments** (Recommended)
   ```bash
   python setup_complete_assessments.py
   ```
   This will:
   - Add 100+ technical and soft skills
   - Generate 20 advanced questions per skill using Gemini AI
   - Create a comprehensive assessment system
   
   **Quick option** (Top 10 skills only):
   ```bash
   python seed_skills.py
   python quick_generate_assessments.py
   ```

8. **Run the application**
   ```bash
   python app.py
   ```

9. **Access the application**
   - Open your browser and navigate to `http://localhost:5000`

### Optional: Configure External Course APIs

For live course data from external platforms, add these to your `.env`:

```env
# Coursera API
COURSERA_API_KEY=your-api-key

# Udemy API
UDEMY_CLIENT_ID=your-client-id
UDEMY_CLIENT_SECRET=your-client-secret

# RapidAPI (for LinkedIn Learning)
RAPIDAPI_KEY=your-api-key
```

See [COURSE_INTEGRATION.md](COURSE_INTEGRATION.md) for detailed API setup instructions.

## 📋 Usage Guide

### Step 1: Take the Assessment
1. Click "Start Assessment" on the homepage
2. Answer all competency diagnostic questions
3. Questions cover various skills including:
   - Technical skills (Python, SQL, etc.)
   - Soft skills (Problem Solving, Teamwork, Communication, etc.)
   - Domain-specific knowledge

### Step 2: View Your Profile Score
- After completing the assessment, you'll see:
  - Overall profile score (percentage)
  - Individual skill scores with visual breakdown
  - Skill strengths and areas for improvement

### Step 3: Explore Job Recommendations
- View AI-powered job recommendations matched to your skills
- See match scores indicating compatibility
- Identify skill gaps for each recommended position

### Step 4: Bridge Skill Gaps
- Review identified skill gaps
- Browse recommended training courses from **Coursera, Udemy, edX, and LinkedIn Learning**
- Courses are matched to address specific skill deficiencies
- Filter by platform, level, and price
- View course ratings, duration, and direct links

### Step 5: Get Certified
- Access certification page for skills where you scored 70% or above
- Download or print your digital certificates
- Use certificates to showcase your competencies

## 🏗️ Project Structure

```
SkillForge/
├── app.py                 # Main Flask application
├── models.py              # SQLAlchemy database models
├── config.py              # Configuration settings
├── init_db.py             # Database initialization script
├── requirements.txt        # Python dependencies
├── README.md              # Project documentation
├── DATABASE_SETUP.md      # PostgreSQL setup guide
├── .env.example           # Environment variables template
├── templates/             # HTML templates
│   ├── index.html        # Homepage
│   ├── assessment.html   # Assessment page
│   ├── dashboard.html    # Main dashboard
│   └── certification.html # Certification page
└── static/               # Static files
    └── style.css         # Stylesheet
```

## 🎯 Key Components

### Recommendation Engine
- **Job Matching Algorithm**: Calculates compatibility scores based on skill matches and competency levels
- **Course Recommendation**: Matches courses to skill gaps with relevance scoring
- **Skill Gap Analysis**: Identifies deficiencies and suggests improvement paths

### Assessment System
- Multiple-choice questions covering various competencies
- Point-based scoring system
- Skill-specific evaluation
- Real-time progress tracking

### Dashboard Features
- Profile score visualization
- Job recommendations with match percentages
- Skill gap identification
- Course recommendations
- Market insights and trends
- Certification status

## 🎨 UI/UX Features

- Modern, responsive design
- Gradient backgrounds and smooth animations
- Color-coded skill indicators
- Interactive charts and visualizations
- Mobile-friendly interface
- Progress tracking during assessment

## 📊 Database Schema

The application uses PostgreSQL with the following main tables:

### Core Tables
- **candidate** - Stores candidate profiles and overall scores
- **skill** - Stores available skills
- **candidate_skill** - Stores individual skill scores for candidates
- **job** - Stores job listings
- **course** - Stores training courses
- **assessment** - Stores assessment questions
- **market_insight** - Stores market insights and trends

### Relationships
- Jobs and Skills: Many-to-many (via `job_skills` table)
- Courses and Skills: Many-to-many (via `course_skills` table)
- Candidates and Skills: One-to-many (via `candidate_skill` table)

See `models.py` for detailed schema definitions.

## 🔧 Customization

### Adding New Skills
Use the database directly or add via Python:
```python
from app import app
from models import db, Skill

with app.app_context():
    skill = Skill(name="New Skill", category="Technical")
    db.session.add(skill)
    db.session.commit()
```

### Adding Assessment Questions
Add questions via database or Python:
```python
from app import app
from models import db, Assessment, Skill

with app.app_context():
    skill = Skill.query.filter_by(name="Python").first()
    assessment = Assessment(
        skill_id=skill.id,
        question="Your question?",
        options=["Option 1", "Option 2", "Option 3", "Option 4"],
        correct_answer=0,
        points=10
    )
    db.session.add(assessment)
    db.session.commit()
```

### Adding Jobs and Courses
Use the database models or modify `init_db.py` to add more seed data.

## 🌍 UN Sustainable Development Goals

This project supports:
- **SDG 4 - Quality Education**: Promoting inclusive and equitable quality education through personalized learning pathways
- **SDG 8 - Decent Work and Economic Growth**: Connecting job seekers with meaningful employment opportunities
- **SDG 9 - Industry, Innovation and Infrastructure**: Fostering innovation in employment matching and skill development

## 🎓 Course Integration

SkillForge integrates with multiple learning platforms:

- **Coursera**: University courses and professional certificates
- **Udemy**: Practical skill-based courses
- **edX**: Academic courses from top universities  
- **LinkedIn Learning**: Professional development courses

### Features:
- 25+ pre-seeded courses in database
- Real-time course search (with API keys)
- Platform-specific filtering
- Personalized recommendations based on skill gaps
- Course ratings, pricing, and direct enrollment links

See [COURSE_INTEGRATION.md](COURSE_INTEGRATION.md) for setup details.

## 🚧 Future Enhancements

- [x] User authentication and profiles
- [x] Database integration (PostgreSQL)
- [x] Integration with job boards (Indeed, Google Jobs)
- [x] Multi-platform course integration
- [ ] Machine learning model for improved recommendations
- [ ] Real-time chat support
- [ ] Advanced analytics and reporting
- [ ] Multi-language support
- [ ] Mobile app development
- [ ] Video interview assessments
- [ ] Portfolio integration
- [ ] Course completion tracking
- [ ] Learning path builder

## 📝 License

This project is part of a capstone project for educational purposes.

## 👥 Contributing

This is a capstone project. For suggestions or improvements, please contact the development team.

## 📧 Contact

For questions or support, please refer to the project documentation or contact the development team.

---

**⚡ SkillForge** - Empowering careers through intelligent assessment and personalized recommendations.

