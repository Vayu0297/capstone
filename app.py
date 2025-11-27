from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from datetime import datetime
from collections import defaultdict
import json
import re
from config import Config
from models import (
    db,
    Candidate,
    Skill,
    Job,
    Course,
    Assessment,
    MarketInsight,
    CandidateSkill,
    User,
    Company,
)
from sqlalchemy import func
from gemini_service import generate_assessment_questions
from ctc_calculator import (
    calculate_ctc,
    calculate_in_hand_salary,
    estimate_ctc_from_components,
    parse_salary_range,
)
from indeed_service import IndeedService
from google_jobs_service import GoogleJobsService
from ai_matching_service import AIMatchingService
from coursera_service import CourseraService, MultiPlatformCourseService

app = Flask(__name__)
app.config.from_object(Config)
indeed_service = IndeedService()
google_jobs_service = GoogleJobsService()
ai_matching_service = AIMatchingService()
coursera_service = CourseraService()
multi_platform_course_service = MultiPlatformCourseService()

# Initialize database
db.init_app(app)

# Initialize Gemini AI only if API key is set. Import lazily to avoid requiring
# the google-generativeai package when not using Gemini locally.
if app.config.get('GEMINI_API_KEY'):
    try:
        import google.generativeai as genai
        genai.configure(api_key=app.config['GEMINI_API_KEY'])
    except Exception as e:
        # Warn but continue — gemini_service has its own fallback behavior.
        print(f"Warning: failed to initialize Gemini client: {e}")

# Recommendation Engine
class RecommendationEngine:
    def calculate_skill_match_score(self, candidate_skills, required_skills):
        """Calculate how well candidate skills match required skills"""
        if not required_skills:
            return 0
        
        matched_skills = set(candidate_skills) & set(required_skills)
        return (len(matched_skills) / len(required_skills)) * 100
    
    def recommend_jobs(self, candidate_profile):
        """AI-powered job recommendation based on skills and scores"""
        candidate_skills = candidate_profile.get('skills', {})
        skill_names = [skill for skill, score in candidate_skills.items() if score >= 60]
        expected_ctc = candidate_profile.get('expected_ctc')
        
        # Get all jobs from database
        jobs = Job.query.all()
        
        recommendations = []
        for job in jobs:
            job_dict = job.to_dict()
            required_skills = job_dict.get('required_skills', [])
            salary_min = job_dict.get('salary_min')
            salary_max = job_dict.get('salary_max')

            # Parse salary range if explicit bounds missing
            if (salary_min is None or salary_max is None) and job_dict.get('salary_range'):
                parsed_min, parsed_max = parse_salary_range(job_dict['salary_range'])
                salary_min = salary_min if salary_min is not None else parsed_min
                salary_max = salary_max if salary_max is not None else parsed_max
            
            match_score = self.calculate_skill_match_score(skill_names, required_skills)
            
            # Calculate overall compatibility score
            skill_scores = [candidate_skills.get(skill, 0) for skill in required_skills]
            avg_skill_score = sum(skill_scores) / len(skill_scores) if skill_scores else 0

            salary_match = self.calculate_salary_match_score(expected_ctc, salary_min, salary_max)

            # Overall score weighting
            components = [
                ('skill_match', match_score, 0.5),
                ('avg_skill', avg_skill_score, 0.3),
            ]
            if salary_match is not None:
                components.append(('salary_match', salary_match, 0.2))

            total_weight = sum(weight for _, _, weight in components)
            if total_weight > 0:
                overall_score = sum(score * weight for _, score, weight in components if score is not None) / total_weight
            else:
                overall_score = 0
            
            recommendations.append({
                **job_dict,
                'match_score': round(overall_score, 2),
                'skill_gaps': [skill for skill in required_skills if skill not in skill_names or candidate_skills.get(skill, 0) < 60],
                'salary_match': salary_match,
                'salary_min': salary_min,
                'salary_max': salary_max,
            })
        
        # Sort by match score
        recommendations.sort(key=lambda x: x['match_score'], reverse=True)
        return recommendations[:10]  # Top 10 recommendations
    
    def identify_skill_gaps(self, candidate_profile, job_requirements):
        """Identify gaps between candidate skills and job requirements"""
        candidate_skills = candidate_profile.get('skills', {})
        gaps = []
        
        for skill in job_requirements:
            score = candidate_skills.get(skill, 0)
            if score < 70:  # Threshold for skill gap
                gaps.append({
                    'skill': skill,
                    'current_score': score,
                    'required_level': 70,
                    'gap': 70 - score
                })
        
        return gaps
    
    def recommend_courses(self, skill_gaps, candidate_skills=None):
        """Recommend courses to fill skill gaps"""
        if candidate_skills is None:
            candidate_skills = {}
        
        recommendations = []
        gap_skills = [gap['skill'] for gap in skill_gaps] if isinstance(skill_gaps, list) and skill_gaps and isinstance(skill_gaps[0], dict) else []
        
        # Also identify skills with low scores (< 70) for improvement
        weak_skills = [skill for skill, score in candidate_skills.items() if score < 70]
        all_target_skills = list(set(gap_skills + weak_skills))
        
        # Get all courses from database
        courses = Course.query.all()
        
        for course in courses:
            course_dict = course.to_dict()
            course_skills = course_dict['skills_covered']
            
            # Calculate relevance based on gap skills
            gap_relevance = len(set(gap_skills) & set(course_skills)) if gap_skills else 0
            
            # Calculate relevance based on weak skills
            weak_relevance = len(set(weak_skills) & set(course_skills)) if weak_skills else 0
            
            # Overall relevance
            total_relevance = len(set(all_target_skills) & set(course_skills))
            
            if total_relevance > 0:
                # Calculate relevance score (weight gaps more than weak skills)
                relevance_score = (gap_relevance * 30) + (weak_relevance * 20)
                
                recommendations.append({
                    **course_dict,
                    'relevance_score': relevance_score,
                    'addresses_gaps': list(set(gap_skills) & set(course_skills)) if gap_skills else [],
                    'addresses_weak_skills': list(set(weak_skills) & set(course_skills)) if weak_skills else [],
                    'total_skills_addressed': total_relevance
                })
        
        recommendations.sort(key=lambda x: x['relevance_score'], reverse=True)
        return recommendations

    def calculate_salary_match_score(self, expected_ctc, salary_min, salary_max):
        """Calculate how well candidate's expected CTC matches the job salary range"""
        if expected_ctc is None or salary_min is None or salary_max is None:
            return None

        # If expected CTC within range, perfect match
        if salary_min <= expected_ctc <= salary_max:
            return 100.0

        # Calculate distance from range
        if expected_ctc < salary_min:
            diff = salary_min - expected_ctc
        else:
            diff = expected_ctc - salary_max

        # Penalize 10 points per LPA difference, floor at 0
        score = max(0.0, 100.0 - (diff * 10))
        return round(score, 2)

def filter_jobs_by_search(jobs, query, location):
    """Filter a collection of jobs by search query and/or location."""
    query_lower = (query or '').strip().lower()
    location_lower = (location or '').strip().lower()

    def matches_query(job):
        if not query_lower:
            return True
        title = (job.get('title') or '').lower()
        company = (job.get('company') or '').lower()
        description = (job.get('description') or '').lower()
        if query_lower in title or query_lower in company or query_lower in description:
            return True
        skills = job.get('required_skills') or []
        for skill in skills:
            if isinstance(skill, str) and query_lower in skill.lower():
                return True
            if isinstance(skill, dict):
                values = [
                    skill.get('skillId'),
                    skill.get('name'),
                    skill.get('skill'),
                    skill.get('label'),
                    skill.get('value'),
                ]
                if any(value and query_lower in value.lower() for value in values):
                    return True
        return False

    filtered = [job for job in jobs if matches_query(job)]

    if location_lower:
        location_source = filtered if filtered else jobs
        location_matches = [
            job
            for job in location_source
            if location_lower in (job.get('location') or '').lower()
        ]
        if location_matches:
            filtered = location_matches

    return filtered


# Gemini AI Question Generator
def generate_questions_with_gemini(topic, num_questions=5):
    """Generate assessment questions for a given topic using Gemini AI"""
    if not app.config['GEMINI_API_KEY']:
        return None
    
    try:
        model = genai.GenerativeModel('gemini-pro')
        
        prompt = f"""Generate {num_questions} multiple-choice assessment questions for the topic: {topic}.

Requirements:
- Each question should test practical knowledge and understanding of {topic}
- Each question must have exactly 4 options (A, B, C, D)
- Include one correct answer per question
- Questions should range from beginner to intermediate level
- Make questions practical and relevant to real-world applications

Return the response as a JSON array with this exact format:
[
  {{
    "question": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": 0,
    "points": 10
  }}
]

Where correct_answer is the index (0-3) of the correct option.
Return ONLY valid JSON, no additional text."""

        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Clean up the response (remove markdown code blocks if present)
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.startswith('```'):
            response_text = response_text[3:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        questions = json.loads(response_text)
        return questions
    except Exception as e:
        print(f"Error generating questions with Gemini: {str(e)}")
        return None

# Authentication helper functions
def login_required(f):
    """Decorator to require login"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session and 'company_id' not in session:
            return redirect(url_for('user_login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return render_template('index.html')

# User Authentication Routes
@app.route('/user/register', methods=['GET', 'POST'])
def user_register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        phone = request.form.get('phone')
        
        # Validate
        if not email or not password or not first_name or not last_name:
            flash('Please fill in all required fields', 'error')
            return render_template('user_register.html')
        
        # Check if user exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please login instead.', 'error')
            return redirect(url_for('user_login'))
        
        # Create new user
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('user_login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            return render_template('user_register.html')
    
    return render_template('user_register.html')

@app.route('/user/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please enter both email and password', 'error')
            return render_template('user_login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account is inactive. Please contact support.', 'error')
                return render_template('user_login.html')
            
            session['user_id'] = user.id
            session['user_email'] = user.email
            session['user_name'] = f"{user.first_name} {user.last_name}"
            session['user_type'] = 'user'
            flash(f'Welcome back, {user.first_name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
            return render_template('user_login.html')
    
    return render_template('user_login.html')

@app.route('/user/logout')
def user_logout():
    session.clear()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('index'))

# Company Authentication Routes
@app.route('/company/register', methods=['GET', 'POST'])
def company_register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        company_name = request.form.get('company_name')
        contact_person = request.form.get('contact_person')
        phone = request.form.get('phone')
        website = request.form.get('website')
        industry = request.form.get('industry')
        
        # Validate
        if not email or not password or not company_name or not contact_person:
            flash('Please fill in all required fields', 'error')
            return render_template('company_register.html')
        
        # Check if company exists
        existing_company = Company.query.filter_by(email=email).first()
        if existing_company:
            flash('Email already registered. Please login instead.', 'error')
            return redirect(url_for('company_login'))
        
        # Create new company
        company = Company(
            email=email,
            company_name=company_name,
            contact_person=contact_person,
            phone=phone,
            website=website,
            industry=industry
        )
        company.set_password(password)
        
        try:
            db.session.add(company)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('company_login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            return render_template('company_register.html')
    
    return render_template('company_register.html')

@app.route('/company/login', methods=['GET', 'POST'])
def company_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please enter both email and password', 'error')
            return render_template('company_login.html')
        
        company = Company.query.filter_by(email=email).first()
        
        if company and company.check_password(password):
            if not company.is_active:
                flash('Your account is inactive. Please contact support.', 'error')
                return render_template('company_login.html')
            
            session['company_id'] = company.id
            session['company_email'] = company.email
            session['company_name'] = company.company_name
            session['user_type'] = 'company'
            flash(f'Welcome, {company.company_name}!', 'success')
            return redirect(url_for('company_dashboard'))
        else:
            flash('Invalid email or password', 'error')
            return render_template('company_login.html')
    
    return render_template('company_login.html')

@app.route('/company/logout')
def company_logout():
    session.clear()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('index'))

@app.route('/company/dashboard')
@login_required
def company_dashboard():
    if session.get('user_type') != 'company':
        flash('Access denied. Company login required.', 'error')
        return redirect(url_for('company_login'))
    
    company_id = session.get('company_id')
    company = Company.query.get(company_id)
    jobs = Job.query.filter_by(company_id=company_id).all() if company_id else []
    
    return render_template('company_dashboard.html', company=company, jobs=jobs)

@app.route('/assessment')
def assessment():
    """Show topic selection or assessment questions"""
    topic = request.args.get('topic')
    
    if topic:
        # Show questions for selected topic
        # Check if we have questions for this topic in session (generated)
        if 'generated_assessments' in session and session.get('selected_topic') == topic:
            assessments_dict = session['generated_assessments']
        else:
            # Get existing questions from database for this topic
            skill = Skill.query.filter_by(name=topic).first()
            if skill:
                assessments = Assessment.query.filter_by(skill_id=skill.id).all()
                assessments_dict = [a.to_dict() for a in assessments]
            else:
                assessments_dict = []
        
        return render_template('assessment.html', 
                             assessments=assessments_dict, 
                             skills=[], 
                             selected_topic=topic,
                             show_questions=True)
    else:
        # Show topic selection with curated, high-demand skills
        skills = [s.name for s in Skill.query.all()]
        
        # If no skills in database, provide curated list of in-demand skills
        if not skills:
            skills = [
                # Top Programming Languages
                'Python', 'JavaScript', 'Java', 'TypeScript', 'C++', 'Go',
                
                # Data Science & AI (High Demand)
                'Machine Learning', 'Data Science', 'Deep Learning', 
                'Data Analysis', 'Statistics', 'Artificial Intelligence',
                
                # Cloud & DevOps (High Demand)
                'AWS', 'Docker', 'Kubernetes', 'Azure', 'DevOps', 'CI/CD',
                
                # Web Development (High Demand)
                'React', 'Node.js', 'Angular', 'Vue.js', 'REST API', 'GraphQL',
                
                # Databases (Essential)
                'SQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Database Design',
                
                # Data Tools
                'Pandas', 'NumPy', 'Tableau', 'Power BI', 'Apache Spark',
                
                # AI/ML Frameworks
                'TensorFlow', 'PyTorch', 'Scikit-learn', 'Natural Language Processing',
                
                # Soft Skills (Important)
                'Problem Solving', 'Communication', 'Leadership', 'Teamwork',
                'Project Management', 'Agile', 'Scrum',
                
                # Other High-Demand
                'Cybersecurity', 'System Design', 'Microservices', 'Git',
                'Mobile Development', 'UI/UX Design', 'Product Management'
            ]
        
        # Sort skills alphabetically for better UX
        skills = sorted(set(skills))
        
        return render_template('assessment.html', 
                             assessments=[], 
                             skills=skills, 
                             selected_topic=None,
                             show_questions=False)

@app.route('/generate_questions', methods=['POST'])
def generate_questions():
    """Generate questions for a selected topic using Gemini AI"""
    data = request.json
    topic = data.get('topic')
    num_questions = data.get('num_questions', 5)
    
    if not topic:
        return jsonify({'error': 'Topic is required'}), 400
    
    if not Config.GEMINI_API_KEY:
        return jsonify({'error': 'Gemini API key not configured. Please set GEMINI_API_KEY in your environment variables.'}), 500
    
    try:
        # Generate questions using Gemini
        questions = generate_assessment_questions(topic, num_questions)
    except Exception as e:
        return jsonify({'error': f'Failed to generate questions: {str(e)}'}), 500
    
    if not questions:
        return jsonify({'error': 'Failed to generate questions. Please try again.'}), 500
    
    # Get or create skill
    skill = Skill.query.filter_by(name=topic).first()
    if not skill:
        skill = Skill(name=topic, category='Technical')
        db.session.add(skill)
        db.session.flush()
    
    # Save questions to database
    saved_assessments = []
    for q in questions:
        assessment = Assessment(
            skill_id=skill.id,
            question=q['question'],
            options=q['options'],
            correct_answer=q['correct_answer'],
            points=q.get('points', 10)
        )
        db.session.add(assessment)
        db.session.flush()
        saved_assessments.append(assessment.to_dict())
    
    db.session.commit()
    
    # Store in session for immediate use
    session['generated_assessments'] = saved_assessments
    session['selected_topic'] = topic
    
    return jsonify({
        'success': True,
        'assessments': saved_assessments,
        'topic': topic
    })

@app.route('/submit_assessment', methods=['POST'])
def submit_assessment():
    data = request.json
    answers = data.get('answers', {})
    expected_ctc = data.get('expected_ctc')
    current_ctc = data.get('current_ctc')
    assessments = Assessment.query.all()
    
    # Calculate scores per skill
    skill_scores = defaultdict(lambda: {'total': 0, 'earned': 0})
    
    for q_id, answer in answers.items():
        # Handle both integer IDs and string IDs like "q6", "q-001"
        try:
            # Try direct integer conversion first
            assessment_id = int(q_id)
        except (ValueError, TypeError):
            # Extract numeric part from strings like "q6", "q-001", etc.
            numeric_match = re.search(r'\d+', str(q_id))
            if numeric_match:
                assessment_id = int(numeric_match.group())
            else:
                # If no numeric part found, skip this question
                print(f"Warning: Could not parse question ID: {q_id}")
                continue
        
        assessment = Assessment.query.get(assessment_id)
        if assessment:
            skill_name = assessment.skill.name
            skill_scores[skill_name]['total'] += assessment.points
            if answer == assessment.correct_answer:
                skill_scores[skill_name]['earned'] += assessment.points
    
    # Calculate percentage scores
    candidate_skills = {}
    for skill_name, scores in skill_scores.items():
        percentage = (scores['earned'] / scores['total']) * 100 if scores['total'] > 0 else 0
        candidate_skills[skill_name] = round(percentage, 2)
    
    # Calculate overall profile score
    overall_score = sum(candidate_skills.values()) / len(candidate_skills) if candidate_skills else 0
    
    # Create candidate in database
    user_id = session.get('user_id') if session else None
    candidate = Candidate(
        user_id=user_id,
        overall_score=round(overall_score, 2),
        assessment_answers=answers,
        expected_ctc=expected_ctc,
        current_ctc=current_ctc,
        timestamp=datetime.utcnow()
    )
    db.session.add(candidate)
    db.session.flush()  # Get the ID
    
    # Add skill scores
    for skill_name, score in candidate_skills.items():
        skill = Skill.query.filter_by(name=skill_name).first()
        if skill:
            candidate_skill = CandidateSkill(
                candidate_id=candidate.id,
                skill_id=skill.id,
                score=score
            )
            db.session.add(candidate_skill)
    
    db.session.commit()
    
    # Create candidate profile dict for session
    candidate_profile = candidate.to_dict()
    
    # Store in session
    session['candidate_profile'] = candidate_profile
    session['candidate_id'] = candidate.id
    if expected_ctc is not None:
        session['expected_ctc'] = expected_ctc
    if current_ctc is not None:
        session['current_ctc'] = current_ctc
    
    return jsonify({
        'success': True,
        'profile': candidate_profile,
        'redirect': url_for('dashboard')
    })

@app.route('/dashboard')
def dashboard():
    candidate_profile = session.get('candidate_profile')
    if not candidate_profile:
        return redirect(url_for('assessment'))
    
    engine = RecommendationEngine()

    # Sync CTC data from session if available
    expected_ctc = candidate_profile.get('expected_ctc') or session.get('expected_ctc')
    current_ctc = candidate_profile.get('current_ctc') or session.get('current_ctc')
    if expected_ctc is not None:
        candidate_profile['expected_ctc'] = expected_ctc
    if current_ctc is not None:
        candidate_profile['current_ctc'] = current_ctc
    session['candidate_profile'] = candidate_profile
    
    # Get recommendations
    job_recommendations = engine.recommend_jobs(candidate_profile)
    
    # Identify skill gaps from top job
    skill_gaps = []
    if job_recommendations:
        top_job = job_recommendations[0]
        skill_gaps = engine.identify_skill_gaps(candidate_profile, top_job['required_skills'])
    
    # Get course recommendations
    course_recommendations = engine.recommend_courses(skill_gaps, candidate_profile.get('skills'))
    
    # Get market insights from database
    market_insights = get_market_insights()

    # Get Indeed jobs if service configured
    indeed_jobs = []
    if indeed_service.is_configured():
        query = request.args.get('job_query')
        if not query and job_recommendations:
            query = job_recommendations[0]['title']
        if not query:
            # Fallback to top skill
            candidate_skills = candidate_profile.get('skills', {})
            query = max(candidate_skills, key=candidate_skills.get) if candidate_skills else 'Software Engineer'

        salary_min = candidate_profile.get('expected_ctc')
        indeed_jobs = indeed_service.search_jobs(
            query=query,
            location=request.args.get('location'),
            salary_min=salary_min,
            limit=5,
        )

    ctc_breakdown = session.get('ctc_breakdown')
    in_hand_summary = session.get('ctc_in_hand')
    
    return render_template('dashboard.html',
                         profile=candidate_profile,
                         job_recommendations=job_recommendations,
                         course_recommendations=course_recommendations,
                         skill_gaps=skill_gaps,
                         market_insights=market_insights,
                         ctc_breakdown=ctc_breakdown,
                         in_hand_summary=in_hand_summary,
                         indeed_jobs=indeed_jobs)

def get_market_insights():
    """Get market insights from database and format for template"""
    insights = MarketInsight.query.all()
    
    result = {
        'trending_skills': [],
        'trending_jobs': [],
        'salary_benchmarks': {},
        'skill_demand': {}
    }
    
    for insight in insights:
        if insight.insight_type == 'trending_skills':
            result['trending_skills'].append(insight.name)
        elif insight.insight_type == 'trending_jobs':
            result['trending_jobs'].append(insight.name)
        elif insight.insight_type == 'salary_benchmark':
            result['salary_benchmarks'][insight.name] = insight.value
        elif insight.insight_type == 'skill_demand':
            result['skill_demand'][insight.name] = insight.score
    
    # Sort by rank
    trending_skills = MarketInsight.query.filter_by(insight_type='trending_skills').order_by(MarketInsight.rank).all()
    result['trending_skills'] = [i.name for i in trending_skills]
    
    trending_jobs = MarketInsight.query.filter_by(insight_type='trending_jobs').order_by(MarketInsight.rank).all()
    result['trending_jobs'] = [i.name for i in trending_jobs]
    
    return result

@app.route('/api/market_insights')
def api_market_insights():
    return jsonify(get_market_insights())

@app.route('/api/job_recommendations')
def api_job_recommendations():
    candidate_profile = session.get('candidate_profile')
    if not candidate_profile:
        return jsonify({'error': 'No candidate profile found'}), 400
    
    engine = RecommendationEngine()
    recommendations = engine.recommend_jobs(candidate_profile)
    return jsonify(recommendations)

@app.route('/courses')
def courses():
    """Dedicated page for recommended training courses"""
    candidate_profile = session.get('candidate_profile')
    
    if not candidate_profile:
        flash('Please complete the assessment first to get personalized course recommendations', 'info')
        return redirect(url_for('assessment'))
    
    engine = RecommendationEngine()
    
    # Get skill gaps from top job recommendation
    job_recommendations = engine.recommend_jobs(candidate_profile)
    skill_gaps = []
    if job_recommendations:
        top_job = job_recommendations[0]
        skill_gaps = engine.identify_skill_gaps(candidate_profile, top_job['required_skills'])
    
    # Get database course recommendations
    course_recommendations = engine.recommend_courses(skill_gaps, candidate_profile.get('skills'))
    
    # Get courses from external platforms (Coursera, Udemy, edX, LinkedIn)
    external_courses = []
    if coursera_service.is_configured():
        skill_gap_names = [gap['skill'] for gap in skill_gaps] if skill_gaps else []
        external_courses = multi_platform_course_service.get_recommended_courses(
            skill_gaps=skill_gap_names,
            candidate_skills=candidate_profile.get('skills', {}),
            limit=15
        )
    
    # Combine database and external courses
    all_recommendations = course_recommendations[:10] + external_courses[:15]
    
    # Identify weak skills (scores < 70)
    candidate_skills = candidate_profile.get('skills', {})
    weak_skills = [
        {'skill': skill, 'score': score, 'gap': 70 - score}
        for skill, score in candidate_skills.items()
        if score < 70
    ]
    weak_skills.sort(key=lambda x: x['gap'], reverse=True)
    
    # Get all available courses from database (for browsing)
    all_courses = Course.query.all()
    all_courses_dict = [course.to_dict() for course in all_courses]
    
    # Group courses by platform
    courses_by_platform = {
        'database': course_recommendations[:10],
        'coursera': [c for c in external_courses if c.get('source') == 'coursera'],
        'udemy': [c for c in external_courses if c.get('source') == 'udemy'],
        'edx': [c for c in external_courses if c.get('source') == 'edx'],
        'linkedin': [c for c in external_courses if c.get('source') == 'linkedin'],
    }
    
    return render_template(
        'courses.html',
        candidate_profile=candidate_profile,
        course_recommendations=all_recommendations[:25],  # Top 25 recommendations
        skill_gaps=skill_gaps,
        weak_skills=weak_skills[:10],  # Top 10 weak skills
        all_courses=all_courses_dict,
        top_job=job_recommendations[0] if job_recommendations else None,
        courses_by_platform=courses_by_platform,
        external_enabled=coursera_service.is_configured()
    )


@app.route('/api/course_recommendations')
def api_course_recommendations():
    candidate_profile = session.get('candidate_profile')
    if not candidate_profile:
        return jsonify({'error': 'No candidate profile found'}), 400
    
    engine = RecommendationEngine()
    skill_gaps = request.args.getlist('gaps')
    if not skill_gaps:
        # Get gaps from top job recommendation
        job_recommendations = engine.recommend_jobs(candidate_profile)
        if job_recommendations:
            skill_gaps = engine.identify_skill_gaps(candidate_profile, job_recommendations[0]['required_skills'])
            skill_gaps = [gap['skill'] for gap in skill_gaps]
    
    # Get database recommendations
    db_recommendations = engine.recommend_courses(
        [{'skill': gap} for gap in skill_gaps] if skill_gaps else [],
        candidate_profile.get('skills')
    )
    
    # Get external platform recommendations
    external_courses = []
    if coursera_service.is_configured():
        external_courses = multi_platform_course_service.get_recommended_courses(
            skill_gaps=skill_gaps,
            candidate_skills=candidate_profile.get('skills', {}),
            limit=15
        )
    
    # Combine results
    all_recommendations = db_recommendations[:10] + external_courses[:15]
    
    return jsonify({
        'success': True,
        'courses': all_recommendations[:25],
        'total': len(all_recommendations),
        'external_enabled': coursera_service.is_configured()
    })


@app.route('/api/search_courses')
def api_search_courses():
    """Search courses across multiple platforms"""
    query = request.args.get('query', '')
    platform = request.args.get('platform', 'all')
    level = request.args.get('level')
    limit = int(request.args.get('limit', 20))
    
    if not query:
        return jsonify({'error': 'Query parameter is required'}), 400
    
    if not coursera_service.is_configured():
        # Fallback to database search
        courses = Course.query.filter(
            Course.title.ilike(f'%{query}%') | 
            Course.description.ilike(f'%{query}%')
        ).limit(limit).all()
        return jsonify({
            'success': True,
            'courses': [c.to_dict() for c in courses],
            'source': 'database'
        })
    
    # Search external platforms
    if platform == 'all':
        platforms = ['coursera', 'udemy', 'edx', 'linkedin']
    else:
        platforms = [platform]
    
    courses = coursera_service.search_courses(
        query=query,
        level=level,
        limit=limit,
        platforms=platforms
    )
    
    return jsonify({
        'success': True,
        'courses': courses,
        'total': len(courses),
        'platforms': platforms
    })


@app.route('/api/courses_by_platform')
def api_courses_by_platform():
    """Get courses organized by platform"""
    query = request.args.get('query', 'programming')
    limit_per_platform = int(request.args.get('limit', 5))
    
    if not coursera_service.is_configured():
        return jsonify({'error': 'External course services not configured'}), 500
    
    results = multi_platform_course_service.search_all_platforms(
        query=query,
        limit_per_platform=limit_per_platform
    )
    
    return jsonify({
        'success': True,
        'courses_by_platform': results,
        'total': sum(len(courses) for courses in results.values())
    })


@app.route('/api/update_ctc', methods=['POST'])
def api_update_ctc():
    data = request.get_json() or {}
    expected_ctc = data.get('expected_ctc')
    current_ctc = data.get('current_ctc')

    session['expected_ctc'] = expected_ctc
    session['current_ctc'] = current_ctc

    candidate_id = session.get('candidate_id')
    candidate_profile = session.get('candidate_profile', {})

    if candidate_id:
        candidate = Candidate.query.get(candidate_id)
        if candidate:
            candidate.expected_ctc = expected_ctc
            candidate.current_ctc = current_ctc
            db.session.commit()
            candidate_profile = candidate.to_dict()
    else:
        if expected_ctc is not None:
            candidate_profile['expected_ctc'] = expected_ctc
        if current_ctc is not None:
            candidate_profile['current_ctc'] = current_ctc

    session['candidate_profile'] = candidate_profile

    return jsonify({
        'success': True,
        'profile': candidate_profile
    })


@app.route('/api/indeed_jobs')
def api_indeed_jobs():
    if not indeed_service.is_configured():
        return jsonify({'error': 'Indeed API key not configured'}), 500

    query = request.args.get('query', 'Software Engineer')
    location = request.args.get('location')
    salary_min = request.args.get('salary_min')
    salary_max = request.args.get('salary_max')
    experience_level = request.args.get('experience_level')
    limit = int(request.args.get('limit', 10))

    salary_min = float(salary_min) if salary_min else None
    salary_max = float(salary_max) if salary_max else None

    jobs = indeed_service.search_jobs(
        query=query,
        location=location,
        salary_min=salary_min,
        salary_max=salary_max,
        experience_level=experience_level,
        limit=limit,
    )

    return jsonify({
        'success': True,
        'jobs': jobs,
        'query': query
    })


@app.route('/ctc-calculator', methods=['GET', 'POST'])
def ctc_calculator():
    results = None
    in_hand = None
    form_data = {}

    if request.method == 'POST':
        form = request.form or request.get_json() or {}

        try:
            base_salary = float(form.get('base_salary', 0))
        except (TypeError, ValueError):
            base_salary = 0

        allowances = {
            'HRA': _safe_float(form.get('allowance_hra')),
            'Transport': _safe_float(form.get('allowance_transport')),
            'Special': _safe_float(form.get('allowance_special')),
        }
        allowances = {k: v for k, v in allowances.items() if v is not None}

        bonuses = {
            'Annual Bonus': _safe_float(form.get('bonus_annual')),
            'Performance Bonus': _safe_float(form.get('bonus_performance')),
        }
        bonuses = {k: v for k, v in bonuses.items() if v is not None}

        benefits = {
            'Insurance': _safe_float(form.get('benefit_insurance')),
            'Provident Fund': _safe_float(form.get('benefit_pf')),
            'Other Benefits': _safe_float(form.get('benefit_other')),
        }
        benefits = {k: v for k, v in benefits.items() if v is not None}

        experience_years = _safe_float(form.get('experience_years'), default=0)
        location = (form.get('location') or 'metro').lower()
        role = form.get('role') or 'professional'

        if base_salary > 0:
            if not allowances and not bonuses and not benefits:
                # Estimate from components if not provided
                results = estimate_ctc_from_components(
                    base_salary=base_salary,
                    experience_years=experience_years or 0,
                    location=location,
                    role=role,
                )
            else:
                results = calculate_ctc(
                    base_salary=base_salary,
                    allowances=allowances,
                    bonuses=bonuses,
                    benefits=benefits,
                )
            in_hand = calculate_in_hand_salary(results)

            session['ctc_breakdown'] = results
            session['ctc_in_hand'] = in_hand
            session['expected_ctc'] = results['total_ctc']
            session['current_ctc'] = _safe_float(form.get('current_ctc'))

            # Update candidate profile if available
            candidate_profile = session.get('candidate_profile', {})
            candidate_profile['expected_ctc'] = results['total_ctc']
            if session.get('current_ctc') is not None:
                candidate_profile['current_ctc'] = session['current_ctc']
            session['candidate_profile'] = candidate_profile

            candidate_id = session.get('candidate_id')
            if candidate_id:
                candidate = Candidate.query.get(candidate_id)
                if candidate:
                    candidate.expected_ctc = results['total_ctc']
                    candidate.current_ctc = session.get('current_ctc')
                    db.session.commit()

        form_data = form

    return render_template(
        'ctc_calculator.html',
        results=results,
        in_hand=in_hand,
        form_data=form_data,
        indeed_configured=indeed_service.is_configured(),
    )


def _safe_float(value, default=None):
    try:
        if value in (None, '', 'None'):
            return default
        return float(value)
    except (ValueError, TypeError):
        return default


@app.route('/ai-matching')
def ai_matching():
    """AI-powered job matching page with Google Jobs and Indeed integration"""
    candidate_profile = session.get('candidate_profile')
    
    # Allow access even without profile, but show limited results
    if not candidate_profile:
        # Create a minimal profile for search-only mode
        candidate_profile = {
            'skills': {},
            'overall_score': 0,
            'expected_ctc': None,
            'current_ctc': None
        }
        # Don't redirect, but show a message
        flash('Complete the assessment for personalized AI-powered matching! You can still search for jobs.', 'info')
    
    # Get search parameters
    query = request.args.get('query', '')
    location = request.args.get('location', '')
    
    # If no query, use top skill from profile or default
    if not query:
        candidate_skills = candidate_profile.get('skills', {})
        if candidate_skills and len(candidate_skills) > 0:
            try:
                query = max(candidate_skills, key=candidate_skills.get)
            except (ValueError, TypeError):
                query = 'Software Engineer'
        else:
            query = 'Software Engineer'
    
    # Fetch jobs from multiple sources
    all_jobs = []
    
    # Get jobs from database
    db_jobs = Job.query.all()
    for job in db_jobs:
        job_dict = job.to_dict()
        job_dict['source'] = 'internal'
        all_jobs.append(job_dict)
    
    # Get jobs from Indeed
    if indeed_service.is_configured():
        try:
            indeed_jobs = indeed_service.search_jobs(
                query=query,
                location=location,
                salary_min=candidate_profile.get('expected_ctc'),
                limit=10
            )
            all_jobs.extend(indeed_jobs)
        except Exception as e:
            print(f"Error fetching Indeed jobs: {e}")
    
    # Get jobs from Google Jobs
    if google_jobs_service.is_configured():
        try:
            google_jobs = google_jobs_service.search_jobs(
                query=query,
                location=location,
                salary_min=candidate_profile.get('expected_ctc'),
                limit=10
            )
            all_jobs.extend(google_jobs)
        except Exception as e:
            print(f"Error fetching Google Jobs: {e}")
    
    filtered_jobs = filter_jobs_by_search(all_jobs, query, location)
    job_pool = filtered_jobs if filtered_jobs else all_jobs
    if not filtered_jobs and query:
        flash('No direct matches found for your search. Showing closest recommendations instead.', 'warning')
    
    # Use AI to analyze and rank jobs
    if ai_matching_service.is_configured() and job_pool:
        matched_jobs = ai_matching_service.batch_analyze_jobs(
            candidate_profile,
            job_pool,
            limit=20
        )
    else:
        # Fallback to rule-based matching
        engine = RecommendationEngine()
        matched_jobs = engine.recommend_jobs(candidate_profile)
        # Add source info
        for job in matched_jobs:
            if 'source' not in job:
                job['source'] = 'internal'
        filtered_matches = filter_jobs_by_search(matched_jobs, query, location)
        if filtered_matches:
            matched_jobs = filtered_matches
    if not matched_jobs:
        matched_jobs = job_pool[:20] if job_pool else all_jobs[:20]
    
    # Group jobs by source
    jobs_by_source = {
        'internal': [j for j in matched_jobs if j.get('source') == 'internal'],
        'indeed': [j for j in matched_jobs if j.get('source') == 'indeed'],
        'google_jobs': [j for j in matched_jobs if j.get('source') == 'google_jobs'],
    }
    
    return render_template(
        'ai_matching.html',
        candidate_profile=candidate_profile,
        matched_jobs=matched_jobs[:20],  # Top 20 matches
        jobs_by_source=jobs_by_source,
        query=query,
        location=location,
        ai_enabled=ai_matching_service.is_configured(),
        indeed_enabled=indeed_service.is_configured(),
        google_enabled=google_jobs_service.is_configured(),
    )


@app.route('/api/ai-matching', methods=['POST'])
def api_ai_matching():
    """API endpoint for AI-powered job matching"""
    candidate_profile = session.get('candidate_profile')
    if not candidate_profile:
        return jsonify({'error': 'No candidate profile found'}), 400
    
    data = request.json
    query = data.get('query', '')
    location = data.get('location', '')
    
    # Fetch jobs
    all_jobs = []
    
    # Database jobs
    db_jobs = Job.query.all()
    for job in db_jobs:
        job_dict = job.to_dict()
        job_dict['source'] = 'internal'
        all_jobs.append(job_dict)
    
    # Indeed jobs
    if indeed_service.is_configured():
        indeed_jobs = indeed_service.search_jobs(
            query=query,
            location=location,
            salary_min=candidate_profile.get('expected_ctc'),
            limit=10
        )
        all_jobs.extend(indeed_jobs)
    
    # Google Jobs
    if google_jobs_service.is_configured():
        google_jobs = google_jobs_service.search_jobs(
            query=query,
            location=location,
            salary_min=candidate_profile.get('expected_ctc'),
            limit=10
        )
        all_jobs.extend(google_jobs)
    
    filtered_jobs = filter_jobs_by_search(all_jobs, query, location)
    job_pool = filtered_jobs if filtered_jobs else all_jobs
    
    # AI analysis
    if ai_matching_service.is_configured() and job_pool:
        matched_jobs = ai_matching_service.batch_analyze_jobs(
            candidate_profile,
            job_pool,
            limit=20
        )
    else:
        engine = RecommendationEngine()
        matched_jobs = engine.recommend_jobs(candidate_profile)
        filtered_matches = filter_jobs_by_search(matched_jobs, query, location)
        if filtered_matches:
            matched_jobs = filtered_matches
    
    if not matched_jobs:
        matched_jobs = job_pool[:20] if job_pool else all_jobs[:20]
    
    return jsonify({
        'success': True,
        'jobs': matched_jobs[:20],
        'total': len(matched_jobs),
        'queryFallback': not bool(filtered_jobs)
    })


@app.route('/adaptive-pathways')
def adaptive_pathways():
    """Adaptive learning pathways page"""
    candidate_profile = session.get('candidate_profile')
    
    if not candidate_profile:
        # Show empty state
        return render_template('adaptive_pathways.html',
                             profile=None,
                             active_pathways=[],
                             recommended_pathways=[],
                             completed_steps=0,
                             total_courses=0)
    
    # Get candidate skills
    candidate_skills = candidate_profile.get('skills', {})
    
    # Generate active pathways based on current progress
    active_pathways = generate_active_pathways(candidate_skills)
    
    # Generate recommended pathways
    recommended_pathways = generate_recommended_pathways(candidate_skills)
    
    # Calculate statistics
    completed_steps = sum(
        sum(1 for step in pathway['steps'] if step['status'] == 'completed')
        for pathway in active_pathways
    )
    
    total_courses = len(recommended_pathways) * 3  # Estimate 3 courses per pathway
    
    return render_template('adaptive_pathways.html',
                         profile=candidate_profile,
                         active_pathways=active_pathways,
                         recommended_pathways=recommended_pathways,
                         completed_steps=completed_steps,
                         total_courses=total_courses)


def generate_active_pathways(candidate_skills):
    """Generate active learning pathways based on current skills"""
    pathways = []
    
    # Identify skills in progress (40-69%)
    in_progress_skills = {k: v for k, v in candidate_skills.items() if 40 <= v < 70}
    
    for skill, score in list(in_progress_skills.items())[:2]:  # Top 2 in-progress skills
        pathway = {
            'title': f'{skill} Mastery Path',
            'level': 'intermediate',
            'description': f'Complete your {skill} journey from intermediate to advanced level with structured learning.',
            'progress': int(score),
            'steps': [
                {
                    'title': f'Foundation Assessment',
                    'description': f'Evaluate your current {skill} knowledge',
                    'status': 'completed'
                },
                {
                    'title': f'Core Concepts',
                    'description': f'Master fundamental {skill} concepts and best practices',
                    'status': 'current' if score < 60 else 'completed'
                },
                {
                    'title': f'Practical Projects',
                    'description': f'Build real-world projects using {skill}',
                    'status': 'current' if score >= 60 else 'locked'
                },
                {
                    'title': f'Advanced Techniques',
                    'description': f'Learn advanced {skill} patterns and optimizations',
                    'status': 'locked'
                },
                {
                    'title': f'Certification',
                    'description': f'Earn your {skill} certification',
                    'status': 'locked'
                }
            ],
            'next_action_url': f'/assessment?topic={skill}',
            'next_action_text': 'Continue Learning'
        }
        pathways.append(pathway)
    
    return pathways


def generate_recommended_pathways(candidate_skills):
    """Generate recommended pathways based on skill gaps and market demand"""
    
    # Define career pathways
    all_pathways = [
        {
            'title': 'Full Stack Web Developer',
            'level': 'intermediate',
            'description': 'Become a complete web developer with frontend and backend expertise. Build modern, scalable web applications.',
            'skills': ['JavaScript', 'React', 'Node.js', 'SQL', 'REST API'],
            'reason': 'High demand with 8000+ job openings. Your JavaScript skills provide a strong foundation.'
        },
        {
            'title': 'Data Science Professional',
            'level': 'intermediate',
            'description': 'Master data analysis, machine learning, and statistical modeling to extract insights from data.',
            'skills': ['Python', 'Data Science', 'Machine Learning', 'Statistics', 'Pandas'],
            'reason': 'Growing field with excellent salary prospects (₹12-28 LPA). Your analytical skills are valuable.'
        },
        {
            'title': 'Cloud Solutions Architect',
            'level': 'advanced',
            'description': 'Design and implement scalable cloud infrastructure using AWS, Azure, or GCP.',
            'skills': ['AWS', 'Docker', 'Kubernetes', 'DevOps', 'System Design'],
            'reason': 'Top-paying role (₹18-35 LPA) with 38% growth. Cloud skills are in high demand.'
        },
        {
            'title': 'AI/ML Engineer',
            'level': 'advanced',
            'description': 'Build intelligent systems using machine learning and deep learning technologies.',
            'skills': ['Machine Learning', 'Deep Learning', 'Python', 'TensorFlow', 'Neural Networks'],
            'reason': 'Fastest growing field with 45% growth rate. Salaries range from ₹15-30 LPA.'
        },
        {
            'title': 'DevOps Engineer',
            'level': 'intermediate',
            'description': 'Automate deployment pipelines and manage infrastructure for continuous delivery.',
            'skills': ['DevOps', 'Docker', 'Kubernetes', 'CI/CD', 'Linux'],
            'reason': '36% growth rate with strong demand. Essential for modern software development.'
        },
        {
            'title': 'Cybersecurity Specialist',
            'level': 'intermediate',
            'description': 'Protect systems and networks from cyber threats with security best practices.',
            'skills': ['Cybersecurity', 'Network Security', 'Python', 'Linux', 'Risk Management'],
            'reason': '35% growth with critical demand. Salary range: ₹10-24 LPA.'
        }
    ]
    
    # Score pathways based on existing skills
    scored_pathways = []
    for pathway in all_pathways:
        matching_skills = sum(1 for skill in pathway['skills'] if skill in candidate_skills)
        score = matching_skills / len(pathway['skills']) * 100
        
        if score < 80:  # Only recommend if not already proficient
            pathway['match_score'] = score
            scored_pathways.append(pathway)
    
    # Sort by match score and return top 3
    scored_pathways.sort(key=lambda x: x['match_score'], reverse=True)
    return scored_pathways[:3]


@app.route('/sdg-education')
def sdg_education():
    """SDG 4: Quality Education page"""
    return render_template('sdg_education.html')


@app.route('/market-insights')
def market_insights():
    """Market insights page with trending skills, news, and salary data"""
    
    # Get trending skills
    trending_skills = [
        {'name': 'Artificial Intelligence', 'demand': 98, 'growth': 45},
        {'name': 'Machine Learning', 'demand': 95, 'growth': 42},
        {'name': 'Cloud Computing (AWS)', 'demand': 95, 'growth': 38},
        {'name': 'Data Science', 'demand': 95, 'growth': 40},
        {'name': 'Cybersecurity', 'demand': 92, 'growth': 35},
        {'name': 'DevOps', 'demand': 90, 'growth': 36},
        {'name': 'React.js', 'demand': 90, 'growth': 32},
        {'name': 'Python', 'demand': 95, 'growth': 30},
        {'name': 'Docker & Kubernetes', 'demand': 88, 'growth': 34},
        {'name': 'Data Analysis', 'demand': 90, 'growth': 33},
    ]
    
    # Market statistics
    stats = {
        'total_jobs': '125K+',
        'trending_skills_count': '50+',
        'avg_salary': '18',
        'growth_rate': '42'
    }
    
    return render_template('market_insights.html',
                         trending_skills=trending_skills,
                         **stats)


@app.route('/skill-gap-analysis')
def skill_gap_analysis():
    """Comprehensive skill gap analysis page"""
    candidate_profile = session.get('candidate_profile')
    
    if not candidate_profile:
        # Show page with empty state
        return render_template('skill_gap_analysis.html',
                             profile=None,
                             skill_gaps=[],
                             strong_skills=[],
                             moderate_skills=[],
                             weak_skills=[],
                             trending_skills=get_trending_skills(),
                             trending_jobs=get_trending_jobs())
    
    # Get candidate skills
    candidate_skills = candidate_profile.get('skills', {})
    
    # Categorize skills by strength
    strong_skills = {k: v for k, v in candidate_skills.items() if v >= 70}
    moderate_skills = {k: v for k, v in candidate_skills.items() if 50 <= v < 70}
    weak_skills = {k: v for k, v in candidate_skills.items() if v < 50}
    
    # Calculate skill gaps with market demand
    skill_gaps = calculate_skill_gaps_with_market(candidate_skills)
    
    # Get market trends
    trending_skills = get_trending_skills()
    trending_jobs = get_trending_jobs()
    
    return render_template('skill_gap_analysis.html',
                         profile=candidate_profile,
                         skill_gaps=skill_gaps,
                         strong_skills=strong_skills,
                         moderate_skills=moderate_skills,
                         weak_skills=weak_skills,
                         trending_skills=trending_skills,
                         trending_jobs=trending_jobs)


def calculate_skill_gaps_with_market(candidate_skills):
    """Calculate skill gaps comparing candidate skills with market demand"""
    
    # Market demand data (percentage representing demand level)
    market_demand = {
        # Programming Languages
        'Python': 95,
        'JavaScript': 90,
        'Java': 85,
        'TypeScript': 80,
        'Go': 75,
        'Rust': 70,
        'C++': 75,
        'C#': 70,
        'PHP': 65,
        'Ruby': 60,
        
        # Data Science & ML
        'Machine Learning': 95,
        'Data Science': 95,
        'Deep Learning': 90,
        'Statistics': 85,
        'Data Analysis': 90,
        'Predictive Analytics': 80,
        'Big Data': 85,
        'Data Mining': 75,
        
        # Databases
        'SQL': 95,
        'PostgreSQL': 85,
        'MongoDB': 80,
        'Redis': 75,
        'Elasticsearch': 70,
        'MySQL': 85,
        'NoSQL': 80,
        
        # Web Development
        'React': 95,
        'Node.js': 90,
        'Angular': 80,
        'Vue.js': 75,
        'HTML/CSS': 85,
        'REST API': 90,
        'GraphQL': 75,
        
        # Cloud & DevOps
        'AWS': 95,
        'Docker': 90,
        'Kubernetes': 90,
        'Azure': 85,
        'GCP': 80,
        'DevOps': 90,
        'CI/CD': 85,
        'Microservices': 85,
        
        # AI/ML Tools
        'TensorFlow': 85,
        'PyTorch': 85,
        'Scikit-learn': 80,
        'Keras': 75,
        'Natural Language Processing': 85,
        'Computer Vision': 80,
        
        # Data Tools
        'Pandas': 90,
        'NumPy': 85,
        'Tableau': 85,
        'Power BI': 80,
        'R Programming': 70,
        
        # Soft Skills
        'Problem Solving': 95,
        'Communication': 90,
        'Teamwork': 90,
        'Leadership': 85,
        'Project Management': 85,
        'Agile': 85,
        'Scrum': 80,
        
        # Other
        'Git': 90,
        'Linux': 80,
        'System Design': 85,
        'Algorithms': 85,
        'Data Structures': 85,
    }
    
    gaps = []
    
    for skill, current_score in candidate_skills.items():
        demand = market_demand.get(skill, 70)  # Default 70% if not in list
        gap_percentage = max(0, demand - current_score)
        
        if gap_percentage > 0:  # Only include skills with gaps
            gaps.append({
                'skill': skill,
                'current_score': current_score,
                'market_demand': demand,
                'gap_percentage': gap_percentage,
                'priority': 'Critical' if gap_percentage >= 40 else 
                           'High' if gap_percentage >= 25 else 
                           'Medium' if gap_percentage >= 15 else 'Low'
            })
    
    # Sort by gap percentage (highest first)
    gaps.sort(key=lambda x: x['gap_percentage'], reverse=True)
    
    return gaps


def get_trending_skills():
    """Get trending skills with market data"""
    trending = [
        {
            'name': 'Artificial Intelligence',
            'demand': 98,
            'growth': 45,
            'salary': '15-30'
        },
        {
            'name': 'Machine Learning',
            'demand': 95,
            'growth': 42,
            'salary': '12-28'
        },
        {
            'name': 'Cloud Computing (AWS)',
            'demand': 95,
            'growth': 38,
            'salary': '10-25'
        },
        {
            'name': 'Data Science',
            'demand': 95,
            'growth': 40,
            'salary': '12-26'
        },
        {
            'name': 'Cybersecurity',
            'demand': 92,
            'growth': 35,
            'salary': '10-24'
        },
        {
            'name': 'DevOps',
            'demand': 90,
            'growth': 36,
            'salary': '10-22'
        },
        {
            'name': 'React.js',
            'demand': 90,
            'growth': 32,
            'salary': '8-20'
        },
        {
            'name': 'Python',
            'demand': 95,
            'growth': 30,
            'salary': '8-22'
        },
    ]
    
    return trending


def get_trending_jobs():
    """Get trending job roles"""
    jobs = [
        {
            'title': 'AI/ML Engineer',
            'openings': 5000,
            'salary_range': '15-30'
        },
        {
            'title': 'Data Scientist',
            'openings': 4500,
            'salary_range': '12-28'
        },
        {
            'title': 'Full Stack Developer',
            'openings': 8000,
            'salary_range': '8-20'
        },
        {
            'title': 'DevOps Engineer',
            'openings': 3500,
            'salary_range': '10-22'
        },
        {
            'title': 'Cloud Architect',
            'openings': 2500,
            'salary_range': '18-35'
        },
        {
            'title': 'Cybersecurity Analyst',
            'openings': 3000,
            'salary_range': '10-24'
        },
        {
            'title': 'Product Manager',
            'openings': 2000,
            'salary_range': '15-30'
        },
    ]
    
    return jobs


@app.route('/certifications')
def certifications():
    """Skills certification page showing all earned and available certificates"""
    candidate_profile = session.get('candidate_profile')
    
    if not candidate_profile:
        # Show empty state
        return render_template('certifications.html',
                             profile=None,
                             earned_certs=[],
                             in_progress_certs=[],
                             available_certs=[])
    
    # Get candidate skills
    candidate_skills = candidate_profile.get('skills', {})
    
    # Categorize certificates
    earned_certs = []
    in_progress_certs = []
    
    for skill, score in candidate_skills.items():
        if score >= 70:
            earned_certs.append({'skill': skill, 'score': score})
        elif score > 0:
            in_progress_certs.append({'skill': skill, 'score': score})
    
    # Sort by score
    earned_certs.sort(key=lambda x: x['score'], reverse=True)
    in_progress_certs.sort(key=lambda x: x['score'], reverse=True)
    
    # Available certificates (skills not yet assessed)
    all_skills = [
        'Python', 'JavaScript', 'Java', 'Machine Learning', 'Data Science',
        'AWS', 'React', 'Node.js', 'SQL', 'Docker', 'Kubernetes',
        'Data Analysis', 'Statistics', 'Deep Learning', 'DevOps',
        'Angular', 'Vue.js', 'MongoDB', 'PostgreSQL', 'TypeScript',
        'Go', 'Rust', 'C++', 'Cybersecurity', 'Cloud Computing'
    ]
    
    assessed_skills = set(candidate_skills.keys())
    available_certs = [skill for skill in all_skills if skill not in assessed_skills]
    
    return render_template('certifications.html',
                         profile=candidate_profile,
                         earned_certs=earned_certs,
                         in_progress_certs=in_progress_certs,
                         available_certs=available_certs)


@app.route('/certification/<skill>')
def certification(skill):
    candidate_profile = session.get('candidate_profile')
    if not candidate_profile:
        return redirect(url_for('assessment'))
    
    skill_score = candidate_profile.get('skills', {}).get(skill, 0)
    
    # Issue certification if score >= 70
    certified = skill_score >= 70
    
    return render_template('certification.html',
                         skill=skill,
                         score=skill_score,
                         certified=certified,
                         profile=candidate_profile)

if __name__ == '__main__':
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
    
    app.run(debug=True, port=5000)
