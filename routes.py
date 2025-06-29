from flask import render_template, request, redirect, url_for, session, flash, jsonify, render_template_string
from app import app, db
from models import User, Lesson, Quiz, Progress, CBCStrand, SMSLog, CBCBook
from ai_tutor import get_ai_feedback, get_lesson_explanation
from sms_handler import handle_sms_request, handle_ussd_request
from content_manager import get_lessons_by_grade, get_quiz_by_lesson
import json
from datetime import datetime

@app.route('/')
def index():
    """Main landing page - adaptive based on user type"""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_parent:
            return redirect(url_for('parent_dashboard'))
        else:
            return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/menu')
def menu():
    """Testing menu page with links to all routes"""
    return render_template('menu.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration - handles both students and parents"""
    if request.method == 'POST':
        username = request.form.get('username')
        phone_number = request.form.get('phone_number')
        email = request.form.get('email')
        password = request.form.get('password')
        age = request.form.get('age')
        grade_level = request.form.get('grade_level')
        is_parent = request.form.get('is_parent') == 'on'
        preferred_language = request.form.get('preferred_language', 'en')
        
        print(f"Registration attempt: username={username}, phone={phone_number}, is_parent={is_parent}")
        
        if not username or not password:
            flash('Username and password are required')
            return render_template('index.html')
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('index.html')
        
        # Handle parent vs student registration
        if is_parent:
            # For parents, age and grade_level are optional
            user = User(
                username=username,
                phone_number=phone_number,
                email=email,
                age=int(age) if age else None,
                grade_level=None,  # Parents don't have a grade level
                is_parent=is_parent,
                preferred_language=preferred_language
            )
        else:
            # For students, ensure grade_level is provided
            if not grade_level:
                flash('Grade level is required for student registration')
                return render_template('index.html')
            
            user = User(
                username=username,
                phone_number=phone_number,
                email=email,
                age=int(age) if age else None,
                grade_level=grade_level,
                is_parent=is_parent,
                preferred_language=preferred_language
            )
        # Set password (generate default for students if not provided)
        if password:
            user.set_password(password)
        elif not is_parent:
            # For students, use a simple default password
            user.set_password("student123")
        else:
            # Parents must provide a password
            flash('Password is required for parent accounts')
            return render_template('index.html')
        
        db.session.add(user)
        db.session.commit()
        
        session['user_id'] = user.id
        if is_parent:
            flash('Parent registration successful! Welcome to AI Academy!')
            return redirect(url_for('parent_dashboard'))
        else:
            flash('Student registration successful! Welcome to AI Academy!')
            return redirect(url_for('dashboard'))
    
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'GET':
        # If someone tries to access /login directly, redirect to home
        return redirect(url_for('index'))
    
    username = request.form.get('username')
    password = request.form.get('password')
    
    if not username or not password:
        flash('Please provide both username and password')
        return redirect(url_for('index'))
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.check_password(password):
        session['user_id'] = user.id
        session.permanent = True  # Make session permanent
        flash('Login successful!')
        
        if user.is_parent:
            return redirect(url_for('parent_dashboard'))
        else:
            return redirect(url_for('dashboard'))
    else:
        flash('Invalid username or password')
        return redirect(url_for('index'))

@app.route('/logout')
def logout():
    """User logout"""
    session.pop('user_id', None)
    flash('You have been logged out successfully')
    return redirect(url_for('index'))

@app.route('/debug_session')
def debug_session():
    """Debug session information"""
    return {
        'session_data': dict(session),
        'has_user_id': 'user_id' in session,
        'user_id': session.get('user_id', 'None'),
        'cookies_enabled': True
    }

@app.route('/simple_login')
def simple_login():
    """Simple login page without complex JavaScript"""
    return render_template('simple_login.html')

@app.route('/student_login_demo')
def student_login_demo():
    """Student login demonstration page"""
    return render_template('student_login_demo.html')

@app.route('/register_child', methods=['GET', 'POST'])
def register_child():
    """Register a child account linked to parent"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    parent = User.query.get(session['user_id'])
    if not parent or not parent.is_parent:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        child_username = request.form.get('child_username')
        child_age = request.form.get('child_age')
        child_grade = request.form.get('child_grade')
        child_password = request.form.get('child_password', 'student123')  # Default password
        child_language = request.form.get('child_language', 'en')
        
        # Validate required fields
        if not child_username or not child_age or not child_grade:
            flash('Please fill in all required fields')
            return render_template('register_child.html', parent=parent)
        
        # Check if username already exists
        if User.query.filter_by(username=child_username).first():
            flash('Username already exists. Please choose a different one.')
            return render_template('register_child.html', parent=parent)
        
        # Create child account
        child = User(
            username=child_username,
            age=int(child_age),
            grade_level=child_grade,
            is_parent=False,
            parent_id=parent.id,
            preferred_language=child_language,
            phone_number=None,  # Children don't need unique phone numbers
            email=None  # Children don't need unique emails
        )
        child.set_password(child_password)
        
        db.session.add(child)
        db.session.commit()
        
        flash(f'Student {child_username} registered successfully! Password: {child_password}')
        return redirect(url_for('parent_dashboard'))
    
    return render_template('register_child.html', parent=parent)

@app.route('/dashboard')
def dashboard():
    """Student dashboard showing available lessons and progress"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    if not user or user.is_parent:
        return redirect(url_for('parent_dashboard'))
    
    # Get lessons for user's grade level
    lessons = get_lessons_by_grade(user.grade_level)
    
    # Get CBC books for student's grade level
    grade_number = None
    if user.grade_level:
        # Extract grade number from grade_level string (e.g., "Grade 4" -> 4)
        grade_parts = user.grade_level.split()
        if len(grade_parts) >= 2 and grade_parts[1].isdigit():
            grade_number = int(grade_parts[1])
    
    cbc_books = CBCBook.query.filter_by(grade=grade_number).order_by(CBCBook.subject, CBCBook.title).all() if grade_number else []
    
    # Convert lessons to JSON-serializable format
    lessons_json = []
    for lesson in lessons:
        lessons_json.append({
            'id': lesson.id,
            'title': lesson.title,
            'title_sw': lesson.title_sw,
            'cbc_strand': lesson.cbc_strand,
            'grade_level': lesson.grade_level,
            'lesson_type': lesson.lesson_type,
            'difficulty_level': lesson.difficulty_level,
            'estimated_duration': lesson.estimated_duration
        })
    
    # Get user's progress
    progress_records = Progress.query.filter_by(user_id=user.id).all()
    progress_dict = {p.lesson_id: p for p in progress_records}
    
    # Get CBC strands progress
    strands_progress = db.session.query(CBCStrand.name, db.func.avg(Progress.score))\
        .join(Lesson, Lesson.cbc_strand == CBCStrand.name)\
        .join(Progress, Progress.lesson_id == Lesson.id)\
        .filter(Progress.user_id == user.id)\
        .group_by(CBCStrand.name).all()
    
    return render_template('dashboard_simple.html', 
                         user=user, 
                         lessons=lessons, 
                         cbc_books=cbc_books,
                         progress_dict=progress_dict,
                         strands_progress=strands_progress)

@app.route('/lesson/<int:lesson_id>')
def lesson(lesson_id):
    """Display individual lesson content"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    lesson = Lesson.query.get_or_404(lesson_id)
    
    # Check if user has started this lesson
    progress = Progress.query.filter_by(user_id=user.id, lesson_id=lesson_id).first()
    if not progress:
        progress = Progress(user_id=user.id, lesson_id=lesson_id, status='started')
        db.session.add(progress)
        db.session.commit()
    
    # Get lesson content in preferred language
    content = lesson.content_sw if user.preferred_language == 'sw' and lesson.content_sw else lesson.content
    title = lesson.title_sw if user.preferred_language == 'sw' and lesson.title_sw else lesson.title
    
    return render_template('lesson.html', 
                         lesson=lesson, 
                         content=content, 
                         title=title,
                         user=user,
                         progress=progress)

@app.route('/quiz/<int:lesson_id>')
def quiz(lesson_id):
    """Display quiz for a lesson"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    lesson = Lesson.query.get_or_404(lesson_id)
    quiz_questions = get_quiz_by_lesson(lesson_id)
    
    if not quiz_questions:
        flash('No quiz available for this lesson')
        return redirect(url_for('lesson', lesson_id=lesson_id))
    
    return render_template('quiz.html', 
                         lesson=lesson, 
                         quiz_questions=quiz_questions,
                         user=user)

@app.route('/submit_quiz', methods=['POST'])
def submit_quiz():
    """Handle quiz submission and provide AI feedback"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    lesson_id = request.form.get('lesson_id')
    answers = request.form.to_dict()
    
    # Calculate score
    quiz_questions = Quiz.query.filter_by(lesson_id=lesson_id).all()
    correct_answers = 0
    total_questions = len(quiz_questions)
    
    for question in quiz_questions:
        user_answer = answers.get(f'question_{question.id}')
        if user_answer == question.correct_answer:
            correct_answers += 1
    
    score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    
    # Update progress
    progress = Progress.query.filter_by(user_id=user.id, lesson_id=lesson_id).first()
    if progress:
        progress.score = score
        progress.attempts += 1
        progress.status = 'completed' if score >= 70 else 'started'
        if score >= 90:
            progress.status = 'mastered'
        progress.completed_at = datetime.utcnow()
    
    # Get AI feedback
    lesson = Lesson.query.get(lesson_id)
    feedback = get_ai_feedback(
        lesson_title=lesson.title,
        score=score,
        answers=answers,
        quiz_questions=quiz_questions,
        user_language=user.preferred_language
    )
    
    progress.ai_feedback = feedback
    db.session.commit()
    
    flash(f'Quiz completed! Score: {score:.1f}%')
    return render_template('quiz.html', 
                         lesson=lesson,
                         quiz_questions=quiz_questions,
                         user=user,
                         score=score,
                         ai_feedback=feedback,
                         completed=True)

@app.route('/parent_dashboard')
def parent_dashboard():
    """Parent dashboard showing children's progress"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    if not user or not user.is_parent:
        return redirect(url_for('dashboard'))
    
    # Get children's progress
    children = User.query.filter_by(parent_id=user.id).all()
    children_progress = {}
    
    for child in children:
        progress_records = Progress.query.filter_by(user_id=child.id).all()
        lessons_completed = len([p for p in progress_records if p.status == 'completed'])
        lessons_mastered = len([p for p in progress_records if p.status == 'mastered'])
        avg_score = sum(p.score for p in progress_records if p.score) / len(progress_records) if progress_records else 0
        
        # CBC strands progress
        strands_progress = db.session.query(CBCStrand.name, db.func.avg(Progress.score))\
            .join(Lesson, Lesson.cbc_strand == CBCStrand.name)\
            .join(Progress, Progress.lesson_id == Lesson.id)\
            .filter(Progress.user_id == child.id)\
            .group_by(CBCStrand.name).all()
        
        children_progress[child.id] = {
            'child': {
                'id': child.id,
                'username': child.username,
                'age': child.age,
                'grade_level': child.grade_level,
                'preferred_language': child.preferred_language,
                'created_at': child.created_at.isoformat() if child.created_at else None
            },
            'lessons_completed': lessons_completed,
            'lessons_mastered': lessons_mastered,
            'avg_score': avg_score,
            'strands_progress': [(strand[0], float(strand[1]) if strand[1] else 0) for strand in strands_progress],
            'recent_progress': []  # Simplified for JSON serialization
        }
    
    return render_template('parent_dashboard.html', 
                         user=user,
                         children=children,
                         children_progress=children_progress)

@app.route('/sms', methods=['POST'])
def handle_sms():
    """Handle incoming SMS messages"""
    from_number = request.form.get('From')
    message_body = request.form.get('Body')
    
    # Log the SMS
    sms_log = SMSLog(
        phone_number=from_number,
        message_type='incoming',
        content=message_body
    )
    db.session.add(sms_log)
    
    # Process the SMS
    response = handle_sms_request(from_number, message_body)
    
    # Log the response
    sms_log.response = response
    db.session.commit()
    
    return f'<Response><Message>{response}</Message></Response>'

@app.route('/ussd', methods=['POST'])
def handle_ussd():
    """Handle USSD requests"""
    session_id = request.form.get('sessionId')
    service_code = request.form.get('serviceCode')
    phone_number = request.form.get('phoneNumber')
    text = request.form.get('text')
    
    # Log the USSD request
    ussd_log = SMSLog(
        phone_number=phone_number,
        message_type='ussd',
        content=text,
        session_id=session_id
    )
    db.session.add(ussd_log)
    
    # Process the USSD request
    response = handle_ussd_request(session_id, phone_number, text, service_code)
    
    # Log the response
    ussd_log.response = response
    db.session.commit()
    
    return response

@app.route('/api/lesson_help/<int:lesson_id>')
def lesson_help(lesson_id):
    """Get AI help for a specific lesson"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(session['user_id'])
    lesson = Lesson.query.get_or_404(lesson_id)
    question = request.args.get('question', '')
    
    help_text = get_lesson_explanation(
        lesson_title=lesson.title,
        lesson_content=lesson.content,
        student_question=question,
        user_language=user.preferred_language
    )
    
    return jsonify({'help': help_text})

@app.route('/cbc_knowledge_test')
def cbc_knowledge_test():
    """Test CBC knowledge base integration"""
    from cbc_knowledge_base import search_knowledge_base
    from models import CBCKnowledgeBase
    
    # Get knowledge base count
    total_entries = CBCKnowledgeBase.query.count()
    
    # Test search functionality
    test_searches = [
        ("mathematics", "Mathematics"),
        ("verb", "English"),
        ("plant", "Science"),
        ("community", "Social Studies")
    ]
    
    results = {}
    for query, subject in test_searches:
        search_results = search_knowledge_base(query, subject=subject, limit=3)
        results[f"{query} ({subject})"] = search_results
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>CBC Knowledge Base Test</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <div class="container py-4">
            <h1 class="mb-4">CBC Knowledge Base Test</h1>
            
            <div class="alert alert-success">
                <strong>Total Knowledge Base Entries:</strong> {{ total_entries }}
            </div>
            
            <h3>Search Test Results:</h3>
            
            {% for search_term, search_results in results.items() %}
            <div class="card mb-3">
                <div class="card-header bg-primary text-white">
                    <h5 class="mb-0">Search: {{ search_term }}</h5>
                </div>
                <div class="card-body">
                    {% if search_results %}
                        {% for result in search_results %}
                        <div class="border-bottom pb-2 mb-2">
                            <strong>{{ result.subject }} - Grade {{ result.grade }}</strong><br>
                            <strong>Q:</strong> {{ result.question }}<br>
                            <strong>A:</strong> {{ result.answer }}<br>
                            <small class="text-muted">Source: {{ result.source }}</small>
                        </div>
                        {% endfor %}
                    {% else %}
                        <p class="text-muted">No results found</p>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
            
            <div class="alert alert-info mt-4">
                <h5>How Mwalimu AI Uses This Knowledge:</h5>
                <ul>
                    <li>Provides curriculum-specific fallback responses when OpenAI is unavailable</li>
                    <li>Enriches AI responses with authentic CBC context</li>
                    <li>Ensures accuracy for grade-specific content</li>
                    <li>Supports both English and Kiswahili educational content</li>
                </ul>
            </div>
            
            <a href="/menu" class="btn btn-primary">Back to Menu</a>
        </div>
    </body>
    </html>
    """, total_entries=total_entries, results=results)

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html', error='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('base.html', error='Internal server error'), 500
