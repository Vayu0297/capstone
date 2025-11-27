import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://postgres:postgres@localhost:5432/neur_nova'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # Set to True for SQL query logging
    
    # Flask configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'skillforge-secret-key-change-in-production')
    
    # Application configuration
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Gemini API configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    
    # Google Jobs API configuration
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', '')
    GOOGLE_SEARCH_ENGINE_ID = os.getenv('GOOGLE_SEARCH_ENGINE_ID', '')
    SERPAPI_KEY = os.getenv('SERPAPI_KEY', '')  # Alternative: SerpAPI for Google Jobs
    
    # Indeed API configuration
    INDEED_API_KEY = os.getenv('INDEED_API_KEY', '')
    
    # Coursera API configuration
    COURSERA_API_KEY = os.getenv('COURSERA_API_KEY', '')
    
    # Udemy API configuration
    UDEMY_CLIENT_ID = os.getenv('UDEMY_CLIENT_ID', '')
    UDEMY_CLIENT_SECRET = os.getenv('UDEMY_CLIENT_SECRET', '')
    
    # RapidAPI configuration (for LinkedIn Learning and other APIs)
    RAPIDAPI_KEY = os.getenv('RAPIDAPI_KEY', '')

