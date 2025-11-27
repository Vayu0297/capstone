"""
Database initialization script for ⚡ SkillForge
Run this script to create tables and seed initial data
"""
from app import app
from models import (
    db, Skill, Job, Course, Assessment, MarketInsight,
    Candidate, CandidateSkill
)
from datetime import datetime

def init_database():
    """Create all database tables"""
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("[OK] Database tables created successfully!")

def seed_skills():
    """Seed initial skills data"""
    with app.app_context():
        skills_data = [
            # Data Science & Analytics
            "Data Science", "Data Analysis", "Machine Learning", "Deep Learning",
            "Statistics", "Python", "R Programming", "SQL", "Pandas", "NumPy",
            "Data Visualization", "Tableau", "Power BI", "Business Intelligence",
            "Predictive Analytics", "Data Mining", "Big Data", "Hadoop", "Spark",
            "ETL", "Data Engineering", "Data Warehousing",
            
            # Software Engineering
            "JavaScript", "TypeScript", "React", "Node.js", "Java", "C++", "C#",
            "Go", "Rust", "Docker", "Kubernetes", "AWS", "Azure", "GCP",
            "DevOps", "CI/CD", "Microservices", "REST API", "GraphQL",
            
            # AI & ML
            "TensorFlow", "PyTorch", "Scikit-learn", "Natural Language Processing",
            "Computer Vision", "Neural Networks", "Reinforcement Learning",
            "MLOps", "Model Deployment",
            
            # Database & Backend
            "PostgreSQL", "MongoDB", "Redis", "Elasticsearch", "NoSQL",
            "Database Design", "System Design", "Distributed Systems",
            
            # Frontend & Design
            "UI/UX Design", "Figma", "Adobe XD", "HTML/CSS", "Vue.js", "Angular",
            "User Research", "Prototyping", "Wireframing", "Design Systems",
            
            # Business & Soft Skills
            "Problem Solving", "Teamwork", "Communication", "Leadership",
            "Project Management", "Agile", "Scrum", "Product Management",
            "Business Analysis", "Stakeholder Management", "Risk Management",
            "Strategic Thinking", "Presentation Skills",
            
            # Domain-Specific
            "Financial Analysis", "Marketing Analytics", "Healthcare Analytics",
            "Cybersecurity", "Cloud Computing", "Blockchain", "IoT",
            "Mobile Development", "iOS", "Android", "Flutter", "React Native",
            "Excel", "Creativity"
        ]
        
        existing_skills = {skill.name for skill in Skill.query.all()}
        
        for skill_name in skills_data:
            if skill_name not in existing_skills:
                skill = Skill(name=skill_name)
                db.session.add(skill)
        
        db.session.commit()
        print(f"[OK] Seeded {len(skills_data)} skills")

def seed_jobs():
    """Seed initial jobs data"""
    with app.app_context():
        jobs_data = [
            {
                "title": "Software Engineer",
                "company": "Tech Corp",
                "required_skills": ["Python", "JavaScript", "SQL", "Problem Solving", "Teamwork"],
                "experience_years": 2,
                "salary_range": "$70,000 - $100,000",
                "location": "Remote",
                "description": "Develop and maintain web applications using modern technologies."
            },
            {
                "title": "Data Analyst",
                "company": "Data Insights Inc",
                "required_skills": ["Python", "SQL", "Data Analysis", "Statistics", "Excel"],
                "experience_years": 1,
                "salary_range": "$60,000 - $85,000",
                "location": "Hybrid",
                "description": "Analyze data to provide business insights and recommendations."
            },
            {
                "title": "UX Designer",
                "company": "Design Studio",
                "required_skills": ["UI/UX Design", "Figma", "User Research", "Prototyping", "Creativity"],
                "experience_years": 2,
                "salary_range": "$65,000 - $95,000",
                "location": "On-site",
                "description": "Create intuitive and engaging user experiences for digital products."
            },
            {
                "title": "Project Manager",
                "company": "Global Solutions",
                "required_skills": ["Project Management", "Leadership", "Communication", "Agile", "Risk Management"],
                "experience_years": 3,
                "salary_range": "$75,000 - $110,000",
                "location": "Hybrid",
                "description": "Lead cross-functional teams to deliver projects on time and within budget."
            },
            {
                "title": "Machine Learning Engineer",
                "company": "AI Innovations",
                "required_skills": ["Python", "Machine Learning", "TensorFlow", "Data Science", "Deep Learning"],
                "experience_years": 2,
                "salary_range": "$90,000 - $130,000",
                "location": "Remote",
                "description": "Build and deploy machine learning models for production systems."
            },
            {
                "title": "Data Scientist",
                "company": "Analytics Corp",
                "required_skills": ["Python", "Data Science", "Machine Learning", "Statistics", "SQL", "Data Analysis"],
                "experience_years": 2,
                "salary_range": "$95,000 - $140,000",
                "location": "Hybrid",
                "description": "Analyze complex datasets, build predictive models, and provide data-driven insights to drive business decisions."
            },
            {
                "title": "Senior Data Scientist",
                "company": "Tech Solutions Inc",
                "required_skills": ["Python", "Data Science", "Machine Learning", "Deep Learning", "Statistics", "Big Data", "Spark"],
                "experience_years": 4,
                "salary_range": "$120,000 - $180,000",
                "location": "Remote",
                "description": "Lead data science initiatives, develop advanced ML models, and mentor junior data scientists."
            },
            {
                "title": "Data Engineer",
                "company": "DataFlow Systems",
                "required_skills": ["Python", "SQL", "ETL", "Data Engineering", "Big Data", "Spark", "AWS"],
                "experience_years": 3,
                "salary_range": "$100,000 - $150,000",
                "location": "Hybrid",
                "description": "Design and build scalable data pipelines and infrastructure for data processing and analytics."
            },
            {
                "title": "Business Intelligence Analyst",
                "company": "Insight Analytics",
                "required_skills": ["SQL", "Data Analysis", "Tableau", "Power BI", "Business Intelligence", "Excel"],
                "experience_years": 2,
                "salary_range": "$70,000 - $100,000",
                "location": "Remote",
                "description": "Create dashboards and reports to help stakeholders make data-driven business decisions."
            },
            {
                "title": "MLOps Engineer",
                "company": "MLOps Solutions",
                "required_skills": ["Python", "Machine Learning", "Docker", "Kubernetes", "MLOps", "AWS", "CI/CD"],
                "experience_years": 3,
                "salary_range": "$110,000 - $160,000",
                "location": "Remote",
                "description": "Build and maintain ML infrastructure for model deployment, monitoring, and scaling."
            },
            {
                "title": "Data Analyst",
                "company": "Market Insights Ltd",
                "required_skills": ["Python", "SQL", "Data Analysis", "Statistics", "Excel", "Data Visualization"],
                "experience_years": 1,
                "salary_range": "$60,000 - $85,000",
                "location": "On-site",
                "description": "Analyze market trends, customer behavior, and business metrics to support strategic decisions."
            },
            {
                "title": "Research Scientist (AI/ML)",
                "company": "AI Research Labs",
                "required_skills": ["Python", "Machine Learning", "Deep Learning", "Neural Networks", "Research", "PyTorch"],
                "experience_years": 3,
                "salary_range": "$130,000 - $200,000",
                "location": "Hybrid",
                "description": "Conduct cutting-edge research in AI/ML, publish papers, and develop novel algorithms."
            }
        ]
        
        for job_data in jobs_data:
            # Check if job already exists
            existing_job = Job.query.filter_by(
                title=job_data["title"],
                company=job_data["company"]
            ).first()
            
            if not existing_job:
                job = Job(
                    title=job_data["title"],
                    company=job_data["company"],
                    experience_years=job_data["experience_years"],
                    salary_range=job_data["salary_range"],
                    location=job_data["location"],
                    description=job_data["description"]
                )
                
                # Add required skills
                for skill_name in job_data["required_skills"]:
                    skill = Skill.query.filter_by(name=skill_name).first()
                    if skill:
                        job.required_skills.append(skill)
                
                db.session.add(job)
        
        db.session.commit()
        print(f"[OK] Seeded {len(jobs_data)} jobs")

def seed_courses():
    """Seed initial courses data"""
    with app.app_context():
        courses_data = [
            {
                "title": "Python Programming Fundamentals",
                "provider": "Tech Academy",
                "skills_covered": ["Python", "Programming", "Problem Solving"],
                "duration": "8 weeks",
                "level": "Beginner",
                "format": "Online",
                "price": "$299",
                "description": "Learn Python from scratch with hands-on projects."
            },
            {
                "title": "Advanced Data Analysis with SQL",
                "provider": "Data School",
                "skills_covered": ["SQL", "Data Analysis", "Database Management"],
                "duration": "6 weeks",
                "level": "Intermediate",
                "format": "Online",
                "price": "$399",
                "description": "Master SQL for complex data queries and analysis."
            },
            {
                "title": "UI/UX Design Masterclass",
                "provider": "Design Institute",
                "skills_covered": ["UI/UX Design", "Figma", "User Research", "Prototyping"],
                "duration": "10 weeks",
                "level": "Intermediate",
                "format": "Hybrid",
                "price": "$599",
                "description": "Comprehensive course on modern UI/UX design principles."
            },
            {
                "title": "Agile Project Management Certification",
                "provider": "PM Institute",
                "skills_covered": ["Project Management", "Agile", "Leadership", "Communication"],
                "duration": "12 weeks",
                "level": "Advanced",
                "format": "Online",
                "price": "$799",
                "description": "Get certified in Agile methodologies and project management."
            },
            {
                "title": "Machine Learning Bootcamp",
                "provider": "AI Academy",
                "skills_covered": ["Python", "Machine Learning", "TensorFlow", "Data Science"],
                "duration": "16 weeks",
                "level": "Advanced",
                "format": "Online",
                "price": "$1,299",
                "description": "Intensive bootcamp covering ML algorithms and frameworks."
            }
        ]
        
        for course_data in courses_data:
            # Check if course already exists
            existing_course = Course.query.filter_by(
                title=course_data["title"],
                provider=course_data["provider"]
            ).first()
            
            if not existing_course:
                course = Course(
                    title=course_data["title"],
                    provider=course_data["provider"],
                    duration=course_data["duration"],
                    level=course_data["level"],
                    format_type=course_data["format"],
                    price=course_data["price"],
                    description=course_data["description"]
                )
                
                # Add skills covered
                for skill_name in course_data["skills_covered"]:
                    skill = Skill.query.filter_by(name=skill_name).first()
                    if skill:
                        course.skills_covered.append(skill)
                
                db.session.add(course)
        
        db.session.commit()
        print(f"[OK] Seeded {len(courses_data)} courses")

def seed_assessments():
    """Seed initial assessments data"""
    with app.app_context():
        assessments_data = [
            {
                "skill": "Python",
                "question": "What is the output of: print([x*2 for x in range(5)])",
                "options": ["[0, 2, 4, 6, 8]", "[2, 4, 6, 8, 10]", "[0, 1, 2, 3, 4]", "[1, 2, 3, 4, 5]"],
                "correct": 0,
                "points": 10
            },
            {
                "skill": "Python",
                "question": "Which method is used to add an item to a list?",
                "options": ["add()", "append()", "insert()", "Both append() and insert()"],
                "correct": 3,
                "points": 10
            },
            {
                "skill": "SQL",
                "question": "What does SQL stand for?",
                "options": ["Structured Query Language", "Simple Query Language", "Standard Query Language", "Sequential Query Language"],
                "correct": 0,
                "points": 10
            },
            {
                "skill": "SQL",
                "question": "Which clause is used to filter records?",
                "options": ["SELECT", "WHERE", "FROM", "ORDER BY"],
                "correct": 1,
                "points": 10
            },
            {
                "skill": "Problem Solving",
                "question": "What is the time complexity of binary search?",
                "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
                "correct": 1,
                "points": 10
            },
            {
                "skill": "Teamwork",
                "question": "In a team conflict, the best approach is:",
                "options": ["Avoid the conflict", "Address it directly and collaboratively", "Let others handle it", "Escalate immediately"],
                "correct": 1,
                "points": 10
            },
            {
                "skill": "Communication",
                "question": "Active listening involves:",
                "options": ["Just hearing words", "Understanding, responding, and remembering", "Interrupting to clarify", "Taking notes only"],
                "correct": 1,
                "points": 10
            },
            {
                "skill": "Data Analysis",
                "question": "What is the purpose of data visualization?",
                "options": ["To make data pretty", "To communicate insights effectively", "To store data", "To delete data"],
                "correct": 1,
                "points": 10
            },
            {
                "skill": "Machine Learning",
                "question": "What is overfitting in machine learning?",
                "options": ["Model performs well on training but poorly on test data", "Model performs poorly on both", "Model performs well on both", "Model is too simple"],
                "correct": 0,
                "points": 10
            },
            {
                "skill": "Leadership",
                "question": "A good leader should:",
                "options": ["Make all decisions alone", "Empower and guide team members", "Avoid responsibility", "Focus only on tasks"],
                "correct": 1,
                "points": 10
            }
        ]
        
        for assessment_data in assessments_data:
            skill = Skill.query.filter_by(name=assessment_data["skill"]).first()
            if skill:
                existing_assessment = Assessment.query.filter_by(
                    skill_id=skill.id,
                    question=assessment_data["question"]
                ).first()
                
                if not existing_assessment:
                    assessment = Assessment(
                        skill_id=skill.id,
                        question=assessment_data["question"],
                        options=assessment_data["options"],
                        correct_answer=assessment_data["correct"],
                        points=assessment_data["points"]
                    )
                    db.session.add(assessment)
        
        db.session.commit()
        print(f"[OK] Seeded {len(assessments_data)} assessments")

def seed_market_insights():
    """Seed initial market insights data"""
    with app.app_context():
        # Clear existing insights
        MarketInsight.query.delete()
        
        # Trending skills
        trending_skills = ["Python", "Machine Learning", "Cloud Computing", "Data Science", "Cybersecurity"]
        for rank, skill_name in enumerate(trending_skills, 1):
            insight = MarketInsight(
                insight_type="trending_skills",
                name=skill_name,
                rank=rank
            )
            db.session.add(insight)
        
        # Trending jobs
        trending_jobs = ["Software Engineer", "Data Scientist", "Cloud Architect", "DevOps Engineer"]
        for rank, job_name in enumerate(trending_jobs, 1):
            insight = MarketInsight(
                insight_type="trending_jobs",
                name=job_name,
                rank=rank
            )
            db.session.add(insight)
        
        # Salary benchmarks
        salary_benchmarks = {
            "Software Engineer": "$85,000",
            "Data Analyst": "$72,000",
            "UX Designer": "$80,000",
            "Project Manager": "$92,000",
            "Machine Learning Engineer": "$110,000"
        }
        for role, salary in salary_benchmarks.items():
            insight = MarketInsight(
                insight_type="salary_benchmark",
                name=role,
                value=salary
            )
            db.session.add(insight)
        
        # Skill demand scores
        skill_demand = {
            "Python": 85,
            "JavaScript": 78,
            "SQL": 72,
            "Machine Learning": 88,
            "Cloud Computing": 82
        }
        for skill_name, score in skill_demand.items():
            insight = MarketInsight(
                insight_type="skill_demand",
                name=skill_name,
                score=score
            )
            db.session.add(insight)
        
        db.session.commit()
        print("[OK] Seeded market insights")

def main():
    """Main initialization function"""
    print("=" * 50)
    print("⚡ SkillForge Database Initialization")
    print("=" * 50)
    
    init_database()
    seed_skills()
    seed_jobs()
    seed_courses()
    seed_assessments()
    seed_market_insights()
    
    print("=" * 50)
    print("[OK] Database initialization completed successfully!")
    print("=" * 50)

if __name__ == '__main__':
    main()

