import os
from twilio.rest import Client
from models import User, Lesson, Progress, SMSLog
from app import db
from ai_tutor import get_ai_feedback
import re

# Twilio configuration
TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "your-twilio-sid")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "your-twilio-token")
TWILIO_PHONE_NUMBER = os.environ.get("TWILIO_PHONE_NUMBER", "+1234567890")

def send_sms(to_phone_number: str, message: str) -> bool:
    """Send SMS message using Twilio"""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=to_phone_number
        )
        
        return True
    except Exception as e:
        print(f"Failed to send SMS: {e}")
        return False

def handle_sms_request(from_number: str, message_body: str) -> str:
    """Process incoming SMS and return appropriate response"""
    
    # Clean phone number format
    phone_number = clean_phone_number(from_number)
    
    # Find or create user based on phone number
    user = User.query.filter_by(phone_number=phone_number).first()
    
    # Parse the message
    message_body = message_body.strip().lower()
    
    # Command patterns
    if message_body.startswith('register'):
        return handle_sms_registration(phone_number, message_body)
    elif message_body.startswith('lesson'):
        return handle_sms_lesson_request(user, message_body)
    elif message_body.startswith('quiz'):
        return handle_sms_quiz_request(user, message_body)
    elif message_body.startswith('progress'):
        return handle_sms_progress_request(user)
    elif message_body.startswith('help'):
        return handle_sms_help_request(user, message_body)
    elif message_body in ['hi', 'hello', 'hujambo', 'mambo']:
        return handle_sms_greeting(user)
    else:
        # Try to interpret as a quiz answer or general question
        return handle_sms_general_input(user, message_body)

def handle_sms_registration(phone_number: str, message: str) -> str:
    """Handle SMS registration: REGISTER [NAME] [GRADE] [LANGUAGE]"""
    
    parts = message.split()
    if len(parts) < 4:
        return ("SMS Registration: Send 'REGISTER [Your Name] [Grade] [EN/SW]'\n"
                "Example: REGISTER John 5 EN\n"
                "Usajili: Tuma 'REGISTER [Jina] [Darasa] [EN/SW]'")
    
    try:
        name = parts[1]
        grade = parts[2]
        language = parts[3].lower()
        
        # Check if user already exists
        existing_user = User.query.filter_by(phone_number=phone_number).first()
        if existing_user:
            return "You are already registered! Send HELP for commands.\nUmeshasajiliwa! Tuma HELP kwa maagizo."
        
        # Create new user
        user = User(
            username=f"sms_user_{phone_number[-6:]}",
            phone_number=phone_number,
            grade_level=f"Grade {grade}",
            preferred_language='sw' if language == 'sw' else 'en',
            age=int(grade) + 5 if grade.isdigit() else 10
        )
        
        db.session.add(user)
        db.session.commit()
        
        welcome_msg = (
            f"Welcome {name}! You're registered for Grade {grade}.\n"
            f"Send LESSON to start learning!\n"
            f"Karibu {name}! Umesajiliwa Darasa {grade}.\n"
            f"Tuma LESSON kuanza kujifunza!"
        )
        
        return welcome_msg
        
    except Exception as e:
        return ("Registration failed. Use: REGISTER [Name] [Grade] [EN/SW]\n"
                "Usajili umeshindwa. Tumia: REGISTER [Jina] [Darasa] [EN/SW]")

def handle_sms_lesson_request(user: User, message: str) -> str:
    """Handle lesson requests via SMS"""
    
    if not user:
        return ("Please register first: REGISTER [Name] [Grade] [EN/SW]\n"
                "Tafadhali jisajili kwanza: REGISTER [Jina] [Darasa] [EN/SW]")
    
    # Get available lessons for user's grade
    lessons = Lesson.query.filter_by(grade_level=user.grade_level).limit(3).all()
    
    if not lessons:
        return ("No lessons available for your grade.\n"
                "Hakuna masomo kwa darasa lako.")
    
    # Send first lesson content (shortened for SMS)
    lesson = lessons[0]
    content = lesson.content_sw if user.preferred_language == 'sw' and lesson.content_sw else lesson.content
    
    # Truncate content for SMS (160 char limit considerations)
    short_content = content[:200] + "..." if len(content) > 200 else content
    
    response = f"LESSON: {lesson.title}\n{short_content}\n\nSend QUIZ for questions!"
    
    # Create or update progress
    progress = Progress.query.filter_by(user_id=user.id, lesson_id=lesson.id).first()
    if not progress:
        progress = Progress(user_id=user.id, lesson_id=lesson.id, status='started')
        db.session.add(progress)
        db.session.commit()
    
    return response

def handle_sms_quiz_request(user: User, message: str) -> str:
    """Handle quiz requests via SMS"""
    
    if not user:
        return ("Please register first: REGISTER [Name] [Grade] [EN/SW]\n"
                "Tafadhali jisajili kwanza: REGISTER [Jina] [Darasa] [EN/SW]")
    
    # Get user's current lesson
    progress = Progress.query.filter_by(user_id=user.id, status='started').first()
    
    if not progress:
        return ("Start a lesson first! Send LESSON\n"
                "Anza somo kwanza! Tuma LESSON")
    
    lesson = progress.lesson
    quiz = lesson.quizzes.first()
    
    if not quiz:
        return ("No quiz available for current lesson.\n"
                "Hakuna jaribio kwa somo hili.")
    
    question = quiz.question_sw if user.preferred_language == 'sw' and quiz.question_sw else quiz.question
    options_text = "\n".join([f"{i+1}. {opt}" for i, opt in enumerate(quiz.options)])
    
    response = f"QUIZ: {question}\n{options_text}\n\nReply with number (1-{len(quiz.options)})"
    
    return response

def handle_sms_progress_request(user: User) -> str:
    """Handle progress requests via SMS"""
    
    if not user:
        return ("Please register first: REGISTER [Name] [Grade] [EN/SW]\n"
                "Tafadhali jisajili kwanza: REGISTER [Jina] [Darasa] [EN/SW]")
    
    progress_records = Progress.query.filter_by(user_id=user.id).all()
    
    if not progress_records:
        return ("No progress yet. Start with LESSON!\n"
                "Bado hakuna maendeleo. Anza na LESSON!")
    
    completed = len([p for p in progress_records if p.status == 'completed'])
    avg_score = sum(p.score for p in progress_records if p.score) / len(progress_records)
    
    if user.preferred_language == 'sw':
        return f"Maendeleo yako:\nMasomo: {completed}\nAlama: {avg_score:.1f}%\nEndelea hivyo!"
    else:
        return f"Your Progress:\nLessons: {completed}\nAverage: {avg_score:.1f}%\nKeep it up!"

def handle_sms_help_request(user: User, message: str) -> str:
    """Handle help requests via SMS"""
    
    if user and user.preferred_language == 'sw':
        return ("MAAGIZO:\nLESSON - Soma somo\nQUIZ - Jaribio\nPROGRESS - Maendeleo\nHELP - Msaada")
    else:
        return ("COMMANDS:\nLESSON - Start lesson\nQUIZ - Take quiz\nPROGRESS - View progress\nHELP - Show help")

def handle_sms_greeting(user: User) -> str:
    """Handle greeting messages"""
    
    if user:
        if user.preferred_language == 'sw':
            return f"Hujambo {user.username}! Tuma LESSON kuanza kujifunza."
        else:
            return f"Hello {user.username}! Send LESSON to start learning."
    else:
        return ("Hello! Register first: REGISTER [Name] [Grade] [EN/SW]\n"
                "Hujambo! Jisajili kwanza: REGISTER [Jina] [Darasa] [EN/SW]")

def handle_sms_general_input(user: User, message: str) -> str:
    """Handle general input - could be quiz answers or questions"""
    
    if not user:
        return handle_sms_greeting(None)
    
    # Check if it's a number (possibly quiz answer)
    if message.isdigit():
        return handle_quiz_answer(user, int(message))
    
    # Otherwise treat as a question for AI tutor
    try:
        from ai_tutor import get_lesson_explanation
        
        # Get user's current lesson for context
        progress = Progress.query.filter_by(user_id=user.id, status='started').first()
        lesson_title = progress.lesson.title if progress else "General Question"
        lesson_content = progress.lesson.content if progress else ""
        
        response = get_lesson_explanation(
            lesson_title=lesson_title,
            lesson_content=lesson_content,
            student_question=message,
            user_language=user.preferred_language
        )
        
        return f"Mwalimu AI: {response}"
        
    except Exception as e:
        return ("I didn't understand. Send HELP for commands.\n"
                "Sijaelewa. Tuma HELP kwa maagizo.")

def handle_quiz_answer(user: User, answer: int) -> str:
    """Handle quiz answer submission"""
    
    # Get user's current quiz
    progress = Progress.query.filter_by(user_id=user.id, status='started').first()
    
    if not progress:
        return ("No active quiz. Send LESSON first.\n"
                "Hakuna jaribio. Tuma LESSON kwanza.")
    
    lesson = progress.lesson
    quiz = lesson.quizzes.first()
    
    if not quiz or answer < 1 or answer > len(quiz.options):
        return ("Invalid answer. Try again with 1-{len(quiz.options) if quiz else 4}.\n"
                "Jibu batili. Jaribu tena na 1-{len(quiz.options) if quiz else 4}.")
    
    # Check answer
    user_answer = quiz.options[answer - 1]
    is_correct = user_answer == quiz.correct_answer
    
    # Update progress
    progress.attempts += 1
    progress.score = 100 if is_correct else 0
    progress.status = 'completed' if is_correct else 'started'
    
    db.session.commit()
    
    if is_correct:
        if user.preferred_language == 'sw':
            return f"Hongera! Jibu sahihi ni: {quiz.correct_answer}\nTuma LESSON kwa somo jingine!"
        else:
            return f"Correct! The answer is: {quiz.correct_answer}\nSend LESSON for next lesson!"
    else:
        explanation = quiz.explanation_sw if user.preferred_language == 'sw' and quiz.explanation_sw else quiz.explanation
        return f"Not quite. Correct answer: {quiz.correct_answer}\n{explanation}\nTry again!"

def handle_ussd_request(session_id: str, phone_number: str, text: str, service_code: str) -> str:
    """Handle USSD session requests"""
    
    # Clean phone number
    phone_number = clean_phone_number(phone_number)
    
    # Parse USSD input
    input_parts = text.split('*') if text else []
    
    # Find or create user
    user = User.query.filter_by(phone_number=phone_number).first()
    
    # USSD Menu Structure
    if text == "":
        # Main menu
        return ("CON Welcome to AI Academy\n"
                "1. Register\n"
                "2. Start Lesson\n"
                "3. Take Quiz\n"
                "4. View Progress\n"
                "5. Help")
    
    elif text == "1":
        # Registration menu
        return ("CON Registration\n"
                "Enter: Name*Grade*Language\n"
                "Example: John*5*EN\n"
                "Languages: EN or SW")
    
    elif text.startswith("1*"):
        # Handle registration
        reg_data = text[2:].split('*')
        if len(reg_data) == 3:
            return handle_ussd_registration(phone_number, reg_data)
        else:
            return "END Invalid format. Try again."
    
    elif text == "2":
        # Start lesson
        if not user:
            return "END Please register first (Option 1)"
        return handle_ussd_lesson(user)
    
    elif text == "3":
        # Take quiz
        if not user:
            return "END Please register first (Option 1)"
        return handle_ussd_quiz(user)
    
    elif text.startswith("3*"):
        # Quiz answer
        answer = text.split('*')[-1]
        if not user:
            return "END Please register first"
        return handle_ussd_quiz_answer(user, answer)
    
    elif text == "4":
        # View progress
        if not user:
            return "END Please register first (Option 1)"
        return handle_ussd_progress(user)
    
    elif text == "5":
        # Help
        return ("END AI Academy Help\n"
                "SMS Commands: LESSON, QUIZ, PROGRESS\n"
                "Call support: 0700000000")
    
    else:
        return "END Invalid option. Try again."

def handle_ussd_registration(phone_number: str, reg_data: list) -> str:
    """Handle USSD registration"""
    
    try:
        name, grade, language = reg_data
        
        # Check if user exists
        existing_user = User.query.filter_by(phone_number=phone_number).first()
        if existing_user:
            return "END Already registered! Use other options."
        
        # Create user
        user = User(
            username=f"ussd_user_{phone_number[-6:]}",
            phone_number=phone_number,
            grade_level=f"Grade {grade}",
            preferred_language='sw' if language.upper() == 'SW' else 'en'
        )
        
        db.session.add(user)
        db.session.commit()
        
        return f"END Welcome {name}! Registered for Grade {grade}. Use menu to start learning!"
        
    except Exception as e:
        return "END Registration failed. Try again."

def handle_ussd_lesson(user: User) -> str:
    """Handle USSD lesson request"""
    
    lessons = Lesson.query.filter_by(grade_level=user.grade_level).limit(1).all()
    
    if not lessons:
        return "END No lessons available for your grade."
    
    lesson = lessons[0]
    content = lesson.content_sw if user.preferred_language == 'sw' and lesson.content_sw else lesson.content
    
    # Truncate for USSD display
    short_content = content[:150] + "..." if len(content) > 150 else content
    
    # Create progress
    progress = Progress.query.filter_by(user_id=user.id, lesson_id=lesson.id).first()
    if not progress:
        progress = Progress(user_id=user.id, lesson_id=lesson.id, status='started')
        db.session.add(progress)
        db.session.commit()
    
    return f"END {lesson.title}\n\n{short_content}\n\nUse option 3 for quiz!"

def handle_ussd_quiz(user: User) -> str:
    """Handle USSD quiz request"""
    
    # Get current lesson
    progress = Progress.query.filter_by(user_id=user.id, status='started').first()
    
    if not progress:
        return "END Start a lesson first (Option 2)"
    
    quiz = progress.lesson.quizzes.first()
    
    if not quiz:
        return "END No quiz for current lesson"
    
    question = quiz.question_sw if user.preferred_language == 'sw' and quiz.question_sw else quiz.question
    options = "\n".join([f"{i+1}. {opt}" for i, opt in enumerate(quiz.options)])
    
    return f"CON {question}\n\n{options}\n\nEnter your answer (1-{len(quiz.options)}):"

def handle_ussd_quiz_answer(user: User, answer: str) -> str:
    """Handle USSD quiz answer"""
    
    try:
        answer_num = int(answer)
        progress = Progress.query.filter_by(user_id=user.id, status='started').first()
        
        if not progress:
            return "END No active quiz"
        
        quiz = progress.lesson.quizzes.first()
        
        if not quiz or answer_num < 1 or answer_num > len(quiz.options):
            return "END Invalid answer"
        
        user_answer = quiz.options[answer_num - 1]
        is_correct = user_answer == quiz.correct_answer
        
        # Update progress
        progress.attempts += 1
        progress.score = 100 if is_correct else 0
        progress.status = 'completed' if is_correct else 'started'
        
        db.session.commit()
        
        if is_correct:
            return f"END Correct! Answer: {quiz.correct_answer}\n\nGreat job! Try another lesson."
        else:
            return f"END Wrong. Correct: {quiz.correct_answer}\n\nTry again!"
            
    except ValueError:
        return "END Please enter a valid number"

def handle_ussd_progress(user: User) -> str:
    """Handle USSD progress request"""
    
    progress_records = Progress.query.filter_by(user_id=user.id).all()
    
    if not progress_records:
        return "END No progress yet. Start with lessons!"
    
    completed = len([p for p in progress_records if p.status == 'completed'])
    avg_score = sum(p.score for p in progress_records if p.score) / len(progress_records)
    
    return f"END Your Progress:\nCompleted: {completed} lessons\nAverage Score: {avg_score:.1f}%\n\nKeep learning!"

def clean_phone_number(phone_number: str) -> str:
    """Clean and format phone number"""
    # Remove all non-digits
    digits_only = re.sub(r'\D', '', phone_number)
    
    # Handle Kenyan numbers (start with 254 or 0)
    if digits_only.startswith('254'):
        return '+' + digits_only
    elif digits_only.startswith('0') and len(digits_only) == 10:
        return '+254' + digits_only[1:]
    elif len(digits_only) == 9:
        return '+254' + digits_only
    else:
        return phone_number  # Return as-is if can't parse
