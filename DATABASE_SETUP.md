# PostgreSQL Database Setup Guide

This guide will help you set up PostgreSQL for the ⚡ SkillForge project.

## Prerequisites

1. **Install PostgreSQL**
   - Windows: Download from [PostgreSQL Official Website](https://www.postgresql.org/download/windows/)
   - macOS: `brew install postgresql` or download from official website
   - Linux: `sudo apt-get install postgresql postgresql-contrib` (Ubuntu/Debian)

2. **Start PostgreSQL Service**
   - Windows: PostgreSQL service should start automatically
   - macOS: `brew services start postgresql`
   - Linux: `sudo systemctl start postgresql`

## Database Setup Steps

### 1. Create Database

Open PostgreSQL command line or pgAdmin and run:

```sql
CREATE DATABASE "neur nova";
```

Or using command line:
```bash
createdb "neur nova"
```

**Note:** The database name has a space, so it needs quotes. Alternatively, you can use `neur_nova` without quotes.

### 2. Configure Database Connection

Create a `.env` file in the project root:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/neur nova

# Flask Configuration
SECRET_KEY=your-secret-key-here-change-in-production
FLASK_DEBUG=False
```

**Important:** 
- Replace `postgres` with your PostgreSQL username
- Replace `postgres` (password) with your PostgreSQL password
- Replace `neur nova` with your database name if different
- If your database name doesn't have spaces, you can use: `postgresql://postgres:postgres@localhost:5432/neur_nova`

### 3. Install Python Dependencies

```bash
# Activate virtual environment first
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source venv/bin/activate     # Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

### 4. Initialize Database

Run the initialization script to create tables and seed initial data:

```bash
python init_db.py
```

This will:
- Create all database tables
- Seed skills data
- Seed jobs data
- Seed courses data
- Seed assessments data
- Seed market insights data

### 5. Verify Setup

You can verify the setup by:

1. **Check tables in PostgreSQL:**
   ```sql
   \dt
   ```

2. **Check if data was seeded:**
   ```sql
   SELECT COUNT(*) FROM skill;
   SELECT COUNT(*) FROM job;
   SELECT COUNT(*) FROM course;
   SELECT COUNT(*) FROM assessment;
   ```

### 6. Run the Application

```bash
python app.py
```

The application will automatically create tables if they don't exist when you start it.

## Database Schema

### Tables

1. **candidate** - Stores candidate profiles and overall scores
2. **skill** - Stores available skills
3. **candidate_skill** - Stores individual skill scores for candidates
4. **job** - Stores job listings
5. **course** - Stores training courses
6. **assessment** - Stores assessment questions
7. **market_insight** - Stores market insights and trends
8. **job_skills** - Association table (many-to-many: jobs and skills)
9. **course_skills** - Association table (many-to-many: courses and skills)

## Troubleshooting

### Connection Error

If you get a connection error:

1. **Check PostgreSQL is running:**
   ```bash
   # Windows
   services.msc  # Look for PostgreSQL service
   
   # Linux
   sudo systemctl status postgresql
   ```

2. **Check connection string in `.env`:**
   - Verify username and password
   - Verify database name
   - Verify port (default is 5432)

3. **Test connection:**
   ```bash
   psql -U postgres -d "neur nova"
   ```

### Database Already Exists

If the database already exists, you can either:
- Drop and recreate: `DROP DATABASE "neur nova"; CREATE DATABASE "neur nova";`
- Or use the existing database (just update `.env`)

### Permission Issues

If you get permission errors:
```sql
GRANT ALL PRIVILEGES ON DATABASE "neur nova" TO postgres;
```

## Production Setup

For production:

1. **Use environment variables** for sensitive data
2. **Use connection pooling** for better performance
3. **Set up database backups**
4. **Use SSL connections** if available
5. **Change default passwords**

## Migration from JSON to PostgreSQL

If you have existing JSON data:

1. The old JSON files in `data/` directory are no longer used
2. All data is now stored in PostgreSQL
3. You can manually migrate data if needed using the models

## Additional Resources

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Flask-SQLAlchemy Documentation](https://flask-sqlalchemy.palletsprojects.com/)

