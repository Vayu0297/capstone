"""
Complete Assessment Setup
Runs all necessary steps to set up comprehensive assessments
"""

import sys
import subprocess
from app import app
from models import db, Skill, Assessment
from config import Config


def check_prerequisites():
    """Check if all prerequisites are met"""
    print("=" * 70)
    print("Checking Prerequisites")
    print("=" * 70)
    print()
    
    issues = []
    
    # Check database connection
    try:
        with app.app_context():
            db.session.execute(db.text('SELECT 1'))
        print("✓ Database connection successful")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        issues.append("Database not accessible. Run: python init_db.py")
    
    # Check Gemini API key
    if Config.GEMINI_API_KEY:
        print("✓ Gemini API key configured")
    else:
        print("✗ Gemini API key not configured")
        issues.append("Add GEMINI_API_KEY to .env file")
    
    print()
    
    if issues:
        print("⚠️  Issues found:")
        for issue in issues:
            print(f"  - {issue}")
        print()
        return False
    
    return True


def show_current_status():
    """Show current database status"""
    print("=" * 70)
    print("Current Status")
    print("=" * 70)
    print()
    
    with app.app_context():
        total_skills = Skill.query.count()
        total_assessments = Assessment.query.count()
        
        print(f"Skills in database: {total_skills}")
        print(f"Assessment questions: {total_assessments}")
        
        if total_skills > 0:
            avg_questions = total_assessments / total_skills
            print(f"Average questions per skill: {avg_questions:.1f}")
            
            # Show skills with most questions
            print("\nTop 5 skills by question count:")
            skills = Skill.query.all()
            skill_counts = []
            for skill in skills:
                count = Assessment.query.filter_by(skill_id=skill.id).count()
                if count > 0:
                    skill_counts.append((skill.name, count))
            
            skill_counts.sort(key=lambda x: x[1], reverse=True)
            for skill_name, count in skill_counts[:5]:
                print(f"  {skill_name:30} {count:3} questions")
        
        print()


def run_step(step_name, script_name, description):
    """Run a setup step"""
    print("=" * 70)
    print(f"Step: {step_name}")
    print("=" * 70)
    print(description)
    print()
    
    response = input("Run this step? (y/n/skip): ").lower()
    
    if response == 'skip':
        print("⊘ Skipped")
        print()
        return True
    elif response != 'y':
        print("✗ Cancelled")
        return False
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print()
            print(f"✓ {step_name} completed successfully")
            print()
            return True
        else:
            print()
            print(f"✗ {step_name} failed")
            print()
            return False
    except Exception as e:
        print(f"✗ Error running {script_name}: {e}")
        print()
        return False


def main():
    """Main setup flow"""
    print("=" * 70)
    print("⚡ SkillForge Complete Assessment Setup")
    print("=" * 70)
    print()
    print("This wizard will:")
    print("1. Check prerequisites")
    print("2. Seed all skills (100+ skills)")
    print("3. Generate advanced assessment questions")
    print("4. Verify setup")
    print()
    
    input("Press Enter to continue...")
    print()
    
    # Step 0: Check prerequisites
    if not check_prerequisites():
        print("\n⚠️  Please fix the issues above before continuing.")
        print()
        print("Common fixes:")
        print("  Database: python init_db.py")
        print("  API Key: Add GEMINI_API_KEY to .env")
        print()
        sys.exit(1)
    
    # Show current status
    show_current_status()
    
    # Step 1: Seed skills
    print("\n" + "=" * 70)
    print("Step 1: Seed Skills")
    print("=" * 70)
    print("This will add 100+ technical and soft skills to the database.")
    print()
    
    response = input("Run this step? (y/n): ").lower()
    if response == 'y':
        try:
            from seed_skills import seed_all_skills
            with app.app_context():
                seed_all_skills()
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        print("Skipped")
    
    print()
    
    # Step 2: Generate assessments
    print("=" * 70)
    print("Step 2: Generate Assessment Questions")
    print("=" * 70)
    print()
    print("Choose an option:")
    print("1. Quick setup - Top 10 priority skills (200 questions, ~5 minutes)")
    print("2. Full setup - All skills (2000+ questions, ~1 hour)")
    print("3. Custom - Choose specific skills")
    print("4. Skip")
    print()
    
    choice = input("Enter choice (1-4): ").strip()
    
    if choice == "1":
        print("\nGenerating questions for top 10 priority skills...")
        try:
            from quick_generate_assessments import quick_generate
            with app.app_context():
                quick_generate()
        except Exception as e:
            print(f"Error: {e}")
    
    elif choice == "2":
        print("\n⚠️  This will take approximately 1 hour and make many API calls.")
        confirm = input("Are you sure? (yes/no): ").lower()
        if confirm == "yes":
            print("\nRunning full assessment generation...")
            subprocess.run([sys.executable, "generate_advanced_assessments.py"])
        else:
            print("Cancelled")
    
    elif choice == "3":
        print("\nRunning custom assessment generator...")
        subprocess.run([sys.executable, "generate_advanced_assessments.py"])
    
    else:
        print("Skipped")
    
    print()
    
    # Final status
    print("=" * 70)
    print("Setup Complete!")
    print("=" * 70)
    print()
    
    with app.app_context():
        total_skills = Skill.query.count()
        total_assessments = Assessment.query.count()
        
        print(f"✓ Total skills: {total_skills}")
        print(f"✓ Total questions: {total_assessments}")
        
        if total_assessments > 0:
            print(f"✓ Average: {total_assessments / total_skills:.1f} questions per skill")
    
    print()
    print("Next steps:")
    print("1. Start application: python app.py")
    print("2. Take assessment: http://localhost:5000/assessment")
    print("3. View recommendations: http://localhost:5000/dashboard")
    print()
    print("To add more questions later:")
    print("  python generate_advanced_assessments.py")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Setup failed: {e}")
        sys.exit(1)
