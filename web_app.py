"""
BTEC Sport Unit 1 Revision Web App
Flask-based web application with all features from the mobile app
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import sqlite3
import secrets
from functools import wraps
import anthropic

# Import database manager from original app (reuse the logic)
import sys
sys.path.append(os.path.dirname(__file__))

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', secrets.token_hex(32))
CORS(app)

# Configuration
app.config['DATABASE'] = 'btec_revision.db'
app.config['ANTHROPIC_API_KEY'] = os.getenv('ANTHROPIC_API_KEY')


class WebDatabaseManager:
    """Database manager adapted for web app with user sessions"""
    
    def __init__(self, db_path='btec_revision_web.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_db(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database schema with user support"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                session_id TEXT UNIQUE,
                created_at TEXT NOT NULL,
                last_active TEXT NOT NULL
            )
        ''')
        
        # Topics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                total_questions INTEGER DEFAULT 0
            )
        ''')
        
        # Questions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                question_type TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                options TEXT,
                explanation TEXT,
                difficulty TEXT DEFAULT 'medium',
                FOREIGN KEY (topic_id) REFERENCES topics(id)
            )
        ''')
        
        # User responses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic_id INTEGER NOT NULL,
                question_id INTEGER,
                is_correct INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                time_taken INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (topic_id) REFERENCES topics(id),
                FOREIGN KEY (question_id) REFERENCES questions(id)
            )
        ''')
        
        # Spaced repetition schedule per user
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS revision_schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic_id INTEGER NOT NULL,
                next_review_date TEXT NOT NULL,
                interval_days INTEGER DEFAULT 1,
                ease_factor REAL DEFAULT 2.5,
                repetition_count INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (topic_id) REFERENCES topics(id),
                UNIQUE(user_id, topic_id)
            )
        ''')
        
        # User mastery levels
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_mastery (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic_id INTEGER NOT NULL,
                mastery_level REAL DEFAULT 0.0,
                last_updated TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (topic_id) REFERENCES topics(id),
                UNIQUE(user_id, topic_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        self.initialize_default_topics()
    
    def initialize_default_topics(self):
        """Initialize BTEC Sport Unit 1 topics"""
        topics = [
            ("Skeletal System", "Body Systems", "Functions, structure, and adaptations of the skeletal system"),
            ("Muscular System", "Body Systems", "Types of muscles, functions, and muscle actions"),
            ("Cardiovascular System", "Body Systems", "Heart structure, blood vessels, and circulation"),
            ("Respiratory System", "Body Systems", "Breathing mechanics, gas exchange, and lung function"),
            ("Nervous System", "Body Systems", "Central and peripheral nervous systems, responses"),
            ("ATP-PC System", "Energy Systems", "Anaerobic alactic energy system"),
            ("Lactic Acid System", "Energy Systems", "Anaerobic lactic energy system"),
            ("Aerobic System", "Energy Systems", "Aerobic energy production and endurance"),
            ("Energy System Interaction", "Energy Systems", "How systems work together during exercise"),
            ("Cardiovascular Endurance", "Fitness Components", "Aerobic capacity and endurance"),
            ("Muscular Strength", "Fitness Components", "Maximum force production"),
            ("Muscular Endurance", "Fitness Components", "Sustained muscle contractions"),
            ("Flexibility", "Fitness Components", "Range of motion at joints"),
            ("Body Composition", "Fitness Components", "Fat mass vs lean mass"),
            ("Speed", "Fitness Components", "Rate of movement"),
            ("Power", "Fitness Components", "Strength × Speed"),
            ("Agility", "Fitness Components", "Changing direction quickly"),
            ("Balance", "Fitness Components", "Maintaining equilibrium"),
            ("Coordination", "Fitness Components", "Smooth, controlled movements"),
            ("Reaction Time", "Fitness Components", "Speed of response to stimulus"),
            ("Diet and Nutrition", "Lifestyle Factors", "Macronutrients, hydration, and dietary requirements"),
            ("Activity Levels", "Lifestyle Factors", "Impact of physical activity on health"),
            ("Work and Rest", "Lifestyle Factors", "Recovery, sleep, and stress management"),
            ("Substance Misuse", "Lifestyle Factors", "Effects of alcohol, smoking, and drugs"),
        ]
        
        conn = self.get_db()
        cursor = conn.cursor()
        
        for name, category, description in topics:
            try:
                cursor.execute('''
                    INSERT INTO topics (name, category, description)
                    VALUES (?, ?, ?)
                ''', (name, category, description))
            except sqlite3.IntegrityError:
                pass
        
        conn.commit()
        conn.close()
    
    def get_or_create_user(self, session_id: str) -> int:
        """Get or create user by session ID"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM users WHERE session_id = ?', (session_id,))
        row = cursor.fetchone()
        
        if row:
            # Update last active
            cursor.execute('''
                UPDATE users SET last_active = ? WHERE id = ?
            ''', (datetime.now().isoformat(), row['id']))
            conn.commit()
            user_id = row['id']
        else:
            # Create new user
            username = f"user_{secrets.token_hex(4)}"
            cursor.execute('''
                INSERT INTO users (username, session_id, created_at, last_active)
                VALUES (?, ?, ?, ?)
            ''', (username, session_id, datetime.now().isoformat(), datetime.now().isoformat()))
            conn.commit()
            user_id = cursor.lastrowid
        
        conn.close()
        return user_id
    
    def get_all_topics(self) -> List[Dict]:
        """Get all topics"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM topics ORDER BY category, name')
        topics = []
        
        for row in cursor.fetchall():
            topics.append({
                'id': row['id'],
                'name': row['name'],
                'category': row['category'],
                'description': row['description'],
                'total_questions': row['total_questions']
            })
        
        conn.close()
        return topics
    
    def get_user_stats(self, user_id: int) -> Dict:
        """Get user statistics"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as total FROM responses WHERE user_id = ?', (user_id,))
        total_answered = cursor.fetchone()['total']
        
        cursor.execute('SELECT COUNT(*) as correct FROM responses WHERE user_id = ? AND is_correct = 1', (user_id,))
        total_correct = cursor.fetchone()['correct']
        
        cursor.execute('SELECT COUNT(DISTINCT topic_id) as topics FROM responses WHERE user_id = ?', (user_id,))
        topics_started = cursor.fetchone()['topics']
        
        cursor.execute('SELECT AVG(mastery_level) as avg FROM user_mastery WHERE user_id = ? AND mastery_level > 0', (user_id,))
        result = cursor.fetchone()
        avg_mastery = result['avg'] if result['avg'] else 0
        
        # Calculate streak
        cursor.execute('''
            SELECT DATE(timestamp) as date
            FROM responses
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT 30
        ''', (user_id,))
        
        dates = [row['date'] for row in cursor.fetchall()]
        streak = 0
        if dates:
            current_date = datetime.now().date()
            for i, date_str in enumerate(dates):
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
                if date == current_date - timedelta(days=i):
                    streak += 1
                else:
                    break
        
        conn.close()
        
        return {
            'total_answered': total_answered,
            'total_correct': total_correct,
            'accuracy': (total_correct / total_answered * 100) if total_answered > 0 else 0,
            'topics_started': topics_started,
            'avg_mastery': avg_mastery,
            'current_streak': streak
        }
    
    def get_user_topic_stats(self, user_id: int, topic_id: int) -> Dict:
        """Get user stats for specific topic"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as attempts,
                   SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct
            FROM responses
            WHERE user_id = ? AND topic_id = ?
        ''', (user_id, topic_id))
        
        row = cursor.fetchone()
        attempts = row['attempts'] or 0
        correct = row['correct'] or 0
        
        cursor.execute('''
            SELECT mastery_level
            FROM user_mastery
            WHERE user_id = ? AND topic_id = ?
        ''', (user_id, topic_id))
        
        mastery_row = cursor.fetchone()
        mastery = mastery_row['mastery_level'] if mastery_row else 0
        
        conn.close()
        
        return {
            'attempts': attempts,
            'correct': correct,
            'accuracy': (correct / attempts * 100) if attempts > 0 else 0,
            'mastery_level': mastery
        }
    
    def record_response(self, user_id: int, topic_id: int, question_id: Optional[int],
                       is_correct: bool, time_taken: int = 0):
        """Record user response"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO responses (user_id, topic_id, question_id, is_correct, timestamp, time_taken)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, topic_id, question_id, 1 if is_correct else 0, timestamp, time_taken))
        
        conn.commit()
        conn.close()
        
        self.update_mastery_level(user_id, topic_id)
        self.update_revision_schedule(user_id, topic_id, is_correct)
    
    def update_mastery_level(self, user_id: int, topic_id: int):
        """Update user's mastery level for topic"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT is_correct
            FROM responses
            WHERE user_id = ? AND topic_id = ?
            ORDER BY timestamp DESC
            LIMIT 20
        ''', (user_id, topic_id))
        
        responses = cursor.fetchall()
        
        if responses:
            correct = sum(r['is_correct'] for r in responses)
            mastery = (correct / len(responses)) * 100
            
            cursor.execute('''
                INSERT INTO user_mastery (user_id, topic_id, mastery_level, last_updated)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, topic_id) DO UPDATE SET
                    mastery_level = excluded.mastery_level,
                    last_updated = excluded.last_updated
            ''', (user_id, topic_id, mastery, datetime.now().isoformat()))
            
            conn.commit()
        
        conn.close()
    
    def update_revision_schedule(self, user_id: int, topic_id: int, was_correct: bool):
        """Update spaced repetition schedule"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT interval_days, ease_factor, repetition_count
            FROM revision_schedule
            WHERE user_id = ? AND topic_id = ?
        ''', (user_id, topic_id))
        
        row = cursor.fetchone()
        
        if row:
            interval = row['interval_days']
            ease_factor = row['ease_factor']
            rep_count = row['repetition_count']
        else:
            interval = 1
            ease_factor = 2.5
            rep_count = 0
        
        # SM-2 algorithm
        if was_correct:
            if rep_count == 0:
                interval = 1
            elif rep_count == 1:
                interval = 3
            else:
                interval = int(interval * ease_factor)
            rep_count += 1
            ease_factor = max(1.3, ease_factor + 0.1)
        else:
            rep_count = 0
            interval = 1
            ease_factor = max(1.3, ease_factor - 0.2)
        
        next_review = (datetime.now() + timedelta(days=interval)).strftime('%Y-%m-%d')
        
        cursor.execute('''
            INSERT INTO revision_schedule (user_id, topic_id, next_review_date, interval_days, ease_factor, repetition_count)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, topic_id) DO UPDATE SET
                next_review_date = excluded.next_review_date,
                interval_days = excluded.interval_days,
                ease_factor = excluded.ease_factor,
                repetition_count = excluded.repetition_count
        ''', (user_id, topic_id, next_review, interval, ease_factor, rep_count))
        
        conn.commit()
        conn.close()
    
    def get_cached_questions(self, topic_id: int, limit: int = 5) -> List[Dict]:
        """Get cached questions"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, question_text, question_type, correct_answer, options, explanation, difficulty
            FROM questions
            WHERE topic_id = ?
            ORDER BY RANDOM()
            LIMIT ?
        ''', (topic_id, limit))
        
        questions = []
        for row in cursor.fetchall():
            questions.append({
                'id': row['id'],
                'question': row['question_text'],
                'type': row['question_type'],
                'correct_answer': row['correct_answer'],
                'options': json.loads(row['options']) if row['options'] else [],
                'explanation': row['explanation'],
                'difficulty': row['difficulty'],
                'topic_id': topic_id
            })
        
        conn.close()
        return questions
    
    def store_question(self, topic_id: int, question_data: Dict) -> int:
        """Store generated question"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO questions (topic_id, question_text, question_type, correct_answer, options, explanation, difficulty)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            topic_id,
            question_data['question'],
            question_data['type'],
            question_data['correct_answer'],
            json.dumps(question_data.get('options', [])),
            question_data.get('explanation', ''),
            question_data.get('difficulty', 'medium')
        ))
        
        question_id = cursor.lastrowid
        
        cursor.execute('''
            UPDATE topics SET total_questions = total_questions + 1 WHERE id = ?
        ''', (topic_id,))
        
        conn.commit()
        conn.close()
        
        return question_id
    
    def get_weak_topics(self, user_id: int, threshold: int = 60) -> List[Dict]:
        """Get user's weak topics"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, t.name, t.category,
                   COUNT(r.id) as attempts,
                   SUM(CASE WHEN r.is_correct = 1 THEN 1 ELSE 0 END) as correct,
                   um.mastery_level
            FROM topics t
            INNER JOIN responses r ON t.id = r.topic_id
            LEFT JOIN user_mastery um ON t.id = um.topic_id AND um.user_id = ?
            WHERE r.user_id = ?
            GROUP BY t.id
            HAVING attempts > 3 AND (correct * 100.0 / attempts) < ?
            ORDER BY (correct * 100.0 / attempts)
        ''', (user_id, user_id, threshold))
        
        weak_topics = []
        for row in cursor.fetchall():
            weak_topics.append({
                'id': row['id'],
                'name': row['name'],
                'category': row['category'],
                'attempts': row['attempts'],
                'correct': row['correct'],
                'accuracy': (row['correct'] / row['attempts'] * 100) if row['attempts'] > 0 else 0,
                'mastery_level': row['mastery_level'] or 0
            })
        
        conn.close()
        return weak_topics
    
    def get_topics_due_for_revision(self, user_id: int) -> List[Dict]:
        """Get topics due for review"""
        conn = self.get_db()
        cursor = conn.cursor()
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        cursor.execute('''
            SELECT t.id, t.name, t.category, rs.next_review_date, rs.interval_days
            FROM topics t
            INNER JOIN revision_schedule rs ON t.id = rs.topic_id
            WHERE rs.user_id = ? AND rs.next_review_date <= ?
            ORDER BY rs.next_review_date
        ''', (user_id, today))
        
        due_topics = []
        for row in cursor.fetchall():
            due_topics.append({
                'id': row['id'],
                'name': row['name'],
                'category': row['category'],
                'next_review_date': row['next_review_date'],
                'interval_days': row['interval_days']
            })
        
        conn.close()
        return due_topics


class WebQuestionGenerator:
    """Question generator for web app"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        self.client = anthropic.Anthropic(api_key=self.api_key) if self.api_key else None
        self.online = bool(self.client)
    
    def generate_questions(self, topic_name: str, topic_description: str,
                          difficulty: str = 'medium', count: int = 5) -> List[Dict]:
        """Generate questions using Claude"""
        
        if not self.online:
            return self.get_fallback_questions(topic_name, count)
        
        try:
            prompt = f"""Generate {count} varied revision questions for BTEC Sport Unit 1 on: {topic_name}

Description: {topic_description}
Difficulty: {difficulty}

Create a mix of question types:
- Multiple choice (4 options)
- True/False
- Fill in the blank
- Short answer

Return ONLY a JSON array with this exact structure (no other text):
[
  {{
    "question": "question text",
    "type": "multiple_choice|true_false|fill_blank|short_answer",
    "correct_answer": "answer",
    "options": ["option1", "option2", "option3", "option4"],
    "explanation": "detailed explanation",
    "difficulty": "easy|medium|hard"
  }}
]"""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            start = response_text.find('[')
            end = response_text.rfind(']') + 1
            
            if start != -1 and end > start:
                questions_json = response_text[start:end]
                questions = json.loads(questions_json)
                return questions
            
            return self.get_fallback_questions(topic_name, count)
            
        except Exception as e:
            print(f"Error generating questions: {e}")
            return self.get_fallback_questions(topic_name, count)
    
    def get_fallback_questions(self, topic_name: str, count: int = 5) -> List[Dict]:
        """Fallback questions"""
        return [{
            "question": f"What are the key concepts related to {topic_name}?",
            "type": "short_answer",
            "correct_answer": "Various concepts",
            "options": [],
            "explanation": "Connect to generate specific questions.",
            "difficulty": "medium"
        }]
    
    def provide_feedback(self, question: str, user_answer: str, correct_answer: str) -> str:
        """Provide AI feedback"""
        
        if not self.online:
            if user_answer.lower().strip() == correct_answer.lower().strip():
                return "Correct! Well done."
            return f"The correct answer is: {correct_answer}"
        
        try:
            prompt = f"""As a BTEC Sport tutor, provide brief feedback (2-3 sentences):

Question: {question}
Student Answer: {user_answer}
Correct Answer: {correct_answer}

Be encouraging and explain clearly."""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return message.content[0].text
            
        except Exception:
            return f"The correct answer is: {correct_answer}"


# Initialize managers
db = WebDatabaseManager()
question_gen = WebQuestionGenerator()


# Session management
def require_session(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            session_id = session.get('session_id')
            if not session_id:
                session_id = secrets.token_urlsafe(32)
                session['session_id'] = session_id
            
            user_id = db.get_or_create_user(session_id)
            session['user_id'] = user_id
        
        return f(*args, **kwargs)
    return decorated_function


# Routes
@app.route('/')
@require_session
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/api/stats')
@require_session
def get_stats():
    """Get user statistics"""
    user_id = session['user_id']
    stats = db.get_user_stats(user_id)
    return jsonify(stats)


@app.route('/api/topics')
@require_session
def get_topics():
    """Get all topics with user stats"""
    user_id = session['user_id']
    topics = db.get_all_topics()
    
    # Add user-specific stats
    for topic in topics:
        user_stats = db.get_user_topic_stats(user_id, topic['id'])
        topic.update(user_stats)
    
    return jsonify(topics)


@app.route('/api/topics/<int:topic_id>/questions')
@require_session
def get_topic_questions(topic_id):
    """Get questions for a topic"""
    count = request.args.get('count', 5, type=int)
    
    # Try cached questions first
    questions = db.get_cached_questions(topic_id, count)
    
    # If not enough, generate new ones
    if len(questions) < count:
        conn = db.get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT name, description FROM topics WHERE id = ?', (topic_id,))
        topic = cursor.fetchone()
        conn.close()
        
        if topic:
            new_questions = question_gen.generate_questions(
                topic['name'],
                topic['description'],
                count=count - len(questions)
            )
            
            for q in new_questions:
                q_id = db.store_question(topic_id, q)
                q['id'] = q_id
                q['topic_id'] = topic_id
                questions.append(q)
    
    return jsonify(questions)


@app.route('/api/answer', methods=['POST'])
@require_session
def submit_answer():
    """Submit and check answer"""
    data = request.json
    user_id = session['user_id']
    
    question_id = data.get('question_id')
    topic_id = data.get('topic_id')
    user_answer = data.get('answer', '').strip()
    correct_answer = data.get('correct_answer', '').strip()
    question_text = data.get('question', '')
    time_taken = data.get('time_taken', 0)
    
    # Check if correct
    is_correct = user_answer.lower() == correct_answer.lower()
    
    # Record response
    db.record_response(user_id, topic_id, question_id, is_correct, time_taken)
    
    # Get feedback
    feedback = question_gen.provide_feedback(question_text, user_answer, correct_answer)
    
    return jsonify({
        'is_correct': is_correct,
        'correct_answer': correct_answer,
        'feedback': feedback
    })


@app.route('/api/weak-topics')
@require_session
def get_weak_topics():
    """Get weak topics"""
    user_id = session['user_id']
    weak_topics = db.get_weak_topics(user_id)
    return jsonify(weak_topics)


@app.route('/api/due-topics')
@require_session
def get_due_topics():
    """Get topics due for revision"""
    user_id = session['user_id']
    due_topics = db.get_topics_due_for_revision(user_id)
    return jsonify(due_topics)


@app.route('/api/reset', methods=['POST'])
@require_session
def reset_progress():
    """Reset user progress (for testing)"""
    user_id = session['user_id']
    
    conn = db.get_db()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM responses WHERE user_id = ?', (user_id,))
    cursor.execute('DELETE FROM user_mastery WHERE user_id = ?', (user_id,))
    cursor.execute('DELETE FROM revision_schedule WHERE user_id = ?', (user_id,))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
