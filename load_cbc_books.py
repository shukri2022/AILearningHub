#!/usr/bin/env python3
"""
CBC Books Data Loader
Loads authentic CBC curriculum books from JSON data into the database
"""
import json
from app import app, db
from models import CBCBook

def load_cbc_books_from_json(json_file_path):
    """Load CBC books data from JSON file into database"""
    
    with app.app_context():
        # Clear existing CBC books
        CBCBook.query.delete()
        db.session.commit()
        
        # Load JSON data
        with open(json_file_path, 'r', encoding='utf-8') as file:
            books_data = json.load(file)
        
        books_added = 0
        
        for book_data in books_data:
            # Extract publisher from author field (usually ends with "Publishers")
            author_parts = book_data['author'].split()
            if 'Publishers' in book_data['author']:
                publisher = book_data['author']
                author = "KICD Approved Author"  # Standard for curriculum books
            else:
                publisher = book_data['author']
                author = book_data['author']
            
            # Create CBC book entry
            cbc_book = CBCBook(
                book_id=book_data['id'],
                title=book_data['title'],
                subject=book_data['subject'],
                grade=book_data['grade'],
                author=author,
                publisher=publisher,
                link=book_data['link'],
                approved_by=book_data.get('approved_by', 'KICD'),
                edition=book_data['edition'],
                thumbnail=book_data.get('thumbnail', '')
            )
            
            db.session.add(cbc_book)
            books_added += 1
        
        # Commit all changes
        db.session.commit()
        
        print(f"✅ Successfully loaded {books_added} CBC books into database")
        
        # Print summary by grade and subject
        print("\n📚 CBC Books Summary:")
        for grade in range(1, 10):
            books_count = CBCBook.query.filter_by(grade=grade).count()
            if books_count > 0:
                subjects = db.session.query(CBCBook.subject).filter_by(grade=grade).distinct().all()
                subject_list = [s[0] for s in subjects]
                print(f"Grade {grade}: {books_count} books ({', '.join(subject_list)})")

def get_books_by_grade(grade_level):
    """Get all CBC books for a specific grade"""
    return CBCBook.query.filter_by(grade=grade_level).all()

def get_books_by_subject(subject_name):
    """Get all CBC books for a specific subject"""
    return CBCBook.query.filter_by(subject=subject_name).all()

def get_books_for_student(grade_level, subject=None):
    """Get appropriate CBC books for a student based on their grade"""
    query = CBCBook.query.filter_by(grade=grade_level)
    
    if subject:
        query = query.filter_by(subject=subject)
    
    return query.order_by(CBCBook.subject, CBCBook.title).all()

if __name__ == "__main__":
    # Load the CBC books data
    json_file = "attached_assets/cbc_books_kenya (1)_1751224828622.json"
    load_cbc_books_from_json(json_file)