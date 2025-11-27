"""
Seed all skills into the database
Run this before generating assessments
"""

from app import app
from models import db, Skill


# Comprehensive list of all skills
ALL_SKILLS = {
    "Programming Languages": [
        "Python",
        "Java",
        "JavaScript",
        "TypeScript",
        "C++",
        "C#",
        "Go",
        "Rust",
        "PHP",
        "Ruby",
        "Swift",
        "Kotlin",
        "Scala",
    ],
    
    "Data Science & Analytics": [
        "Data Science",
        "Data Analysis",
        "Machine Learning",
        "Deep Learning",
        "Statistics",
        "Predictive Analytics",
        "Data Mining",
        "Big Data",
        "Data Visualization",
        "Business Intelligence",
        "A/B Testing",
        "Statistical Modeling",
    ],
    
    "Databases": [
        "SQL",
        "PostgreSQL",
        "MySQL",
        "MongoDB",
        "Redis",
        "Elasticsearch",
        "Database Design",
        "NoSQL",
        "Oracle",
        "Cassandra",
        "DynamoDB",
    ],
    
    "Web Development": [
        "React",
        "Angular",
        "Vue.js",
        "Node.js",
        "HTML/CSS",
        "REST API",
        "GraphQL",
        "Web Development",
        "Express.js",
        "Django",
        "Flask",
        "Spring Boot",
    ],
    
    "Cloud & DevOps": [
        "AWS",
        "Azure",
        "GCP",
        "Docker",
        "Kubernetes",
        "DevOps",
        "CI/CD",
        "Microservices",
        "System Design",
        "Terraform",
        "Jenkins",
        "GitLab CI",
    ],
    
    "Data Engineering": [
        "Apache Spark",
        "Hadoop",
        "ETL",
        "Data Engineering",
        "Data Warehousing",
        "Airflow",
        "Kafka",
        "Data Pipelines",
    ],
    
    "AI & ML Tools": [
        "TensorFlow",
        "PyTorch",
        "Scikit-learn",
        "Keras",
        "Natural Language Processing",
        "Computer Vision",
        "Neural Networks",
        "Reinforcement Learning",
        "MLOps",
    ],
    
    "Data Science Libraries": [
        "Pandas",
        "NumPy",
        "Matplotlib",
        "Seaborn",
        "R Programming",
        "SciPy",
        "Plotly",
    ],
    
    "Visualization Tools": [
        "Tableau",
        "Power BI",
        "Looker",
        "D3.js",
    ],
    
    "Soft Skills": [
        "Problem Solving",
        "Communication",
        "Teamwork",
        "Leadership",
        "Project Management",
        "Agile",
        "Scrum",
        "Critical Thinking",
        "Time Management",
        "Presentation Skills",
        "Stakeholder Management",
        "Strategic Thinking",
    ],
    
    "Security": [
        "Cybersecurity",
        "Network Security",
        "Application Security",
        "Penetration Testing",
        "Security Architecture",
    ],
    
    "Other Technical": [
        "Git",
        "Linux",
        "Distributed Systems",
        "Algorithms",
        "Data Structures",
        "System Architecture",
        "API Design",
        "Testing",
        "Performance Optimization",
    ],
    
    "Mobile Development": [
        "iOS",
        "Android",
        "React Native",
        "Flutter",
        "Mobile Development",
    ],
    
    "Business & Domain": [
        "Product Management",
        "Business Analysis",
        "Financial Analysis",
        "Marketing Analytics",
        "Risk Management",
        "Domain Knowledge",
    ],
}


def seed_all_skills():
    """Add all skills to database"""
    
    print("=" * 70)
    print("Seeding Skills Database")
    print("=" * 70)
    print()
    
    with app.app_context():
        total_added = 0
        total_existing = 0
        
        for category, skills in ALL_SKILLS.items():
            print(f"\n{category}:")
            print("-" * 70)
            
            for skill_name in skills:
                # Check if skill exists
                existing = Skill.query.filter_by(name=skill_name).first()
                
                if existing:
                    print(f"  ✓ {skill_name:30} (already exists)")
                    total_existing += 1
                else:
                    # Determine category type
                    if category == "Soft Skills":
                        cat_type = "Soft"
                    elif category in ["Data Science & Analytics", "Visualization Tools"]:
                        cat_type = "Analytics"
                    elif category in ["Business & Domain"]:
                        cat_type = "Domain"
                    else:
                        cat_type = "Technical"
                    
                    # Create skill
                    skill = Skill(name=skill_name, category=cat_type)
                    db.session.add(skill)
                    print(f"  + {skill_name:30} (added)")
                    total_added += 1
        
        # Commit all changes
        db.session.commit()
        
        # Summary
        print("\n" + "=" * 70)
        print("Summary")
        print("=" * 70)
        print(f"Skills added: {total_added}")
        print(f"Skills already existed: {total_existing}")
        print(f"Total skills in database: {Skill.query.count()}")
        print()
        
        # Show category breakdown
        print("Skills by category:")
        categories = db.session.query(
            Skill.category, 
            db.func.count(Skill.id)
        ).group_by(Skill.category).all()
        
        for cat, count in categories:
            print(f"  {cat:15} {count:3} skills")
        
        print()
        print("✓ Skills seeding complete!")
        print()
        print("Next steps:")
        print("1. Generate assessments: python quick_generate_assessments.py")
        print("2. Or use full generator: python generate_advanced_assessments.py")
        print()


if __name__ == "__main__":
    seed_all_skills()
