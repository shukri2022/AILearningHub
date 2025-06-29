import os
import json
from openai import OpenAI
from cbc_knowledge_base import get_relevant_context, search_knowledge_base

# the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
# do not change this unless explicitly requested by the user

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "your-openai-api-key")
openai = OpenAI(api_key=OPENAI_API_KEY)

def get_ai_feedback(lesson_title, score, answers, quiz_questions, user_language='en'):
    """Generate personalized AI feedback for student performance"""
    
    # Prepare context about the student's answers
    answer_context = []
    for question in quiz_questions:
        user_answer = answers.get(f'question_{question.id}', 'No answer')
        is_correct = user_answer == question.correct_answer
        answer_context.append({
            'question': question.question,
            'user_answer': user_answer,
            'correct_answer': question.correct_answer,
            'is_correct': is_correct
        })
    
    # Create system prompt for the AI tutor
    system_prompt = """You are Mwalimu AI, a friendly and encouraging AI tutor for Kenyan children aged 6-12 learning the Competency-Based Curriculum (CBC). Your responses should be:

1. Age-appropriate and encouraging
2. Bilingual (mix English and simple Kiswahili as appropriate)
3. Focused on building confidence and understanding
4. Culturally relevant to Kenyan context
5. Constructive and actionable
6. Never harsh or discouraging
7. Maximum 150 words

Use common Kiswahili greetings and encouragement like "Hongera!" (congratulations), "Vizuri sana!" (very good), "Pole" (sorry/sympathy), "Endelea hivyo!" (keep it up).

Provide specific tips for improvement and celebrate what they did well."""

    if user_language == 'sw':
        system_prompt += "\n\nRespond primarily in Kiswahili with some English terms where helpful for learning."
    
    # Create user prompt with performance details
    user_prompt = f"""
Lesson: {lesson_title}
Student Score: {score:.1f}%
Total Questions: {len(quiz_questions)}

Answer Details:
{json.dumps(answer_context, indent=2)}

Please provide encouraging feedback that:
1. Celebrates what they did well
2. Gently explains any mistakes
3. Gives specific tips for improvement
4. Motivates them to continue learning
"""

    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        # Fallback response if OpenAI fails
        if user_language == 'sw':
            if score >= 90:
                return "Hongera sana! Umefanya vizuri kabisa. Endelea hivi!"
            elif score >= 70:
                return "Vizuri! Umefanya kazi nzuri. Jaribu kusoma zaidi kidogo."
            else:
                return "Pole, lakini usiogope! Jaribu tena na utafanya vizuri zaidi."
        else:
            if score >= 90:
                return "Excellent work! You're doing amazingly well. Keep it up!"
            elif score >= 70:
                return "Good job! You're on the right track. Keep practicing!"
            else:
                return "Don't worry, learning takes time. Try again and you'll do better!"

def get_lesson_explanation(lesson_title, lesson_content, student_question, user_language='en'):
    """Provide AI explanation for specific lesson topics"""
    
    system_prompt = """You are Mwalimu AI, a patient AI tutor helping Kenyan children understand their CBC lessons. 

Guidelines:
1. Explain concepts simply for ages 6-12
2. Use examples from Kenyan daily life and culture
3. Mix English and simple Kiswahili naturally
4. Break down complex ideas into simple steps
5. Ask follow-up questions to check understanding
6. Keep responses under 100 words
7. Be encouraging and supportive

Use familiar Kenyan contexts like matatu, ugali, shamba, duka, etc. when giving examples."""

    if user_language == 'sw':
        system_prompt += "\n\nRespond primarily in Kiswahili with English terms where helpful."
    
    user_prompt = f"""
Lesson: {lesson_title}
Lesson Content Summary: {lesson_content[:500]}...

Student Question: {student_question}

Please explain this clearly with simple examples that a Kenyan child would understand.
"""

    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        # Provide intelligent fallback responses based on the question
        question_lower = student_question.lower()
        
        # Handle common question patterns
        if any(word in question_lower for word in ['name', 'jina', 'called', 'who']):
            if 'wanjiku' in lesson_content.lower():
                return "Good question! The girl's name is **Wanjiku**. She was a brave and kind girl who lived near Mount Kenya. Wanjiku means 'of the people' in Kikuyu language."
        
        elif any(word in question_lower for word in ['why', 'kwa', 'because', 'reason']):
            return "That's a thoughtful question! In this story, things happen for important reasons. Think about what the characters wanted and what problems they needed to solve."
        
        elif any(word in question_lower for word in ['what', 'ni', 'happens', 'happened']):
            return "Great question! Let me help you understand what happened in the story. Look for the main events and how the characters solved their problems."
        
        elif any(word in question_lower for word in ['where', 'wapi', 'place']):
            if 'mount kenya' in lesson_content.lower():
                return "The story takes place in a village near Mount Kenya. This is a real mountain in Kenya where many communities live!"
        
        # Default fallback response
        if user_language == 'sw':
            return "Swali zuri! Nimejaribu kukusaidia lakini nina tatizo kidogo sasa. Uliza mwalimu wako au jaribu tena baadaye. Hongera kwa kuuliza!"
        else:
            return "Great question! I'm having some trouble right now, but I'd love to help you learn. Please ask your teacher or try again later. Keep asking questions - that's how we learn!"
    except Exception as e:
        # Fallback response
        if user_language == 'sw':
            return "Samahani, nina shida kusaidia sasa hivi. Jaribu kuuliza swali tena au uombe msaada wa mwalimu."
        else:
            return "Sorry, I'm having trouble right now. Please try asking again or seek help from your teacher."

def generate_adaptive_lesson(user_progress, cbc_strand, grade_level, user_language='en'):
    """Generate adaptive lesson content based on user progress"""
    
    system_prompt = f"""You are an expert CBC curriculum designer creating adaptive micro-lessons for Kenyan Grade {grade_level} students.

Create a short lesson (max 200 words) for the {cbc_strand} strand that:
1. Matches Grade {grade_level} CBC requirements
2. Uses storytelling approach suitable for 6-12 year olds
3. Includes Kenyan cultural context and examples
4. Has clear learning objectives
5. Ends with 2-3 simple practice questions

Format as JSON with: title, content, learning_objectives, practice_questions"""

    if user_language == 'sw':
        system_prompt += "\n\nCreate content primarily in Kiswahili."
    
    user_prompt = f"""
CBC Strand: {cbc_strand}
Grade Level: {grade_level}
User Progress Context: {user_progress}

Generate an engaging micro-lesson that builds on previous learning.
"""

    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=400,
            temperature=0.8
        )
        
        return json.loads(response.choices[0].message.content)
        
    except Exception as e:
        # Return basic lesson structure if AI fails
        return {
            "title": f"Learning {cbc_strand}" if user_language == 'en' else f"Kujifunza {cbc_strand}",
            "content": "Let's explore this topic together!" if user_language == 'en' else "Haya tujifunze pamoja!",
            "learning_objectives": ["Understand basic concepts"],
            "practice_questions": ["What did you learn today?"]
        }

def extract_grade_from_context(content: str) -> int:
    """Extract grade level from lesson content or return default"""
    import re
    
    # Look for grade patterns in content
    grade_patterns = [
        r'grade\s+(\d+)',
        r'darasa\s+la\s+(\d+)',
        r'class\s+(\d+)'
    ]
    
    for pattern in grade_patterns:
        match = re.search(pattern, content.lower())
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                continue
    
    return 4  # Default to grade 4

def get_cbc_fallback_response(student_question: str, lesson_title: str, user_language: str = 'en') -> str:
    """Get CBC-specific fallback response from knowledge base"""
    try:
        # Search knowledge base for relevant answers
        relevant_entries = search_knowledge_base(student_question, limit=2)
        
        if relevant_entries:
            if user_language == 'sw':
                response = f"Swali zuri kuhusu {lesson_title}! Kutoka kwa masomo ya CBC:\n\n"
            else:
                response = f"Great question about {lesson_title}! From CBC curriculum:\n\n"
            
            for entry in relevant_entries:
                response += f"• {entry['answer']}\n"
            
            if user_language == 'sw':
                response += "\nJe, una swali lingine kuhusu somo hili?"
            else:
                response += "\nDo you have any other questions about this lesson?"
            
            return response
            
    except Exception as e:
        print(f"Error getting CBC fallback: {e}")
    
    return None
