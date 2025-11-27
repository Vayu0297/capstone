"""
Database Migration Script
Adds new columns to existing tables for CTC and job matching features
"""

from app import app
from models import db
from sqlalchemy import text

def migrate_database():
    """Add missing columns to database tables"""
    
    with app.app_context():
        try:
            # Add columns to Job table
            print("Adding columns to 'job' table...")
            
            # Check and add salary_min
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='job' AND column_name='salary_min'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE job ADD COLUMN salary_min NUMERIC"))
                    print("  [OK] Added salary_min column")
                else:
                    print("  [-] salary_min column already exists")
            except Exception as e:
                print(f"  [ERROR] salary_min: {e}")
            
            # Check and add salary_max
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='job' AND column_name='salary_max'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE job ADD COLUMN salary_max NUMERIC"))
                    print("  [OK] Added salary_max column")
                else:
                    print("  [-] salary_max column already exists")
            except Exception as e:
                print(f"  [ERROR] salary_max: {e}")
            
            # Check and add job_url
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='job' AND column_name='job_url'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE job ADD COLUMN job_url VARCHAR(500)"))
                    print("  [OK] Added job_url column")
                else:
                    print("  [-] job_url column already exists")
            except Exception as e:
                print(f"  [ERROR] job_url: {e}")
            
            # Check and add source
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='job' AND column_name='source'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE job ADD COLUMN source VARCHAR(50) DEFAULT 'internal'"))
                    print("  [OK] Added source column")
                else:
                    print("  [-] source column already exists")
            except Exception as e:
                print(f"  [ERROR] source: {e}")
            
            # Check and add indeed_job_key
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='job' AND column_name='indeed_job_key'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE job ADD COLUMN indeed_job_key VARCHAR(200)"))
                    print("  [OK] Added indeed_job_key column")
                else:
                    print("  [-] indeed_job_key column already exists")
            except Exception as e:
                print(f"  [ERROR] indeed_job_key: {e}")
            
            # Add columns to User table
            print("\nAdding columns to 'user' table...")
            
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='user' AND column_name='expected_ctc'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE \"user\" ADD COLUMN expected_ctc NUMERIC"))
                    print("  [OK] Added expected_ctc column to user")
                else:
                    print("  [-] expected_ctc (user) column already exists")
            except Exception as e:
                print(f"  [ERROR] expected_ctc (user): {e}")
            
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='user' AND column_name='current_ctc'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE \"user\" ADD COLUMN current_ctc NUMERIC"))
                    print("  [OK] Added current_ctc column to user")
                else:
                    print("  [-] current_ctc (user) column already exists")
            except Exception as e:
                print(f"  [ERROR] current_ctc (user): {e}")
            
            # Add columns to Candidate table
            print("\nAdding columns to 'candidate' table...")
            
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='candidate' AND column_name='expected_ctc'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE candidate ADD COLUMN expected_ctc NUMERIC"))
                    print("  [OK] Added expected_ctc column to candidate")
                else:
                    print("  [-] expected_ctc (candidate) column already exists")
            except Exception as e:
                print(f"  [ERROR] expected_ctc (candidate): {e}")
            
            try:
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='candidate' AND column_name='current_ctc'
                """))
                if not result.fetchone():
                    db.session.execute(text("ALTER TABLE candidate ADD COLUMN current_ctc NUMERIC"))
                    print("  [OK] Added current_ctc column to candidate")
                else:
                    print("  [-] current_ctc (candidate) column already exists")
            except Exception as e:
                print(f"  [ERROR] current_ctc (candidate): {e}")
            
            # Commit all changes
            db.session.commit()
            print("\n[SUCCESS] Database migration completed successfully!")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] Error during migration: {e}")
            raise

if __name__ == '__main__':
    print("=" * 60)
    print("⚡ SkillForge Database Migration")
    print("=" * 60)
    print("\nThis script will add new columns to support:")
    print("  - CTC calculator features")
    print("  - AI-powered job matching")
    print("  - Google Jobs and Indeed integration")
    print("\nStarting migration...\n")
    
    migrate_database()
    
    print("\n" + "=" * 60)
    print("Migration finished!")
    print("=" * 60)

