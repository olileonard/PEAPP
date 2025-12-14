"""
BTEC Sport Unit 1 Revision App
A mobile-optimized revision application with offline capability, progress tracking,
spaced repetition, and adaptive learning using Claude AI
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import sqlite3
import hashlib
import random

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.core.window import Window
import anthropic

# Set mobile-friendly window size for testing
Window.size = (360, 640)


class DatabaseManager:
    """Manages all database operations for offline functionality"""
    
    def __init__(self, db_path='btec_revision.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Topics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                total_questions INTEGER DEFAULT 0,
                mastery_level REAL DEFAULT 0.0
            )
        ''')
        
        # Questions table (for offline storage)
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
                topic_id INTEGER NOT NULL,
                question_id INTEGER,
                is_correct INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                time_taken INTEGER,
                FOREIGN KEY (topic_id) REFERENCES topics(id),
                FOREIGN KEY (question_id) REFERENCES questions(id)
            )
        ''')
        
        # Spaced repetition schedule table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS revision_schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL,
                next_review_date TEXT NOT NULL,
                interval_days INTEGER DEFAULT 1,
                ease_factor REAL DEFAULT 2.5,
                repetition_count INTEGER DEFAULT 0,
                FOREIGN KEY (topic_id) REFERENCES topics(id)
            )
        ''')
        
        # Session tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT NOT NULL,
                end_time TEXT,
                questions_answered INTEGER DEFAULT 0,
                correct_answers INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Initialize default topics if database is new
        self.initialize_default_topics()
    
    def initialize_default_topics(self):
        """Initialize BTEC Sport Unit 1 topics"""
        topics = [
            # Body Systems
            ("Skeletal System", "Body Systems", "Functions, structure, and adaptations of the skeletal system"),
            ("Muscular System", "Body Systems", "Types of muscles, functions, and muscle actions"),
            ("Cardiovascular System", "Body Systems", "Heart structure, blood vessels, and circulation"),
            ("Respiratory System", "Body Systems", "Breathing mechanics, gas exchange, and lung function"),
            ("Nervous System", "Body Systems", "Central and peripheral nervous systems, responses"),
            
            # Energy Systems
            ("ATP-PC System", "Energy Systems", "Anaerobic alactic energy system"),
            ("Lactic Acid System", "Energy Systems", "Anaerobic lactic energy system"),
            ("Aerobic System", "Energy Systems", "Aerobic energy production and endurance"),
            ("Energy System Interaction", "Energy Systems", "How systems work together during exercise"),
            
            # Components of Fitness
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
            
            # Lifestyle Factors
            ("Diet and Nutrition", "Lifestyle Factors", "Macronutrients, hydration, and dietary requirements"),
            ("Activity Levels", "Lifestyle Factors", "Impact of physical activity on health"),
            ("Work and Rest", "Lifestyle Factors", "Recovery, sleep, and stress management"),
            ("Substance Misuse", "Lifestyle Factors", "Effects of alcohol, smoking, and drugs"),
        ]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for name, category, description in topics:
            try:
                cursor.execute('''
                    INSERT INTO topics (name, category, description)
                    VALUES (?, ?, ?)
                ''', (name, category, description))
            except sqlite3.IntegrityError:
                pass  # Topic already exists
        
        conn.commit()
        conn.close()
    
    def get_all_topics(self) -> List[Dict]:
        """Retrieve all topics with statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, t.name, t.category, t.description, t.total_questions, t.mastery_level,
                   COUNT(DISTINCT r.id) as attempts,
                   SUM(CASE WHEN r.is_correct = 1 THEN 1 ELSE 0 END) as correct_count
            FROM topics t
            LEFT JOIN responses r ON t.id = r.topic_id
            GROUP BY t.id
            ORDER BY t.category, t.name
        ''')
        
        topics = []
        for row in cursor.fetchall():
            topics.append({
                'id': row[0],
                'name': row[1],
                'category': row[2],
                'description': row[3],
                'total_questions': row[4],
                'mastery_level': row[5],
                'attempts': row[6] or 0,
                'correct_count': row[7] or 0,
                'accuracy': (row[7] / row[6] * 100) if row[6] > 0 else 0
            })
        
        conn.close()
        return topics
    
    def get_topics_by_category(self) -> Dict[str, List[Dict]]:
        """Get topics organized by category"""
        topics = self.get_all_topics()
        categorized = {}
        
        for topic in topics:
            category = topic['category']
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(topic)
        
        return categorized
    
    def get_weak_topics(self, threshold=60) -> List[Dict]:
        """Identify topics where performance is below threshold"""
        topics = self.get_all_topics()
        weak_topics = [t for t in topics if t['attempts'] > 3 and t['accuracy'] < threshold]
        return sorted(weak_topics, key=lambda x: x['accuracy'])
    
    def get_topics_due_for_revision(self) -> List[Dict]:
        """Get topics due for spaced repetition review"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        cursor.execute('''
            SELECT t.id, t.name, t.category, rs.next_review_date, rs.interval_days
            FROM topics t
            INNER JOIN revision_schedule rs ON t.id = rs.topic_id
            WHERE rs.next_review_date <= ?
            ORDER BY rs.next_review_date
        ''', (today,))
        
        due_topics = []
        for row in cursor.fetchall():
            due_topics.append({
                'id': row[0],
                'name': row[1],
                'category': row[2],
                'next_review_date': row[3],
                'interval_days': row[4]
            })
        
        conn.close()
        return due_topics
    
    def record_response(self, topic_id: int, question_id: Optional[int], 
                       is_correct: bool, time_taken: int = 0):
        """Record a user's response to a question"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO responses (topic_id, question_id, is_correct, timestamp, time_taken)
            VALUES (?, ?, ?, ?, ?)
        ''', (topic_id, question_id, 1 if is_correct else 0, timestamp, time_taken))
        
        conn.commit()
        
        # Update mastery level
        self.update_mastery_level(topic_id)
        
        # Update spaced repetition schedule
        self.update_revision_schedule(topic_id, is_correct)
        
        conn.close()
    
    def update_mastery_level(self, topic_id: int):
        """Calculate and update mastery level for a topic"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get recent performance (last 20 questions)
        cursor.execute('''
            SELECT is_correct
            FROM responses
            WHERE topic_id = ?
            ORDER BY timestamp DESC
            LIMIT 20
        ''', (topic_id,))
        
        responses = cursor.fetchall()
        
        if responses:
            recent_correct = sum(r[0] for r in responses)
            mastery = (recent_correct / len(responses)) * 100
            
            cursor.execute('''
                UPDATE topics
                SET mastery_level = ?
                WHERE id = ?
            ''', (mastery, topic_id))
            
            conn.commit()
        
        conn.close()
    
    def update_revision_schedule(self, topic_id: int, was_correct: bool):
        """Update spaced repetition schedule using SM-2 algorithm"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, interval_days, ease_factor, repetition_count
            FROM revision_schedule
            WHERE topic_id = ?
        ''', (topic_id,))
        
        row = cursor.fetchone()
        
        if row:
            schedule_id, interval, ease_factor, rep_count = row
        else:
            # Create new schedule
            schedule_id = None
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
        
        if schedule_id:
            cursor.execute('''
                UPDATE revision_schedule
                SET next_review_date = ?, interval_days = ?, ease_factor = ?, repetition_count = ?
                WHERE id = ?
            ''', (next_review, interval, ease_factor, rep_count, schedule_id))
        else:
            cursor.execute('''
                INSERT INTO revision_schedule (topic_id, next_review_date, interval_days, ease_factor, repetition_count)
                VALUES (?, ?, ?, ?, ?)
            ''', (topic_id, next_review, interval, ease_factor, rep_count))
        
        conn.commit()
        conn.close()
    
    def store_question(self, topic_id: int, question_data: Dict) -> int:
        """Store a generated question for offline use"""
        conn = sqlite3.connect(self.db_path)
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
        
        # Update topic question count
        cursor.execute('''
            UPDATE topics
            SET total_questions = total_questions + 1
            WHERE id = ?
        ''', (topic_id,))
        
        conn.commit()
        conn.close()
        
        return question_id
    
    def get_cached_questions(self, topic_id: int, limit: int = 5) -> List[Dict]:
        """Retrieve cached questions for offline use"""
        conn = sqlite3.connect(self.db_path)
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
                'id': row[0],
                'question': row[1],
                'type': row[2],
                'correct_answer': row[3],
                'options': json.loads(row[4]) if row[4] else [],
                'explanation': row[5],
                'difficulty': row[6]
            })
        
        conn.close()
        return questions
    
    def get_overall_stats(self) -> Dict:
        """Get overall user statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total questions answered
        cursor.execute('SELECT COUNT(*) FROM responses')
        total_answered = cursor.fetchone()[0]
        
        # Total correct
        cursor.execute('SELECT COUNT(*) FROM responses WHERE is_correct = 1')
        total_correct = cursor.fetchone()[0]
        
        # Topics started
        cursor.execute('SELECT COUNT(DISTINCT topic_id) FROM responses')
        topics_started = cursor.fetchone()[0]
        
        # Average mastery
        cursor.execute('SELECT AVG(mastery_level) FROM topics WHERE mastery_level > 0')
        avg_mastery = cursor.fetchone()[0] or 0
        
        # Current streak
        cursor.execute('''
            SELECT timestamp
            FROM responses
            ORDER BY timestamp DESC
            LIMIT 30
        ''')
        
        dates = [datetime.fromisoformat(row[0]).date() for row in cursor.fetchall()]
        streak = 0
        if dates:
            current_date = datetime.now().date()
            for i, date in enumerate(dates):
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


class ClaudeQuestionGenerator:
    """Generates questions using Claude API with offline fallback"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        self.client = anthropic.Anthropic(api_key=self.api_key) if self.api_key else None
        self.online = bool(self.client)
    
    def generate_questions(self, topic_name: str, topic_description: str, 
                          difficulty: str = 'medium', count: int = 5) -> List[Dict]:
        """Generate questions using Claude or return cached questions"""
        
        if not self.online:
            return self.get_fallback_questions(topic_name, count)
        
        try:
            prompt = f"""Generate {count} varied revision questions for BTEC Sport Unit 1 on the topic: {topic_name}

Topic Description: {topic_description}
Difficulty Level: {difficulty}

Create a mix of question types:
- Multiple choice (4 options)
- True/False
- Fill in the blank
- Short answer

For each question, provide:
1. The question text
2. The correct answer
3. Options (if multiple choice)
4. A detailed explanation
5. Difficulty rating (easy/medium/hard)

Format as JSON array with this structure:
[
  {{
    "question": "question text",
    "type": "multiple_choice|true_false|fill_blank|short_answer",
    "correct_answer": "answer",
    "options": ["option1", "option2", "option3", "option4"],
    "explanation": "detailed explanation",
    "difficulty": "easy|medium|hard"
  }}
]

Focus on exam-relevant content and BTEC assessment criteria."""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            
            # Extract JSON from response
            start = response_text.find('[')
            end = response_text.rfind(']') + 1
            if start != -1 and end > start:
                questions_json = response_text[start:end]
                questions = json.loads(questions_json)
                return questions
            else:
                return self.get_fallback_questions(topic_name, count)
                
        except Exception as e:
            print(f"Error generating questions: {e}")
            return self.get_fallback_questions(topic_name, count)
    
    def get_fallback_questions(self, topic_name: str, count: int = 5) -> List[Dict]:
        """Provide fallback questions when offline or API fails"""
        # Basic fallback questions for common topics
        fallback_db = {
            "Skeletal System": [
                {
                    "question": "What is the primary function of the skeletal system?",
                    "type": "multiple_choice",
                    "correct_answer": "Support and protection",
                    "options": ["Support and protection", "Digestion", "Respiration", "Circulation"],
                    "explanation": "The skeletal system provides structural support and protects vital organs.",
                    "difficulty": "easy"
                },
                {
                    "question": "How many bones are in the adult human body?",
                    "type": "multiple_choice",
                    "correct_answer": "206",
                    "options": ["186", "196", "206", "216"],
                    "explanation": "Adults have 206 bones, though babies are born with around 270 that fuse as they grow.",
                    "difficulty": "medium"
                }
            ],
            "Muscular System": [
                {
                    "question": "Which type of muscle is involuntary and found in the heart?",
                    "type": "multiple_choice",
                    "correct_answer": "Cardiac muscle",
                    "options": ["Skeletal muscle", "Smooth muscle", "Cardiac muscle", "Voluntary muscle"],
                    "explanation": "Cardiac muscle is involuntary and only found in the heart.",
                    "difficulty": "medium"
                }
            ],
            "ATP-PC System": [
                {
                    "question": "The ATP-PC system provides energy for approximately how long?",
                    "type": "multiple_choice",
                    "correct_answer": "8-10 seconds",
                    "options": ["2-3 seconds", "8-10 seconds", "30-60 seconds", "2-3 minutes"],
                    "explanation": "The ATP-PC system provides immediate energy but only lasts 8-10 seconds of maximum effort.",
                    "difficulty": "hard"
                }
            ]
        }
        
        # Return available questions or generic ones
        if topic_name in fallback_db:
            return fallback_db[topic_name][:count]
        else:
            return [{
                "question": f"What are the key concepts related to {topic_name}?",
                "type": "short_answer",
                "correct_answer": "Various concepts",
                "options": [],
                "explanation": "Please connect to the internet to generate specific questions.",
                "difficulty": "medium"
            }]
    
    def provide_feedback(self, question: str, user_answer: str, correct_answer: str) -> str:
        """Provide personalized feedback using Claude"""
        
        if not self.online:
            if user_answer.lower().strip() == correct_answer.lower().strip():
                return "Correct! Well done."
            else:
                return f"Not quite. The correct answer is: {correct_answer}"
        
        try:
            prompt = f"""As a BTEC Sport tutor, provide brief, encouraging feedback:

Question: {question}
Student Answer: {user_answer}
Correct Answer: {correct_answer}

Give personalized feedback (2-3 sentences) that:
1. Acknowledges what they got right (if anything)
2. Explains the correct answer clearly
3. Encourages further learning"""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return message.content[0].text
            
        except Exception as e:
            return f"The correct answer is: {correct_answer}"


class HomeScreen(Screen):
    """Main dashboard screen"""
    
    def __init__(self, db_manager: DatabaseManager, **kwargs):
        super().__init__(**kwargs)
        self.db = db_manager
        self.build_ui()
    
    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # Header
        header = Label(
            text='BTEC SPORT\nUNIT 1 REVISION',
            font_size=dp(32),
            bold=True,
            size_hint_y=None,
            height=dp(100),
            color=(1, 0.42, 0.21, 1)
        )
        main_layout.add_widget(header)
        
        # Stats card
        stats = self.db.get_overall_stats()
        
        stats_layout = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=dp(200))
        
        stat_items = [
            ('Questions\nAnswered', str(stats['total_answered'])),
            ('Accuracy', f"{stats['accuracy']:.1f}%"),
            ('Topics\nStarted', str(stats['topics_started'])),
            ('Day\nStreak', f"{stats['current_streak']} days")
        ]
        
        for label, value in stat_items:
            stat_card = BoxLayout(orientation='vertical', padding=dp(10))
            with stat_card.canvas.before:
                Color(0.2, 0.25, 0.35, 1)
                self.rect = RoundedRectangle(pos=stat_card.pos, size=stat_card.size, radius=[dp(10)])
            stat_card.bind(pos=self.update_rect, size=self.update_rect)
            
            stat_card.add_widget(Label(text=value, font_size=dp(28), bold=True, color=(0.97, 0.72, 0, 1)))
            stat_card.add_widget(Label(text=label, font_size=dp(12), color=(0.8, 0.8, 0.8, 1)))
            stats_layout.add_widget(stat_card)
        
        main_layout.add_widget(stats_layout)
        
        # Action buttons
        btn_layout = BoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None, height=dp(300))
        
        buttons = [
            ('📚 Browse Topics', self.go_to_topics, (0, 0.31, 0.54, 1)),
            ('⚡ Quick Practice', self.quick_practice, (1, 0.42, 0.21, 1)),
            ('🎯 Focus on Weaknesses', self.focus_weak, (0.94, 0.28, 0.44, 1)),
            ('📅 Due for Review', self.due_review, (0.02, 0.84, 0.63, 1))
        ]
        
        for text, callback, color in buttons:
            btn = Button(
                text=text,
                size_hint_y=None,
                height=dp(60),
                font_size=dp(18),
                bold=True,
                background_color=color,
                background_normal=''
            )
            btn.bind(on_press=callback)
            btn_layout.add_widget(btn)
        
        main_layout.add_widget(btn_layout)
        
        self.add_widget(main_layout)
    
    def update_rect(self, instance, value):
        instance.canvas.before.children[-1].pos = instance.pos
        instance.canvas.before.children[-1].size = instance.size
    
    def go_to_topics(self, instance):
        self.manager.current = 'topics'
    
    def quick_practice(self, instance):
        # Select random topics
        topics = self.db.get_all_topics()
        if topics:
            random_topics = random.sample(topics, min(3, len(topics)))
            self.manager.get_screen('quiz').start_quiz(random_topics)
            self.manager.current = 'quiz'
    
    def focus_weak(self, instance):
        weak_topics = self.db.get_weak_topics()
        if weak_topics:
            self.manager.get_screen('quiz').start_quiz(weak_topics[:3])
            self.manager.current = 'quiz'
        else:
            popup = Popup(
                title='No Weak Areas',
                content=Label(text='Keep up the great work!\nNo weak areas identified yet.'),
                size_hint=(0.8, 0.3)
            )
            popup.open()
    
    def due_review(self, instance):
        due_topics = self.db.get_topics_due_for_revision()
        if due_topics:
            topics = [self.db.get_all_topics()[t['id']-1] for t in due_topics]
            self.manager.get_screen('quiz').start_quiz(topics)
            self.manager.current = 'quiz'
        else:
            popup = Popup(
                title='All Caught Up!',
                content=Label(text='No topics due for review.\nGreat job staying on track!'),
                size_hint=(0.8, 0.3)
            )
            popup.open()


class TopicsScreen(Screen):
    """Browse and select topics"""
    
    def __init__(self, db_manager: DatabaseManager, **kwargs):
        super().__init__(**kwargs)
        self.db = db_manager
        self.build_ui()
    
    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        # Header with back button
        header_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        back_btn = Button(
            text='← Back',
            size_hint_x=0.3,
            background_color=(0.3, 0.3, 0.3, 1)
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'home'))
        header_layout.add_widget(back_btn)
        
        header_layout.add_widget(Label(
            text='Select Topics',
            font_size=dp(24),
            bold=True
        ))
        
        main_layout.add_widget(header_layout)
        
        # Scrollable topics list
        scroll = ScrollView()
        topics_layout = BoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None)
        topics_layout.bind(minimum_height=topics_layout.setter('height'))
        
        categorized_topics = self.db.get_topics_by_category()
        
        for category, topics in categorized_topics.items():
            # Category header
            cat_label = Label(
                text=category,
                font_size=dp(18),
                bold=True,
                size_hint_y=None,
                height=dp(40),
                color=(0.97, 0.72, 0, 1)
            )
            topics_layout.add_widget(cat_label)
            
            # Topics in category
            for topic in topics:
                topic_card = self.create_topic_card(topic)
                topics_layout.add_widget(topic_card)
        
        scroll.add_widget(topics_layout)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def create_topic_card(self, topic: Dict):
        card = BoxLayout(orientation='vertical', padding=dp(10), size_hint_y=None, height=dp(100))
        
        with card.canvas.before:
            Color(0.15, 0.2, 0.3, 1)
            self.rect = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(10)])
        card.bind(pos=self.update_rect, size=self.update_rect)
        
        # Topic name and stats
        name_label = Label(
            text=topic['name'],
            font_size=dp(16),
            bold=True,
            size_hint_y=0.4
        )
        card.add_widget(name_label)
        
        stats_label = Label(
            text=f"Mastery: {topic['mastery_level']:.0f}% | Accuracy: {topic['accuracy']:.0f}%",
            font_size=dp(12),
            color=(0.7, 0.7, 0.7, 1),
            size_hint_y=0.3
        )
        card.add_widget(stats_label)
        
        # Practice button
        practice_btn = Button(
            text='Practice This Topic',
            size_hint_y=0.3,
            background_color=(1, 0.42, 0.21, 1)
        )
        practice_btn.bind(on_press=lambda x: self.start_topic_quiz(topic))
        card.add_widget(practice_btn)
        
        return card
    
    def update_rect(self, instance, value):
        instance.canvas.before.children[-1].pos = instance.pos
        instance.canvas.before.children[-1].size = instance.size
    
    def start_topic_quiz(self, topic):
        self.manager.get_screen('quiz').start_quiz([topic])
        self.manager.current = 'quiz'


class QuizScreen(Screen):
    """Interactive quiz screen"""
    
    def __init__(self, db_manager: DatabaseManager, question_gen: ClaudeQuestionGenerator, **kwargs):
        super().__init__(**kwargs)
        self.db = db_manager
        self.question_gen = question_gen
        self.current_topics = []
        self.current_questions = []
        self.current_question_idx = 0
        self.score = 0
        self.start_time = None
        self.build_ui()
    
    def build_ui(self):
        self.main_layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(15))
        self.add_widget(self.main_layout)
    
    def start_quiz(self, topics: List[Dict]):
        """Initialize quiz with selected topics"""
        self.current_topics = topics
        self.current_questions = []
        self.current_question_idx = 0
        self.score = 0
        self.start_time = datetime.now()
        
        # Load questions (from cache or generate)
        for topic in topics:
            cached = self.db.get_cached_questions(topic['id'], limit=2)
            
            if cached:
                self.current_questions.extend(cached)
            else:
                # Generate new questions
                new_questions = self.question_gen.generate_questions(
                    topic['name'],
                    topic['description'],
                    count=3
                )
                
                for q in new_questions:
                    q_id = self.db.store_question(topic['id'], q)
                    q['id'] = q_id
                    q['topic_id'] = topic['id']
                
                self.current_questions.extend(new_questions)
        
        random.shuffle(self.current_questions)
        self.show_question()
    
    def show_question(self):
        """Display current question"""
        self.main_layout.clear_widgets()
        
        if self.current_question_idx >= len(self.current_questions):
            self.show_results()
            return
        
        question = self.current_questions[self.current_question_idx]
        
        # Progress header
        progress_text = f"Question {self.current_question_idx + 1} of {len(self.current_questions)}"
        progress_label = Label(
            text=progress_text,
            size_hint_y=None,
            height=dp(30),
            font_size=dp(14)
        )
        self.main_layout.add_widget(progress_label)
        
        # Question text
        question_label = Label(
            text=question['question'],
            size_hint_y=None,
            height=dp(120),
            font_size=dp(18),
            text_size=(Window.width - dp(40), None),
            halign='left',
            valign='top'
        )
        self.main_layout.add_widget(question_label)
        
        # Answer input based on question type
        if question['type'] == 'multiple_choice':
            for option in question['options']:
                btn = Button(
                    text=option,
                    size_hint_y=None,
                    height=dp(60),
                    background_color=(0, 0.31, 0.54, 1)
                )
                btn.bind(on_press=lambda x, ans=option: self.check_answer(ans, question))
                self.main_layout.add_widget(btn)
        
        elif question['type'] == 'true_false':
            tf_layout = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
            for option in ['True', 'False']:
                btn = Button(text=option, background_color=(0, 0.31, 0.54, 1))
                btn.bind(on_press=lambda x, ans=option: self.check_answer(ans, question))
                tf_layout.add_widget(btn)
            self.main_layout.add_widget(tf_layout)
        
        else:  # short_answer or fill_blank
            self.answer_input = TextInput(
                hint_text='Type your answer here',
                size_hint_y=None,
                height=dp(60),
                multiline=False,
                font_size=dp(16)
            )
            self.main_layout.add_widget(self.answer_input)
            
            submit_btn = Button(
                text='Submit Answer',
                size_hint_y=None,
                height=dp(50),
                background_color=(1, 0.42, 0.21, 1)
            )
            submit_btn.bind(on_press=lambda x: self.check_answer(self.answer_input.text, question))
            self.main_layout.add_widget(submit_btn)
    
    def check_answer(self, user_answer: str, question: Dict):
        """Check answer and show feedback"""
        correct_answer = question['correct_answer']
        is_correct = user_answer.lower().strip() == correct_answer.lower().strip()
        
        if is_correct:
            self.score += 1
        
        # Record response
        time_taken = int((datetime.now() - self.start_time).total_seconds())
        topic_id = question.get('topic_id', self.current_topics[0]['id'])
        self.db.record_response(topic_id, question.get('id'), is_correct, time_taken)
        
        # Show feedback popup
        feedback = self.question_gen.provide_feedback(
            question['question'],
            user_answer,
            correct_answer
        )
        
        feedback_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        result_text = '✓ Correct!' if is_correct else '✗ Incorrect'
        result_label = Label(
            text=result_text,
            font_size=dp(24),
            bold=True,
            color=(0.02, 0.84, 0.63, 1) if is_correct else (0.94, 0.28, 0.44, 1),
            size_hint_y=None,
            height=dp(40)
        )
        feedback_layout.add_widget(result_label)
        
        feedback_label = Label(
            text=feedback,
            font_size=dp(14),
            text_size=(Window.width * 0.7, None),
            halign='center',
            valign='top'
        )
        feedback_layout.add_widget(feedback_label)
        
        next_btn = Button(
            text='Next Question',
            size_hint_y=None,
            height=dp(50),
            background_color=(1, 0.42, 0.21, 1)
        )
        
        popup = Popup(
            title='Feedback',
            content=feedback_layout,
            size_hint=(0.9, 0.6)
        )
        
        next_btn.bind(on_press=lambda x: self.next_question(popup))
        feedback_layout.add_widget(next_btn)
        
        popup.open()
    
    def next_question(self, popup):
        """Move to next question"""
        popup.dismiss()
        self.current_question_idx += 1
        self.show_question()
    
    def show_results(self):
        """Display quiz results"""
        self.main_layout.clear_widgets()
        
        accuracy = (self.score / len(self.current_questions)) * 100
        
        # Results header
        results_label = Label(
            text='Quiz Complete!',
            font_size=dp(28),
            bold=True,
            size_hint_y=None,
            height=dp(60),
            color=(0.02, 0.84, 0.63, 1)
        )
        self.main_layout.add_widget(results_label)
        
        # Score
        score_label = Label(
            text=f'{self.score} / {len(self.current_questions)}',
            font_size=dp(48),
            bold=True,
            size_hint_y=None,
            height=dp(80),
            color=(0.97, 0.72, 0, 1)
        )
        self.main_layout.add_widget(score_label)
        
        # Accuracy
        accuracy_label = Label(
            text=f'Accuracy: {accuracy:.1f}%',
            font_size=dp(20),
            size_hint_y=None,
            height=dp(40)
        )
        self.main_layout.add_widget(accuracy_label)
        
        # Encouragement message
        if accuracy >= 80:
            message = '🌟 Excellent work! You\'re mastering this topic!'
        elif accuracy >= 60:
            message = '👍 Good effort! Keep practicing to improve.'
        else:
            message = '💪 Don\'t give up! Review and try again.'
        
        message_label = Label(
            text=message,
            font_size=dp(16),
            size_hint_y=None,
            height=dp(60),
            text_size=(Window.width - dp(40), None),
            halign='center'
        )
        self.main_layout.add_widget(message_label)
        
        # Action buttons
        btn_layout = BoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None, height=dp(120))
        
        retry_btn = Button(
            text='Practice Again',
            background_color=(1, 0.42, 0.21, 1)
        )
        retry_btn.bind(on_press=lambda x: self.start_quiz(self.current_topics))
        btn_layout.add_widget(retry_btn)
        
        home_btn = Button(
            text='Return Home',
            background_color=(0, 0.31, 0.54, 1)
        )
        home_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'home'))
        btn_layout.add_widget(home_btn)
        
        self.main_layout.add_widget(btn_layout)


class BTECRevisionApp(App):
    """Main application class"""
    
    def build(self):
        # Initialize database and question generator
        self.db = DatabaseManager()
        self.question_gen = ClaudeQuestionGenerator()
        
        # Create screen manager
        sm = ScreenManager()
        
        # Add screens
        sm.add_widget(HomeScreen(self.db, name='home'))
        sm.add_widget(TopicsScreen(self.db, name='topics'))
        sm.add_widget(QuizScreen(self.db, self.question_gen, name='quiz'))
        
        return sm


if __name__ == '__main__':
    BTECRevisionApp().run()
