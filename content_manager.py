import json
import os
from models import Lesson, Quiz, CBCStrand
from app import db

def initialize_sample_content():
    """Initialize sample CBC content if database is empty"""
    
    # Check if content already exists
    if Lesson.query.count() > 0:
        return
    
    # Create CBC strands
    cbc_strands = [
        {
            'name': 'Communication and Collaboration',
            'name_sw': 'Mawasiliano na Ushirikiano',
            'description': 'Developing effective communication skills in multiple languages',
            'description_sw': 'Kuendeleza ujuzi wa mawasiliano kwa lugha mbalimbali'
        },
        {
            'name': 'Critical Thinking and Problem Solving',
            'name_sw': 'Kufikiri kwa Makini na Kutatua Matatizo',
            'description': 'Building analytical and problem-solving capabilities',
            'description_sw': 'Kujenga uwezo wa uchambuzi na kutatua matatizo'
        },
        {
            'name': 'Creativity and Imagination',
            'name_sw': 'Ubunifu na Mawazo',
            'description': 'Fostering creative thinking and innovative solutions',
            'description_sw': 'Kukuza mawazo ya kibunifu na suluhisho za ubunifu'
        },
        {
            'name': 'Citizenship',
            'name_sw': 'Uraia',
            'description': 'Understanding rights, responsibilities and civic duties',
            'description_sw': 'Kuelewa haki, majukumu na wajibu wa kiraia'
        },
        {
            'name': 'Digital Literacy',
            'name_sw': 'Ujuzi wa Kidijitali',
            'description': 'Developing competency in digital technologies',
            'description_sw': 'Kuendeleza ujuzi wa teknolojia za kidijitali'
        },
        {
            'name': 'Learning to Learn',
            'name_sw': 'Kujifunza Jinsi ya Kujifunza',
            'description': 'Developing self-directed learning skills',
            'description_sw': 'Kuendeleza ujuzi wa kujifunza kwa kujitegemea'
        },
        {
            'name': 'Self Efficacy',
            'name_sw': 'Kujiamini',
            'description': 'Building confidence and self-belief',
            'description_sw': 'Kujenga imani na kujiamini'
        }
    ]
    
    for strand_data in cbc_strands:
        strand = CBCStrand(**strand_data)
        db.session.add(strand)
    
    # Create sample lessons
    sample_lessons = [
        {
            'title': 'The Story of Wanjiku the Brave',
            'title_sw': 'Hadithi ya Wanjiku Jasiri',
            'content': '''Once upon a time in a village near Mount Kenya, there lived a young girl named Wanjiku. She was known for her kindness and courage. 

One day, the village well dried up, and everyone was worried about finding water. While the adults were discussing what to do, Wanjiku noticed that ants were always going to a certain spot behind the big baobab tree.

"Maybe they know where water is," she thought. Wanjiku followed the ants and discovered a small spring hidden behind some rocks. She ran back to tell the villagers.

The villagers were amazed! Because of Wanjiku's curiosity and observation skills, the whole village had water again. From that day, everyone remembered that even young people can solve big problems when they think carefully and observe the world around them.

Learning Point: Good observation and thinking can help us solve problems in our community.''',
            'content_sw': '''Hapo zamani katika kijiji karibu na Mlima Kenya, aliishi msichana mdogo aitaye Wanjiku. Alijulikana kwa wema wake na ujasiri.

Siku moja, kisima cha kijiji kikakauka, na kila mtu alihofia kupata maji. Wakati wazee walikuwa wakijadili la kufanya, Wanjiku alifahamu kwamba sisimizi walisonga mahali fulani nyuma ya mti mkubwa wa mbuyu.

"Pengine wanajua mahali maji yapo," akawaza. Wanjiku akawafuata sisimizi na akagundua chemchemi ndogo iliyofichwa nyuma ya miamba. Akakimbia kurudi kuwaambia wenyeji.

Wenyeji wakashangaa! Kwa sababu ya udadisi wa Wanjiku na ujuzi wa kufuatilia, kijiji chote kikapata maji tena. Tangu siku hiyo, kila mtu akakumbuka kwamba hata vijana wanaweza kutatua matatizo makubwa wanapofikiria vizuri na kuangalia ulimwengu unaowazunguka.

Funzo: Kuangalia vizuri na kufikiria kunaweza kutusaidia kutatua matatizo katika jamii yetu.''',
            'cbc_strand': 'Critical Thinking and Problem Solving',
            'grade_level': 'Grade 4',
            'lesson_type': 'story',
            'difficulty_level': 2,
            'estimated_duration': 15
        },
        {
            'title': 'Understanding Our Digital World',
            'title_sw': 'Kuelewa Ulimwengu wetu wa Kidijitali',
            'content': '''Today, we use many digital tools like phones, computers, and tablets. These tools help us learn, communicate, and solve problems.

Digital tools are like special helpers that can:
- Help us find information quickly
- Let us talk to people far away
- Store our photos and memories
- Help us learn new things through games and videos

But just like any tool, we need to use them safely and wisely. We should:
- Ask permission before using digital devices
- Never share personal information with strangers online
- Take breaks from screens to play outside
- Use technology to help others and learn

Think about how you use digital tools at home and school. What are your favorite educational apps or websites?

Remember: Technology is a powerful tool that can help us learn and grow when used properly.''',
            'content_sw': '''Leo, tunatumia vifaa vingi vya kidijitali kama simu, kompyuta, na kibao. Vifaa hivi vinatusaidia kujifunza, kuwasiliana, na kutatua matatizo.

Vifaa vya kidijitali ni kama wasaidizi maalum ambao wanaweza:
- Kutusaidia kupata habari haraka
- Kuturuhusu kuzungumza na watu walio mbali
- Kuhifadhi picha na kumbukumbu zetu
- Kutusaidia kujifunza mambo mapya kupitia michezo na video

Lakini kama kifaa chochote, tunahitaji kuvitumia kwa usalama na busara. Tunapaswa:
- Kuomba ruhusa kabla ya kutumia vifaa vya kidijitali
- Kamwe tusishiriki habari za kibinafsi na wageni mtandaoni
- Kupumzika kutoka kwa skrini ili kucheza nje
- Kutumia teknolojia kusaidia wengine na kujifunza

Fikiri jinsi unavyotumia vifaa vya kidijitali nyumbani na shuleni. Ni programu au tovuti gani za kielimu unazipenda zaidi?

Kumbuka: Teknolojia ni kifaa chenye nguvu ambacho kinaweza kutusaidia kujifunza na kukua kikiwa kinatumika vizuri.''',
            'cbc_strand': 'Digital Literacy',
            'grade_level': 'Grade 5',
            'lesson_type': 'story',
            'difficulty_level': 3,
            'estimated_duration': 20
        },
        {
            'title': 'Working Together in Our Community',
            'title_sw': 'Kufanya Kazi Pamoja katika Jamii Yetu',
            'content': '''A community is like a big family where everyone helps each other. In Kenya, we have a beautiful tradition called "Harambee" which means "pulling together."

When people work together, amazing things happen:
- Building schools and hospitals
- Cleaning our environment
- Helping families in need
- Celebrating our cultures and traditions

Everyone in a community has something special to offer:
- Children can help keep their school clean
- Young people can teach others new skills
- Adults can share their knowledge and experience
- Elders can guide us with their wisdom

Good communication helps us work together better. We should:
- Listen carefully to others
- Share our ideas respectfully
- Ask questions when we don't understand
- Say "thank you" and "please"

Think about your community. How can you help make it better? What talents do you have that you can share with others?

Remember: When we work together, we can achieve more than when we work alone.''',
            'content_sw': '''Jamii ni kama familia kubwa ambapo kila mtu anasaidiana. Huko Kenya, tuna utamaduni mzuri unaoitwa "Harambee" ambao unamaanisha "kuvuta pamoja."

Wakati watu wanafanya kazi pamoja, mambo ya ajabu hutokea:
- Kujenga shule na hospitali
- Kusafisha mazingira yetu
- Kusaidia familia zinazohitaji msaada
- Kusherehekea utamaduni na desturi zetu

Kila mtu katika jamii ana kitu cha kipekee cha kutoa:
- Watoto wanaweza kusaidia kuweka shule yao safi
- Vijana wanaweza kuwafundisha wengine ujuzi mpya
- Wazee wanaweza kushiriki maarifa na uzoefu wao
- Wazee wakongwe wanaweza kutuongoza kwa hekima yao

Mawasiliano mazuri yanatusaidia kufanya kazi pamoja vizuri zaidi. Tunapaswa:
- Kusikiliza wengine kwa makini
- Kushiriki mawazo yetu kwa heshima
- Kuuliza maswali tunapokosa kuelewa
- Kusema "asante" na "tafadhali"

Fikiria kuhusu jamii yako. Unawezaje kusaidia kuifanya iwe bora zaidi? Ni vipaji gani unao ambavyo unaweza kushiriki na wengine?

Kumbuka: Tunapofanya kazi pamoja, tunaweza kufikia zaidi kuliko tunapofanya kazi peke yetu.''',
            'cbc_strand': 'Communication and Collaboration',
            'grade_level': 'Grade 3',
            'lesson_type': 'story',
            'difficulty_level': 2,
            'estimated_duration': 15
        }
    ]
    
    for lesson_data in sample_lessons:
        lesson = Lesson(**lesson_data)
        db.session.add(lesson)
        db.session.flush()  # Get the lesson ID
        
        # Add sample quizzes for each lesson
        if lesson.cbc_strand == 'Critical Thinking and Problem Solving':
            quiz_data = [
                {
                    'lesson_id': lesson.id,
                    'question': 'What did Wanjiku follow to find the water source?',
                    'question_sw': 'Wanjiku alifuata nini kupata chanzo cha maji?',
                    'options': ['Birds', 'Ants', 'Footprints', 'Sounds'],
                    'options_sw': ['Ndege', 'Sisimizi', 'Alama za miguu', 'Sauti'],
                    'correct_answer': 'Ants',
                    'explanation': 'Wanjiku observed that ants were going to a specific spot, which led her to discover the hidden spring.',
                    'explanation_sw': 'Wanjiku alibaini kwamba sisimizi walikuwa wakielekea mahali fulani, na hii ikamongoza kugundua chemchemi iliyofichwa.'
                },
                {
                    'lesson_id': lesson.id,
                    'question': 'What lesson can we learn from Wanjiku\'s story?',
                    'question_sw': 'Ni funzo gani tunaweza kujifunza kutoka hadithi ya Wanjiku?',
                    'options': ['Only adults can solve problems', 'Observation helps solve problems', 'Water is always scarce', 'Ants are dangerous'],
                    'options_sw': ['Wazee pekee ndio wanaweza kutatua matatizo', 'Kuangalia kunasaidia kutatua matatizo', 'Maji daima ni ya kupungua', 'Sisimizi ni hatari'],
                    'correct_answer': 'Observation helps solve problems',
                    'explanation': 'The story shows that careful observation and thinking can lead to solutions, even for young people.',
                    'explanation_sw': 'Hadithi inaonyesha kwamba kuangalia kwa makini na kufikiria kunaweza kusababisha suluhisho, hata kwa vijana.'
                }
            ]
        elif lesson.cbc_strand == 'Digital Literacy':
            quiz_data = [
                {
                    'lesson_id': lesson.id,
                    'question': 'Which of these is a safe practice when using digital devices?',
                    'question_sw': 'Ni ipi kati ya hizi ni tabia salama wakati wa kutumia vifaa vya kidijitali?',
                    'options': ['Sharing passwords with friends', 'Asking permission before use', 'Using devices all day', 'Talking to strangers online'],
                    'options_sw': ['Kushiriki nywila na marafiki', 'Kuomba ruhusa kabla ya kutumia', 'Kutumia vifaa siku nzima', 'Kuzungumza na wageni mtandaoni'],
                    'correct_answer': 'Asking permission before use',
                    'explanation': 'We should always ask permission before using digital devices and use them responsibly.',
                    'explanation_sw': 'Tunapaswa kuomba ruhusa daima kabla ya kutumia vifaa vya kidijitali na kuvitumia kwa uwajibikaji.'
                }
            ]
        else:  # Communication and Collaboration
            quiz_data = [
                {
                    'lesson_id': lesson.id,
                    'question': 'What does "Harambee" mean?',
                    'question_sw': '"Harambee" ina maana gani?',
                    'options': ['Working alone', 'Pulling together', 'Being quiet', 'Going home'],
                    'options_sw': ['Kufanya kazi peke yako', 'Kuvuta pamoja', 'Kuwa kimya', 'Kwenda nyumbani'],
                    'correct_answer': 'Pulling together',
                    'explanation': 'Harambee is a Kenyan tradition that means working together as a community to achieve common goals.',
                    'explanation_sw': 'Harambee ni utamaduni wa Kikenya ambao unamaanisha kufanya kazi pamoja kama jamii kufikia malengo ya pamoja.'
                }
            ]
        
        for quiz_item in quiz_data:
            quiz = Quiz(**quiz_item)
            db.session.add(quiz)
    
    db.session.commit()
    print("Sample CBC content initialized successfully!")

def get_lessons_by_grade(grade_level: str):
    """Get lessons filtered by grade level"""
    return Lesson.query.filter_by(grade_level=grade_level).all()

def get_quiz_by_lesson(lesson_id: int):
    """Get quiz questions for a specific lesson"""
    return Quiz.query.filter_by(lesson_id=lesson_id).all()

def get_lessons_by_strand(cbc_strand: str):
    """Get lessons filtered by CBC strand"""
    return Lesson.query.filter_by(cbc_strand=cbc_strand).all()

def get_adaptive_content(user_id: int, difficulty_preference: int = None):
    """Get adaptive content based on user progress"""
    from models import User, Progress
    
    user = User.query.get(user_id)
    if not user:
        return []
    
    # Get user's completed lessons
    completed_lessons = db.session.query(Progress.lesson_id)\
        .filter_by(user_id=user_id, status='completed').all()
    completed_ids = [l[0] for l in completed_lessons]
    
    # Get lessons user hasn't completed yet
    available_lessons = Lesson.query\
        .filter_by(grade_level=user.grade_level)\
        .filter(~Lesson.id.in_(completed_ids))\
        .order_by(Lesson.difficulty_level).all()
    
    return available_lessons

def search_lessons(query: str, grade_level: str = None):
    """Search lessons by title or content"""
    search_filter = Lesson.title.contains(query) | Lesson.content.contains(query)
    
    if grade_level:
        search_filter = search_filter & (Lesson.grade_level == grade_level)
    
    return Lesson.query.filter(search_filter).all()

def get_lesson_statistics():
    """Get statistics about lessons and user engagement"""
    stats = {
        'total_lessons': Lesson.query.count(),
        'total_quizzes': Quiz.query.count(),
        'lessons_by_grade': db.session.query(Lesson.grade_level, db.func.count(Lesson.id))
                           .group_by(Lesson.grade_level).all(),
        'lessons_by_strand': db.session.query(Lesson.cbc_strand, db.func.count(Lesson.id))
                            .group_by(Lesson.cbc_strand).all()
    }
    return stats
