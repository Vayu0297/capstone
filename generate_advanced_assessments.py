"""
Generate Advanced Assessment Questions using Gemini AI
Creates 20+ questions for each skill at advanced level
"""

import os
import sys
from app import app
from models import db, Skill, Assessment
from gemini_service import generate_assessment_questions
from config import Config


# Comprehensive list of IT and technical skills
SKILLS_TO_ASSESS = [
    # Programming Languages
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
    
    # Data Science & Analytics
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
    
    # Databases
    "SQL",
    "PostgreSQL",
    "MySQL",
    "MongoDB",
    "Redis",
    "Elasticsearch",
    "Database Design",
    "NoSQL",
    
    # Web Development
    "React",
    "Angular",
    "Vue.js",
    "Node.js",
    "HTML/CSS",
    "REST API",
    "GraphQL",
    "Web Development",
    
    # Cloud & DevOps
    "AWS",
    "Azure",
    "GCP",
    "Docker",
    "Kubernetes",
    "DevOps",
    "CI/CD",
    "Microservices",
    "System Design",
    
    # Data Engineering
    "Apache Spark",
    "Hadoop",
    "ETL",
    "Data Engineering",
    "Data Warehousing",
    "Airflow",
    
    # AI & ML Tools
    "TensorFlow",
    "PyTorch",
    "Scikit-learn",
    "Keras",
    "Natural Language Processing",
    "Computer Vision",
    "Neural Networks",
    
    # Data Science Libraries
    "Pandas",
    "NumPy",
    "Matplotlib",
    "Seaborn",
    "R Programming",
    
    # Visualization Tools
    "Tableau",
    "Power BI",
    
    # Soft Skills
    "Problem Solving",
    "Communication",
    "Teamwork",
    "Leadership",
    "Project Management",
    "Agile",
    "Scrum",
    
    # Security
    "Cybersecurity",
    "Network Security",
    
    # Other Technical
    "Git",
    "Linux",
    "Distributed Systems",
    "Algorithms",
    "Data Structures",
]


def check_gemini_configuration():
    """Check if Gemini API is configured"""
    if not Config.GEMINI_API_KEY:
        print("❌ Error: GEMINI_API_KEY not configured")
        print("\nPlease add your Gemini API key to .env file:")
        print("GEMINI_API_KEY=your-api-key-here")
        print("\nGet your API key from: https://makersuite.google.com/app/apikey")
        return False
    return True


def generate_questions_for_skill(skill_name: str, num_questions: int = 20) -> list:
    """Generate advanced questions for a specific skill"""
    print(f"\n  Generating {num_questions} advanced questions for: {skill_name}")
    
    try:
        questions = generate_assessment_questions(
            topic=skill_name,
            num_questions=num_questions,
            difficulty="advanced"
        )
        
        if questions and len(questions) > 0:
            print(f"  ✓ Generated {len(questions)} questions")
            return questions
        else:
            print(f"  ⚠️  No questions generated, retrying...")
            # Retry once
            questions = generate_assessment_questions(
                topic=skill_name,
                num_questions=num_questions,
                difficulty="advanced"
            )
            if questions:
                print(f"  ✓ Generated {len(questions)} questions on retry")
                return questions
            else:
                print(f"  ✗ Failed to generate questions")
                return []
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return []


def save_questions_to_database(skill_name: str, questions: list) -> int:
    """Save generated questions to database"""
    if not questions:
        return 0
    
    # Get or create skill
    skill = Skill.query.filter_by(name=skill_name).first()
    if not skill:
        # Determine category
        category = "Technical"
        if skill_name in ["Problem Solving", "Communication", "Teamwork", "Leadership", 
                         "Project Management", "Agile", "Scrum"]:
            category = "Soft"
        elif skill_name in ["Data Science", "Data Analysis", "Statistics", "Business Intelligence"]:
            category = "Analytics"
        
        skill = Skill(name=skill_name, category=category)
        db.session.add(skill)
        db.session.flush()
    
    # Check existing questions
    existing_count = Assessment.query.filter_by(skill_id=skill.id).count()
    
    # Add new questions
    added = 0
    for q in questions:
        # Check if question already exists (by question text)
        existing = Assessment.query.filter_by(
            skill_id=skill.id,
            question=q['question']
        ).first()
        
        if not existing:
            assessment = Assessment(
                skill_id=skill.id,
                question=q['question'],
                options=q['options'],
                correct_answer=q['correct_answer'],
                points=q.get('points', 10)
            )
            db.session.add(assessment)
            added += 1
    
    db.session.commit()
    
    total = existing_count + added
    print(f"  ✓ Saved {added} new questions (total: {total})")
    return added


def generate_all_assessments(skills_list: list = None, questions_per_skill: int = 20):
    """Generate assessments for all skills"""
    if skills_list is None:
        skills_list = SKILLS_TO_ASSESS
    
    print("=" * 70)
    print("Advanced Assessment Generation")
    print("=" * 70)
    print(f"\nGenerating {questions_per_skill} advanced questions for {len(skills_list)} skills")
    print("This may take several minutes...\n")
    
    total_generated = 0
    total_saved = 0
    failed_skills = []
    
    for i, skill_name in enumerate(skills_list, 1):
        print(f"[{i}/{len(skills_list)}] Processing: {skill_name}")
        
        # Generate questions
        questions = generate_questions_for_skill(skill_name, questions_per_skill)
        
        if questions:
            # Save to database
            saved = save_questions_to_database(skill_name, questions)
            total_generated += len(questions)
            total_saved += saved
        else:
            failed_skills.append(skill_name)
        
        # Small delay to avoid rate limiting
        import time
        time.sleep(1)
    
    # Summary
    print("\n" + "=" * 70)
    print("Generation Complete!")
    print("=" * 70)
    print(f"\nTotal questions generated: {total_generated}")
    print(f"Total questions saved: {total_saved}")
    print(f"Skills processed: {len(skills_list) - len(failed_skills)}/{len(skills_list)}")
    
    if failed_skills:
        print(f"\n⚠️  Failed to generate questions for {len(failed_skills)} skills:")
        for skill in failed_skills:
            print(f"  - {skill}")
    
    # Show database stats
    with app.app_context():
        total_skills = Skill.query.count()
        total_assessments = Assessment.query.count()
        print(f"\nDatabase Statistics:")
        print(f"  Total skills: {total_skills}")
        print(f"  Total assessment questions: {total_assessments}")
        print(f"  Average questions per skill: {total_assessments / total_skills:.1f}")


def show_skill_statistics():
    """Show statistics for existing assessments"""
    print("\n" + "=" * 70)
    print("Current Assessment Statistics")
    print("=" * 70)
    
    skills = Skill.query.all()
    
    if not skills:
        print("\nNo skills found in database.")
        return
    
    print(f"\nTotal Skills: {len(skills)}")
    print("\nQuestions per skill:")
    print("-" * 70)
    
    skills_with_questions = []
    skills_without_questions = []
    
    for skill in skills:
        count = Assessment.query.filter_by(skill_id=skill.id).count()
        if count > 0:
            skills_with_questions.append((skill.name, count))
        else:
            skills_without_questions.append(skill.name)
    
    # Sort by question count
    skills_with_questions.sort(key=lambda x: x[1], reverse=True)
    
    for skill_name, count in skills_with_questions:
        bar = "█" * min(count, 50)
        print(f"{skill_name:30} {count:3} {bar}")
    
    if skills_without_questions:
        print(f"\n⚠️  Skills without questions ({len(skills_without_questions)}):")
        for skill in skills_without_questions[:10]:
            print(f"  - {skill}")
        if len(skills_without_questions) > 10:
            print(f"  ... and {len(skills_without_questions) - 10} more")


def main():
    """Main function"""
    print("=" * 70)
    print("⚡ SkillForge Advanced Assessment Generator")
    print("=" * 70)
    print()
    
    # Check Gemini configuration
    if not check_gemini_configuration():
        sys.exit(1)
    
    # Check database connection
    try:
        with app.app_context():
            db.session.execute(db.text('SELECT 1'))
            print("✓ Database connection successful\n")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Database is initialized: python init_db.py")
        print("3. DATABASE_URL is correct in .env")
        sys.exit(1)
    
    # Show current statistics
    with app.app_context():
        show_skill_statistics()
    
    # Ask user what to do
    print("\n" + "=" * 70)
    print("Options:")
    print("=" * 70)
    print("1. Generate questions for ALL skills (70+ skills, ~1400 questions)")
    print("2. Generate questions for TOP 10 priority skills")
    print("3. Generate questions for specific skills")
    print("4. Show statistics only")
    print("5. Exit")
    print()
    
    choice = input("Enter your choice (1-5): ").strip()
    
    if choice == "1":
        # Generate for all skills
        confirm = input(f"\nThis will generate ~{len(SKILLS_TO_ASSESS) * 20} questions. Continue? (y/n): ")
        if confirm.lower() == 'y':
            with app.app_context():
                generate_all_assessments(SKILLS_TO_ASSESS, 20)
    
    elif choice == "2":
        # Top 10 priority skills
        priority_skills = [
            "Python",
            "Java",
            "SQL",
            "Machine Learning",
            "Data Science",
            "JavaScript",
            "AWS",
            "React",
            "Statistics",
            "Docker"
        ]
        print(f"\nGenerating questions for: {', '.join(priority_skills)}")
        confirm = input("Continue? (y/n): ")
        if confirm.lower() == 'y':
            with app.app_context():
                generate_all_assessments(priority_skills, 20)
    
    elif choice == "3":
        # Specific skills
        print("\nAvailable skills:")
        for i, skill in enumerate(SKILLS_TO_ASSESS, 1):
            print(f"{i:2}. {skill}")
        print()
        
        indices = input("Enter skill numbers (comma-separated, e.g., 1,2,5): ").strip()
        try:
            selected_indices = [int(x.strip()) - 1 for x in indices.split(',')]
            selected_skills = [SKILLS_TO_ASSESS[i] for i in selected_indices if 0 <= i < len(SKILLS_TO_ASSESS)]
            
            if selected_skills:
                print(f"\nSelected skills: {', '.join(selected_skills)}")
                num_questions = input("Questions per skill (default 20): ").strip()
                num_questions = int(num_questions) if num_questions else 20
                
                with app.app_context():
                    generate_all_assessments(selected_skills, num_questions)
            else:
                print("No valid skills selected.")
        except Exception as e:
            print(f"Error: {e}")
    
    elif choice == "4":
        # Just show statistics
        print("\n✓ Statistics displayed above")
    
    else:
        print("\nExiting...")
        sys.exit(0)
    
    print("\n" + "=" * 70)
    print("Done!")
    print("=" * 70)
    print("\nNext steps:")
    print("1. Start the application: python app.py")
    print("2. Take the assessment: http://localhost:5000/assessment")
    print("3. View your results and recommendations")
    print()


if __name__ == "__main__":
    main()
