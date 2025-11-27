"""
Quick setup script for course integration
Run this after setting up the database to add courses from multiple platforms
"""

import sys
from app import app
from models import db, Course, Skill
from seed_courses import seed_courses


def check_database_connection():
    """Check if database is accessible"""
    try:
        with app.app_context():
            db.session.execute(db.text('SELECT 1'))
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False


def check_existing_courses():
    """Check how many courses are already in database"""
    with app.app_context():
        count = Course.query.count()
        return count


def main():
    print("=" * 60)
    print("⚡ SkillForge Course Integration Setup")
    print("=" * 60)
    print()
    
    # Check database connection
    print("1. Checking database connection...")
    if not check_database_connection():
        print("\n❌ Setup failed: Cannot connect to database")
        print("   Please ensure PostgreSQL is running and DATABASE_URL is correct")
        sys.exit(1)
    print("   ✓ Database connection successful")
    print()
    
    # Check existing courses
    print("2. Checking existing courses...")
    existing_count = check_existing_courses()
    print(f"   Found {existing_count} courses in database")
    print()
    
    # Ask user if they want to proceed
    if existing_count > 0:
        print("⚠️  Warning: Database already contains courses")
        response = input("   Do you want to add more courses? (y/n): ").lower()
        if response != 'y':
            print("\n✓ Setup cancelled by user")
            sys.exit(0)
        print()
    
    # Seed courses
    print("3. Adding courses from multiple platforms...")
    print("   This will add courses from:")
    print("   - Coursera (Stanford, Google, DeepLearning.AI, etc.)")
    print("   - Udemy (Complete courses and bootcamps)")
    print("   - edX (Harvard, MIT, IBM, etc.)")
    print("   - LinkedIn Learning (Professional development)")
    print()
    
    try:
        seed_courses()
        print()
        print("=" * 60)
        print("✓ Setup Complete!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Start the Flask application: python app.py")
        print("2. Visit http://localhost:5000/courses")
        print("3. (Optional) Configure external API keys in .env for live data")
        print()
        print("API Keys (optional):")
        print("- COURSERA_API_KEY: For live Coursera courses")
        print("- UDEMY_CLIENT_ID & UDEMY_CLIENT_SECRET: For live Udemy courses")
        print("- RAPIDAPI_KEY: For LinkedIn Learning courses")
        print()
        print("See COURSE_INTEGRATION.md for detailed setup instructions")
        print()
    except Exception as e:
        print()
        print("=" * 60)
        print("❌ Setup Failed")
        print("=" * 60)
        print(f"Error: {e}")
        print()
        print("Troubleshooting:")
        print("1. Ensure database is initialized: python init_db.py")
        print("2. Check database connection in .env")
        print("3. Verify PostgreSQL is running")
        sys.exit(1)


if __name__ == "__main__":
    main()
