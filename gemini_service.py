"""
Gemini API service for generating assessment questions
"""
import os
import json
from config import Config

def initialize_gemini():
    """Initialize Gemini API with API key"""
    api_key = Config.GEMINI_API_KEY or os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables or config")
    # Import the google generative AI client lazily so the module can be
    # imported even when the package isn't installed in the environment.
    try:
        import google.generativeai as genai
    except Exception as e:
        raise
    genai.configure(api_key=api_key)
    # Try gemini-pro first, fallback to gemini-1.5-flash if available
    try:
        return genai.GenerativeModel('gemini-pro')
    except:
        try:
            return genai.GenerativeModel('gemini-1.5-flash')
        except:
            return genai.GenerativeModel('gemini-1.5-pro')

def generate_assessment_questions(topic, num_questions=5, difficulty='intermediate'):
    """
    Generate assessment questions for a given topic using Gemini API
    
    Args:
        topic: The topic/skill area (e.g., 'Python', 'JavaScript', 'Problem Solving')
        num_questions: Number of questions to generate (default: 5)
        difficulty: Difficulty level - 'beginner', 'intermediate', or 'advanced' (default: 'intermediate')
    
    Returns:
        List of dictionaries containing question data
    """
    try:
        model = initialize_gemini()
        
        # Customize prompt based on difficulty
        difficulty_guidelines = {
            'beginner': """
- Focus on fundamental concepts and basic syntax
- Test understanding of core principles
- Include straightforward scenarios
- Avoid complex edge cases""",
            'intermediate': """
- Test practical application of concepts
- Include real-world scenarios
- Cover common patterns and best practices
- Test problem-solving abilities""",
            'advanced': """
- Test deep understanding and expertise
- Include complex scenarios and edge cases
- Cover advanced patterns, optimizations, and architecture
- Test ability to make trade-offs and design decisions
- Include performance, scalability, and security considerations
- Require synthesis of multiple concepts"""
        }
        
        guidelines = difficulty_guidelines.get(difficulty, difficulty_guidelines['intermediate'])
        
        prompt = f"""You are an expert assessment creator. Generate {num_questions} high-quality multiple-choice questions for: {topic}

DIFFICULTY LEVEL: {difficulty.upper()}

REQUIREMENTS:
{guidelines}

CRITICAL RULES:
1. Each question MUST have EXACTLY 4 distinct options
2. Options must be clearly different from each other
3. Only ONE option should be correct
4. Wrong options should be plausible but clearly incorrect
5. Questions must be specific, clear, and unambiguous
6. Test practical knowledge, not just memorization
7. Use real-world scenarios when possible
8. Avoid trick questions or ambiguous wording

EXAMPLE FORMAT:
{{
  "question": "What is the primary purpose of the 'async' keyword in JavaScript?",
  "options": [
    "To make a function return a Promise",
    "To pause execution of the entire program",
    "To create a new thread for parallel execution",
    "To declare a variable that can be accessed asynchronously"
  ],
  "correct_answer": 0,
  "points": 10,
  "explanation": "The async keyword makes a function return a Promise, enabling asynchronous operations."
}}

Now generate {num_questions} questions for {topic} at {difficulty} level.

Return ONLY a valid JSON array with this exact structure. No markdown, no code blocks, no extra text:
[
  {{
    "question": "...",
    "options": ["...", "...", "...", "..."],
    "correct_answer": 0,
    "points": 10,
    "explanation": "..."
  }}
]"""

        response = model.generate_content(prompt)
        
        # Extract JSON from response
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith('```'):
            # Find the JSON part
            start_idx = response_text.find('[')
            end_idx = response_text.rfind(']') + 1
            if start_idx != -1 and end_idx > start_idx:
                response_text = response_text[start_idx:end_idx]
        elif response_text.startswith('```json'):
            response_text = response_text.replace('```json', '').replace('```', '').strip()
        
        # Parse JSON
        questions = json.loads(response_text)
        
        # Validate and format questions
        formatted_questions = []
        for i, q in enumerate(questions):
            if not isinstance(q, dict):
                continue
                
            # Validate required fields
            if 'question' not in q or 'options' not in q:
                continue
            
            # Validate options
            options = q.get('options', [])
            if not isinstance(options, list) or len(options) < 4:
                continue
            
            # Ensure exactly 4 options
            options = options[:4]
            
            # Validate correct_answer
            correct_answer = q.get('correct_answer', 0)
            if not isinstance(correct_answer, int) or correct_answer < 0 or correct_answer >= len(options):
                correct_answer = 0
            
            # Validate question text
            question_text = str(q.get('question', '')).strip()
            if not question_text or len(question_text) < 10:
                continue
            
            # Validate all options are non-empty and unique
            options = [str(opt).strip() for opt in options]
            if len(set(options)) != 4 or any(not opt for opt in options):
                continue
            
            formatted_questions.append({
                'id': i + 1,
                'question': question_text,
                'options': options,
                'correct_answer': correct_answer,
                'points': q.get('points', 10),
                'explanation': str(q.get('explanation', '')).strip(),
                'skill': topic
            })
        
        # If we don't have enough valid questions, return what we have or fallback
        if len(formatted_questions) < num_questions:
            print(f"Warning: Only generated {len(formatted_questions)} valid questions out of {num_questions} requested")
        
        return formatted_questions[:num_questions] if formatted_questions else generate_fallback_questions(topic, num_questions)
        
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        response_text = response.text if 'response' in locals() else "No response"
        print(f"Response text: {response_text[:500] if response_text else 'N/A'}")
        # Return fallback questions
        return generate_fallback_questions(topic, num_questions)
    except Exception as e:
        print(f"Error generating questions with Gemini: {e}")
        # Return fallback questions
        return generate_fallback_questions(topic, num_questions)

def generate_fallback_questions(topic, num_questions=5):
    """Generate relevant fallback questions if Gemini API fails"""
    
    # Topic-specific fallback questions
    fallback_templates = {
        'Python': [
            {
                'question': 'What is the correct way to create a list in Python?',
                'options': ['my_list = []', 'my_list = ()', 'my_list = {}', 'my_list = <>'],
                'correct_answer': 0,
                'explanation': 'Square brackets [] are used to create lists in Python.'
            },
            {
                'question': 'Which keyword is used to define a function in Python?',
                'options': ['def', 'function', 'func', 'define'],
                'correct_answer': 0,
                'explanation': 'The def keyword is used to define functions in Python.'
            },
            {
                'question': 'What does the len() function do in Python?',
                'options': ['Returns the length of an object', 'Converts to lowercase', 'Removes whitespace', 'Sorts a list'],
                'correct_answer': 0,
                'explanation': 'len() returns the number of items in an object.'
            },
        ],
        'JavaScript': [
            {
                'question': 'Which keyword is used to declare a constant in JavaScript?',
                'options': ['const', 'let', 'var', 'constant'],
                'correct_answer': 0,
                'explanation': 'const is used to declare constants that cannot be reassigned.'
            },
            {
                'question': 'What does === operator do in JavaScript?',
                'options': ['Strict equality comparison', 'Assignment', 'Loose equality', 'Not equal'],
                'correct_answer': 0,
                'explanation': '=== checks for equality without type coercion.'
            },
        ],
        'SQL': [
            {
                'question': 'Which SQL statement is used to retrieve data from a database?',
                'options': ['SELECT', 'GET', 'RETRIEVE', 'FETCH'],
                'correct_answer': 0,
                'explanation': 'SELECT is the standard SQL command to query data.'
            },
            {
                'question': 'What does the WHERE clause do in SQL?',
                'options': ['Filters records', 'Sorts records', 'Groups records', 'Joins tables'],
                'correct_answer': 0,
                'explanation': 'WHERE filters records based on specified conditions.'
            },
        ],
        'Machine Learning': [
            {
                'question': 'What is supervised learning?',
                'options': ['Learning from labeled data', 'Learning without labels', 'Reinforcement learning', 'Unsupervised clustering'],
                'correct_answer': 0,
                'explanation': 'Supervised learning uses labeled training data to learn patterns.'
            },
            {
                'question': 'What is overfitting in machine learning?',
                'options': ['Model performs well on training but poorly on test data', 'Model performs poorly on all data', 'Model is too simple', 'Model has too few parameters'],
                'correct_answer': 0,
                'explanation': 'Overfitting occurs when a model learns training data too well, including noise.'
            },
        ],
    }
    
    # Get topic-specific questions or generate generic ones
    if topic in fallback_templates:
        base_questions = fallback_templates[topic]
    else:
        # Generic fallback questions
        base_questions = [
            {
                'question': f'What is a fundamental concept in {topic}?',
                'options': [
                    f'Core principle of {topic}',
                    f'Unrelated concept',
                    f'Incorrect approach',
                    f'Deprecated method'
                ],
                'correct_answer': 0,
                'explanation': f'This tests basic understanding of {topic}.'
            },
            {
                'question': f'Which best practice applies to {topic}?',
                'options': [
                    f'Follow industry standards for {topic}',
                    f'Ignore best practices',
                    f'Use outdated methods',
                    f'Skip documentation'
                ],
                'correct_answer': 0,
                'explanation': f'Following best practices is essential in {topic}.'
            },
        ]
    
    # Format and return questions
    questions = []
    for i in range(min(num_questions, len(base_questions))):
        q = base_questions[i % len(base_questions)]
        questions.append({
            'id': i + 1,
            'question': q['question'],
            'options': q['options'],
            'correct_answer': q['correct_answer'],
            'points': 10,
            'explanation': q['explanation'],
            'skill': topic
        })
    
    # If we need more questions, repeat with variations
    while len(questions) < num_questions:
        i = len(questions)
        q = base_questions[i % len(base_questions)]
        questions.append({
            'id': i + 1,
            'question': q['question'],
            'options': q['options'],
            'correct_answer': q['correct_answer'],
            'points': 10,
            'explanation': q['explanation'],
            'skill': topic
        })
    
    return questions[:num_questions]

