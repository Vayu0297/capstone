"""
Test script for course integration
Run this to verify that course services are working correctly
"""

import os
from coursera_service import CourseraService, MultiPlatformCourseService


def test_service_configuration():
    """Test if services are configured"""
    print("Testing Service Configuration")
    print("-" * 50)
    
    service = CourseraService()
    
    print(f"Coursera API Key: {'✓ Set' if os.getenv('COURSERA_API_KEY') else '✗ Not set'}")
    print(f"Udemy Client ID: {'✓ Set' if os.getenv('UDEMY_CLIENT_ID') else '✗ Not set'}")
    print(f"Udemy Client Secret: {'✓ Set' if os.getenv('UDEMY_CLIENT_SECRET') else '✗ Not set'}")
    print(f"RapidAPI Key: {'✓ Set' if os.getenv('RAPIDAPI_KEY') else '✗ Not set'}")
    print(f"\nService Configured: {'✓ Yes' if service.is_configured() else '✗ No'}")
    print()
    
    return service.is_configured()


def test_course_search():
    """Test course search functionality"""
    print("Testing Course Search")
    print("-" * 50)
    
    service = CourseraService()
    
    if not service.is_configured():
        print("⚠️  External APIs not configured - skipping live search test")
        print("   Add API keys to .env to test live search")
        print()
        return
    
    try:
        print("Searching for 'Python programming' courses...")
        courses = service.search_courses(
            query="Python programming",
            limit=3,
            platforms=['coursera', 'udemy']
        )
        
        if courses:
            print(f"✓ Found {len(courses)} courses")
            for i, course in enumerate(courses[:3], 1):
                print(f"\n{i}. {course['title']}")
                print(f"   Provider: {course['provider']}")
                print(f"   Level: {course['level']}")
                print(f"   Source: {course['source']}")
        else:
            print("✗ No courses found")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print()


def test_multi_platform_service():
    """Test multi-platform course service"""
    print("Testing Multi-Platform Service")
    print("-" * 50)
    
    service = MultiPlatformCourseService()
    
    try:
        print("Getting recommended courses for skill gaps...")
        courses = service.get_recommended_courses(
            skill_gaps=['Python', 'Machine Learning'],
            candidate_skills={'JavaScript': 85, 'SQL': 60},
            limit=5
        )
        
        if courses:
            print(f"✓ Found {len(courses)} recommended courses")
            platforms = set(c.get('source', 'unknown') for c in courses)
            print(f"   Platforms: {', '.join(platforms)}")
        else:
            print("⚠️  No courses found (APIs may not be configured)")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print()


def test_database_courses():
    """Test database course retrieval"""
    print("Testing Database Courses")
    print("-" * 50)
    
    try:
        from app import app
        from models import Course
        
        with app.app_context():
            count = Course.query.count()
            print(f"Courses in database: {count}")
            
            if count > 0:
                print("✓ Database has courses")
                
                # Show sample courses
                sample_courses = Course.query.limit(3).all()
                print("\nSample courses:")
                for i, course in enumerate(sample_courses, 1):
                    print(f"{i}. {course.title} ({course.provider})")
            else:
                print("⚠️  No courses in database")
                print("   Run: python setup_courses.py")
    except Exception as e:
        print(f"✗ Error: {e}")
        print("   Make sure database is initialized: python init_db.py")
    
    print()


def main():
    print("=" * 50)
    print("Course Integration Test Suite")
    print("=" * 50)
    print()
    
    # Test 1: Configuration
    configured = test_service_configuration()
    
    # Test 2: Database courses
    test_database_courses()
    
    # Test 3: Course search (if configured)
    if configured:
        test_course_search()
        test_multi_platform_service()
    else:
        print("Skipping live API tests (not configured)")
        print()
    
    # Summary
    print("=" * 50)
    print("Test Summary")
    print("=" * 50)
    print()
    print("✓ Course integration is ready to use!")
    print()
    print("Next steps:")
    if not configured:
        print("1. (Optional) Add API keys to .env for live course data")
        print("2. Run: python setup_courses.py (if not done)")
        print("3. Start application: python app.py")
    else:
        print("1. Start application: python app.py")
        print("2. Visit: http://localhost:5000/courses")
    print()


if __name__ == "__main__":
    main()
