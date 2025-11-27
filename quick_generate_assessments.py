"""
Quick script to generate assessments for priority skills
Run this to quickly add 20 advanced questions for top 10 skills
"""

import sys
from app import app
from models import db, Skill, Assessment
from gemini_service import generate_assessment_questions
from config import Config


# Top 10 priority skills with high demand
PRIORITY_SKILLS = [
    "Python",
    "Java",
    "SQL",
    "Machine Learning",
    "Data Science",
    "JavaScript",
    "AWS",
    "React",
    "Statistics",
    "Docker",
]


def quick_generate():
    """Quick generation for priority skills"""
    
    print("=" * 70)
    print("Quick Assessment Generation - Priority Skills")
    print("=" * 70)
    print()
    
    # Check Gemini API
    if not Config.GEMINI_API_KEY:
        print("❌ Error: GEMINI_API_KEY not configured")
        print("\nAdd to .env file:")
        print("GEMINI_API_KEY=your-api-key-here")
        print("\nGet key from: https://makersuite.google.com/app/apikey")
        return False
    
    print("✓ Gemini API configured")
    print(f"✓ Generating 20 advanced questions for {len(PRIORITY_SKILLS)} skills")
    print()
    
    total_generated = 0
    
    with app.app_context():
        for i, skill_name in enumerate(PRIORITY_SKILLS, 1):
            print(f"[{i}/{len(PRIORITY_SKILLS)}] {skill_name}...", end=" ", flush=True)
            
            # Get or create skill
            skill = Skill.query.filter_by(name=skill_name).first()
            if not skill:
                category = "Technical"
                if skill_name in ["Statistics", "Data Science"]:
                    category = "Analytics"
                skill = Skill(name=skill_name, category=category)
                db.session.add(skill)
                db.session.flush()
            
            # Check existing questions
            existing = Assessment.query.filter_by(skill_id=skill.id).count()
            
            if existing >= 20:
                print(f"✓ Already has {existing} questions")
                continue
            
            # Generate questions
            try:
                questions = generate_assessment_questions(
                    topic=skill_name,
                    num_questions=20,
                    difficulty="advanced"
                )
                
                if questions:
                    # Save questions
                    added = 0
                    for q in questions:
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
                    total_generated += added
                    print(f"✓ Added {added} questions (total: {existing + added})")
                else:
                    print("✗ Failed to generate")
            except Exception as e:
                print(f"✗ Error: {e}")
            
            # Small delay
            import time
            time.sleep(1)
    
    print()
    print("=" * 70)
    print(f"✓ Complete! Generated {total_generated} new questions")
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. python app.py")
    print("2. Visit: http://localhost:5000/assessment")
    print()
    
    return True


if __name__ == "__main__":
    with app.app_context():
        # Check database
        try:
            db.session.execute(db.text('SELECT 1'))
        except Exception as e:
            print(f"❌ Database error: {e}")
            print("\nRun: python init_db.py")
            sys.exit(1)
        
        quick_generate()
