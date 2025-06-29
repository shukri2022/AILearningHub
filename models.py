from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    phone_number = db.Column(db.String(20), unique=True, nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    password_hash = db.Column(db.String(256))
    age = db.Column(db.Integer)
    grade_level = db.Column(db.String(20))
    preferred_language = db.Column(db.String(10), default='en')  # 'en' or 'sw' for Kiswahili
    is_parent = db.Column(db.Boolean, default=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    children = db.relationship('User', backref=db.backref('parent', remote_side=[id]))
    progress_records = db.relationship('Progress', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    title_sw = db.Column(db.String(200))  # Kiswahili title
    content = db.Column(db.Text, nullable=False)
    content_sw = db.Column(db.Text)  # Kiswahili content
    cbc_strand = db.Column(db.String(100), nullable=False)  # CBC competency strand
    grade_level = db.Column(db.String(20), nullable=False)
    lesson_type = db.Column(db.String(50), default='story')  # story, drill, assessment
    difficulty_level = db.Column(db.Integer, default=1)  # 1-5
    estimated_duration = db.Column(db.Integer, default=10)  # minutes
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    quizzes = db.relationship('Quiz', backref='lesson', lazy='dynamic')

class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lesson.id'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    question_sw = db.Column(db.Text)  # Kiswahili question
    options = db.Column(db.JSON)  # Array of options
    options_sw = db.Column(db.JSON)  # Kiswahili options
    correct_answer = db.Column(db.String(200), nullable=False)
    explanation = db.Column(db.Text)
    explanation_sw = db.Column(db.Text)  # Kiswahili explanation
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lesson.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=True)
    status = db.Column(db.String(50), default='started')  # started, completed, mastered
    score = db.Column(db.Float, default=0.0)
    attempts = db.Column(db.Integer, default=0)
    time_spent = db.Column(db.Integer, default=0)  # minutes
    ai_feedback = db.Column(db.Text)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    lesson = db.relationship('Lesson', backref='progress_records')
    quiz = db.relationship('Quiz', backref='progress_records')

class CBCStrand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    name_sw = db.Column(db.String(100))
    description = db.Column(db.Text)
    description_sw = db.Column(db.Text)
    
class SMSLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    phone_number = db.Column(db.String(20), nullable=False)
    message_type = db.Column(db.String(50))  # incoming, outgoing, ussd
    content = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text)
    session_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class CBCBook(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, unique=True, nullable=False)  # Original ID from dataset
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    grade = db.Column(db.Integer, nullable=False)
    author = db.Column(db.String(200), nullable=False)
    publisher = db.Column(db.String(200), nullable=False)  # Extracted from author field
    link = db.Column(db.String(500), nullable=False)
    approved_by = db.Column(db.String(50), default='KICD')
    edition = db.Column(db.String(20), nullable=False)
    thumbnail = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<CBCBook {self.title} - Grade {self.grade}>'

class CBCKnowledgeBase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100), nullable=False)
    grade = db.Column(db.Integer, nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<CBCKnowledgeBase {self.subject} Grade {self.grade}>'
