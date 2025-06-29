"""
CBC Knowledge Base Integration
Loads and manages authentic CBC curriculum Q&A data for Mwalimu AI
"""

import json
import os
from typing import List, Dict, Optional
from app import db
from models import CBCKnowledgeBase

def load_cbc_knowledge_base():
    """Load CBC knowledge base from JSON file into database"""
    json_file_path = "attached_assets/cbc_mwalimu_ai_knowledge_base_1751227167591.json"
    
    if not os.path.exists(json_file_path):
        print(f"Knowledge base file not found: {json_file_path}")
        return False
    
    try:
        with open(json_file_path, 'r', encoding='utf-8') as file:
            knowledge_data = json.load(file)
        
        # Clear existing knowledge base
        CBCKnowledgeBase.query.delete()
        db.session.commit()
        
        # Load new data
        for item in knowledge_data:
            knowledge_entry = CBCKnowledgeBase(
                subject=item.get('subject', ''),
                grade=item.get('grade', 4),
                question=item.get('question', ''),
                answer=item.get('answer', ''),
                source=item.get('source', '')
            )
            db.session.add(knowledge_entry)
        
        db.session.commit()
        print(f"Successfully loaded {len(knowledge_data)} knowledge base entries")
        return True
        
    except Exception as e:
        print(f"Error loading CBC knowledge base: {e}")
        db.session.rollback()
        return False

def search_knowledge_base(query: str, subject: str = None, grade: int = None, limit: int = 5) -> List[Dict]:
    """Search CBC knowledge base for relevant answers"""
    try:
        # Build query
        knowledge_query = CBCKnowledgeBase.query
        
        if subject:
            knowledge_query = knowledge_query.filter(CBCKnowledgeBase.subject.ilike(f'%{subject}%'))
        
        if grade:
            knowledge_query = knowledge_query.filter(CBCKnowledgeBase.grade == grade)
        
        # Search in questions and answers
        if query:
            search_filter = db.or_(
                CBCKnowledgeBase.question.ilike(f'%{query}%'),
                CBCKnowledgeBase.answer.ilike(f'%{query}%')
            )
            knowledge_query = knowledge_query.filter(search_filter)
        
        results = knowledge_query.limit(limit).all()
        
        return [
            {
                'subject': result.subject,
                'grade': result.grade,
                'question': result.question,
                'answer': result.answer,
                'source': result.source
            }
            for result in results
        ]
        
    except Exception as e:
        print(f"Error searching knowledge base: {e}")
        return []

def get_relevant_context(student_question: str, lesson_content: str, grade_level: str = None) -> str:
    """Get relevant CBC context for AI tutor responses"""
    try:
        # Extract key terms from question and lesson
        search_terms = extract_key_terms(student_question + " " + lesson_content)
        
        # Search knowledge base
        relevant_entries = []
        for term in search_terms[:3]:  # Limit to top 3 terms
            results = search_knowledge_base(term, grade=grade_level, limit=2)
            relevant_entries.extend(results)
        
        # Remove duplicates
        seen = set()
        unique_entries = []
        for entry in relevant_entries:
            entry_key = (entry['question'], entry['answer'])
            if entry_key not in seen:
                seen.add(entry_key)
                unique_entries.append(entry)
        
        # Format context
        if unique_entries:
            context = "CBC Curriculum Context:\n"
            for entry in unique_entries[:3]:  # Limit to 3 most relevant
                context += f"- {entry['subject']} Grade {entry['grade']}: {entry['answer']}\n"
            return context
        
        return ""
        
    except Exception as e:
        print(f"Error getting relevant context: {e}")
        return ""

def extract_key_terms(text: str) -> List[str]:
    """Extract key educational terms from text"""
    # Simple keyword extraction
    import re
    
    # Common educational keywords
    educational_terms = [
        'mathematics', 'math', 'addition', 'subtraction', 'multiplication', 'division',
        'english', 'verb', 'noun', 'plural', 'singular', 'grammar',
        'science', 'matter', 'solid', 'liquid', 'gas', 'plant', 'animal', 'roots',
        'social studies', 'community', 'citizen', 'responsibility', 'government',
        'kiswahili', 'wingi', 'umoja', 'neno', 'sentensi',
        'agriculture', 'crops', 'farming', 'plants',
        'creative arts', 'colors', 'primary', 'secondary',
        'home science', 'hygiene', 'health', 'nutrition',
        'cre', 'christian', 'jesus', 'bible', 'forgiveness'
    ]
    
    # Find terms in text
    text_lower = text.lower()
    found_terms = []
    
    for term in educational_terms:
        if term in text_lower:
            found_terms.append(term)
    
    # Also extract words that might be subjects or concepts
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text)
    found_terms.extend([word.lower() for word in words[:5]])
    
    return list(set(found_terms))

def get_subject_specific_context(subject: str, grade: int) -> List[Dict]:
    """Get subject-specific knowledge for a grade level"""
    return search_knowledge_base("", subject=subject, grade=grade, limit=10)

def initialize_knowledge_base():
    """Initialize the CBC knowledge base on app startup"""
    try:
        # Check if knowledge base is empty
        count = CBCKnowledgeBase.query.count()
        if count == 0:
            print("Loading CBC knowledge base...")
            return load_cbc_knowledge_base()
        else:
            print(f"CBC knowledge base already loaded with {count} entries")
            return True
    except Exception as e:
        print(f"Error initializing knowledge base: {e}")
        return False