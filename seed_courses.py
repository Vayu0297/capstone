"""
Script to seed the database with courses from multiple platforms
Run this to populate the database with real course data
"""

from app import app
from models import db, Course, Skill
from datetime import datetime


def seed_courses():
    """Add courses from Coursera, Udemy, edX, and LinkedIn Learning"""
    
    with app.app_context():
        print("Seeding courses from multiple platforms...")
        
        # Clear existing courses (optional)
        # Course.query.delete()
        # db.session.commit()
        
        courses_data = [
            # Coursera Courses
            {
                "title": "Machine Learning Specialization",
                "provider": "Coursera (Stanford University)",
                "duration": "3 months (10 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "Free to audit, $49/month for certificate",
                "description": "Master fundamental AI concepts and gain practical experience with supervised learning, neural networks, and deep learning.",
                "skills": ["Machine Learning", "Python", "Deep Learning", "Neural Networks"],
                "url": "https://www.coursera.org/specializations/machine-learning-introduction",
                "rating": 4.9
            },
            {
                "title": "Python for Everybody Specialization",
                "provider": "Coursera (University of Michigan)",
                "duration": "8 months (3 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "Free to audit, $49/month for certificate",
                "description": "Learn to program and analyze data with Python. Develop programs to gather, clean, analyze, and visualize data.",
                "skills": ["Python", "Data Analysis", "SQL", "Web Scraping"],
                "url": "https://www.coursera.org/specializations/python",
                "rating": 4.8
            },
            {
                "title": "Google Data Analytics Professional Certificate",
                "provider": "Coursera (Google)",
                "duration": "6 months (10 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "$49/month",
                "description": "Prepare for a career in data analytics with hands-on training in data cleaning, analysis, and visualization.",
                "skills": ["Data Analysis", "SQL", "Tableau", "R Programming", "Data Visualization"],
                "url": "https://www.coursera.org/professional-certificates/google-data-analytics",
                "rating": 4.8
            },
            {
                "title": "Deep Learning Specialization",
                "provider": "Coursera (DeepLearning.AI)",
                "duration": "5 months (11 hours/week)",
                "level": "Intermediate",
                "format": "Online",
                "price": "$49/month",
                "description": "Build and train deep neural networks, implement vectorized neural networks, and master deep learning frameworks.",
                "skills": ["Deep Learning", "TensorFlow", "Neural Networks", "Python", "Machine Learning"],
                "url": "https://www.coursera.org/specializations/deep-learning",
                "rating": 4.9
            },
            {
                "title": "AWS Fundamentals Specialization",
                "provider": "Coursera (Amazon Web Services)",
                "duration": "4 months (5 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "Free to audit",
                "description": "Learn the fundamentals of AWS cloud computing, including core services, security, architecture, and pricing.",
                "skills": ["AWS", "Cloud Computing", "DevOps", "System Design"],
                "url": "https://www.coursera.org/specializations/aws-fundamentals",
                "rating": 4.7
            },
            
            # Udemy Courses
            {
                "title": "The Complete JavaScript Course 2024",
                "provider": "Udemy",
                "duration": "69 hours",
                "level": "Beginner",
                "format": "Online",
                "price": "$84.99 (often on sale for $12.99)",
                "description": "Master JavaScript with the most complete course! Projects, challenges, quizzes, ES6+, OOP, AJAX, Webpack, and more.",
                "skills": ["JavaScript", "HTML/CSS", "React", "Node.js"],
                "url": "https://www.udemy.com/course/the-complete-javascript-course/",
                "rating": 4.7
            },
            {
                "title": "React - The Complete Guide 2024",
                "provider": "Udemy",
                "duration": "48 hours",
                "level": "Intermediate",
                "format": "Online",
                "price": "$84.99 (often on sale)",
                "description": "Dive in and learn React.js from scratch! Learn React, Hooks, Redux, React Router, Next.js, Best Practices and more!",
                "skills": ["React", "JavaScript", "Redux", "Next.js", "TypeScript"],
                "url": "https://www.udemy.com/course/react-the-complete-guide/",
                "rating": 4.6
            },
            {
                "title": "Python for Data Science and Machine Learning Bootcamp",
                "provider": "Udemy",
                "duration": "25 hours",
                "level": "Intermediate",
                "format": "Online",
                "price": "$84.99",
                "description": "Learn how to use NumPy, Pandas, Seaborn, Matplotlib, Plotly, Scikit-Learn, Machine Learning, Tensorflow, and more!",
                "skills": ["Python", "Data Science", "Machine Learning", "Pandas", "NumPy"],
                "url": "https://www.udemy.com/course/python-for-data-science-and-machine-learning-bootcamp/",
                "rating": 4.6
            },
            {
                "title": "Docker and Kubernetes: The Complete Guide",
                "provider": "Udemy",
                "duration": "22 hours",
                "level": "Intermediate",
                "format": "Online",
                "price": "$84.99",
                "description": "Build, test, and deploy Docker applications with Kubernetes while learning production-style development workflows.",
                "skills": ["Docker", "Kubernetes", "DevOps", "CI/CD", "Microservices"],
                "url": "https://www.udemy.com/course/docker-and-kubernetes-the-complete-guide/",
                "rating": 4.7
            },
            {
                "title": "The Complete SQL Bootcamp",
                "provider": "Udemy",
                "duration": "9 hours",
                "level": "Beginner",
                "format": "Online",
                "price": "$84.99",
                "description": "Become an expert at SQL! Learn to read and write complex queries to a database using PostgreSQL.",
                "skills": ["SQL", "PostgreSQL", "Database Design", "Data Analysis"],
                "url": "https://www.udemy.com/course/the-complete-sql-bootcamp/",
                "rating": 4.7
            },
            
            # edX Courses
            {
                "title": "CS50's Introduction to Computer Science",
                "provider": "edX (Harvard University)",
                "duration": "12 weeks (10-20 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "Free (verified certificate $199)",
                "description": "An introduction to computer science and programming. Learn to think algorithmically and solve problems efficiently.",
                "skills": ["Python", "C", "SQL", "JavaScript", "Problem Solving"],
                "url": "https://www.edx.org/course/cs50s-introduction-to-computer-science",
                "rating": 4.9
            },
            {
                "title": "Data Science Professional Certificate",
                "provider": "edX (IBM)",
                "duration": "5 months (2-4 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "$39/month",
                "description": "Launch your career in data science. Master Python, SQL, data analysis, data visualization, and machine learning.",
                "skills": ["Data Science", "Python", "SQL", "Machine Learning", "Data Visualization"],
                "url": "https://www.edx.org/professional-certificate/ibm-data-science",
                "rating": 4.6
            },
            {
                "title": "Introduction to Artificial Intelligence",
                "provider": "edX (MIT)",
                "duration": "12 weeks (10-14 hours/week)",
                "level": "Advanced",
                "format": "Online",
                "price": "Free (verified certificate $300)",
                "description": "Learn the fundamentals of AI including search, game playing, machine learning, logic, and constraint satisfaction.",
                "skills": ["Machine Learning", "Deep Learning", "Python", "Neural Networks"],
                "url": "https://www.edx.org/course/artificial-intelligence-ai",
                "rating": 4.7
            },
            {
                "title": "Agile Development Specialization",
                "provider": "edX (University of Virginia)",
                "duration": "6 months (3-5 hours/week)",
                "level": "Intermediate",
                "format": "Online",
                "price": "$166/month",
                "description": "Master Agile software development practices including Scrum, Kanban, and Lean principles.",
                "skills": ["Agile", "Scrum", "Project Management", "Teamwork"],
                "url": "https://www.edx.org/professional-certificate/uva-agile-development",
                "rating": 4.5
            },
            
            # LinkedIn Learning Courses
            {
                "title": "Learning Python",
                "provider": "LinkedIn Learning",
                "duration": "2 hours 14 minutes",
                "level": "Beginner",
                "format": "Online",
                "price": "LinkedIn Premium ($39.99/month)",
                "description": "Learn Python basics including syntax, data types, functions, and object-oriented programming.",
                "skills": ["Python", "Programming", "Problem Solving"],
                "url": "https://www.linkedin.com/learning/learning-python",
                "rating": 4.7
            },
            {
                "title": "Excel Essential Training",
                "provider": "LinkedIn Learning",
                "duration": "6 hours 47 minutes",
                "level": "Beginner",
                "format": "Online",
                "price": "LinkedIn Premium",
                "description": "Master Excel fundamentals including formulas, functions, PivotTables, and data visualization.",
                "skills": ["Data Analysis", "Business Intelligence", "Problem Solving"],
                "url": "https://www.linkedin.com/learning/excel-essential-training",
                "rating": 4.8
            },
            {
                "title": "Communicating with Confidence",
                "provider": "LinkedIn Learning",
                "duration": "1 hour 8 minutes",
                "level": "Beginner",
                "format": "Online",
                "price": "LinkedIn Premium",
                "description": "Build confidence in your communication skills for presentations, meetings, and everyday interactions.",
                "skills": ["Communication", "Presentation Skills", "Leadership"],
                "url": "https://www.linkedin.com/learning/communicating-with-confidence",
                "rating": 4.6
            },
            {
                "title": "DevOps Foundations",
                "provider": "LinkedIn Learning",
                "duration": "2 hours 21 minutes",
                "level": "Beginner",
                "format": "Online",
                "price": "LinkedIn Premium",
                "description": "Learn DevOps principles, practices, and tools for continuous integration and delivery.",
                "skills": ["DevOps", "CI/CD", "Docker", "Kubernetes"],
                "url": "https://www.linkedin.com/learning/devops-foundations",
                "rating": 4.7
            },
            {
                "title": "Strategic Thinking",
                "provider": "LinkedIn Learning",
                "duration": "1 hour 30 minutes",
                "level": "Intermediate",
                "format": "Online",
                "price": "LinkedIn Premium",
                "description": "Develop strategic thinking skills to make better decisions and drive organizational success.",
                "skills": ["Strategic Thinking", "Leadership", "Problem Solving"],
                "url": "https://www.linkedin.com/learning/strategic-thinking",
                "rating": 4.5
            },
            
            # Additional Popular Courses
            {
                "title": "Full Stack Web Development Bootcamp",
                "provider": "Udemy",
                "duration": "54 hours",
                "level": "Beginner",
                "format": "Online",
                "price": "$84.99",
                "description": "Learn HTML, CSS, JavaScript, Node.js, React, MongoDB, and more to become a full-stack developer.",
                "skills": ["JavaScript", "React", "Node.js", "MongoDB", "HTML/CSS"],
                "url": "https://www.udemy.com/course/the-complete-web-development-bootcamp/",
                "rating": 4.7
            },
            {
                "title": "Tableau Desktop Specialist Certification",
                "provider": "Coursera (Tableau)",
                "duration": "1 month (10 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "$49/month",
                "description": "Master Tableau for data visualization and business intelligence. Prepare for Tableau Desktop Specialist certification.",
                "skills": ["Tableau", "Data Visualization", "Business Intelligence", "Data Analysis"],
                "url": "https://www.coursera.org/learn/tableau-desktop-specialist",
                "rating": 4.6
            },
            {
                "title": "Cybersecurity Fundamentals",
                "provider": "edX (Rochester Institute of Technology)",
                "duration": "8 weeks (8-10 hours/week)",
                "level": "Beginner",
                "format": "Online",
                "price": "Free (verified certificate $149)",
                "description": "Learn cybersecurity basics including network security, cryptography, and risk management.",
                "skills": ["Cybersecurity", "Network Security", "Risk Management"],
                "url": "https://www.edx.org/course/cybersecurity-fundamentals",
                "rating": 4.5
            },
            {
                "title": "Product Management Essentials",
                "provider": "LinkedIn Learning",
                "duration": "2 hours 45 minutes",
                "level": "Intermediate",
                "format": "Online",
                "price": "LinkedIn Premium",
                "description": "Learn product management fundamentals including strategy, roadmapping, and stakeholder management.",
                "skills": ["Product Management", "Strategic Thinking", "Stakeholder Management"],
                "url": "https://www.linkedin.com/learning/product-management-essentials",
                "rating": 4.6
            },
        ]
        
        # Add courses to database
        added_count = 0
        for course_data in courses_data:
            # Check if course already exists
            existing = Course.query.filter_by(
                title=course_data["title"],
                provider=course_data["provider"]
            ).first()
            
            if existing:
                print(f"  Skipping existing course: {course_data['title']}")
                continue
            
            # Create course
            course = Course(
                title=course_data["title"],
                provider=course_data["provider"],
                duration=course_data["duration"],
                level=course_data["level"],
                format_type=course_data["format"],
                price=course_data["price"],
                description=course_data["description"]
            )
            
            # Add skills
            for skill_name in course_data["skills"]:
                skill = Skill.query.filter_by(name=skill_name).first()
                if not skill:
                    skill = Skill(name=skill_name, category="Technical")
                    db.session.add(skill)
                    db.session.flush()
                course.skills_covered.append(skill)
            
            db.session.add(course)
            added_count += 1
            print(f"  Added: {course_data['title']} ({course_data['provider']})")
        
        db.session.commit()
        print(f"\n✓ Successfully added {added_count} courses from multiple platforms!")
        print(f"  Total courses in database: {Course.query.count()}")


if __name__ == "__main__":
    seed_courses()
