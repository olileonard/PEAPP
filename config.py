"""
Configuration file for BTEC Sport Revision App
Customize app behavior and settings here
"""

# Application Settings
APP_TITLE = "BTEC Sport Unit 1 Revision"
APP_VERSION = "1.0.0"

# Theme Colors (RGB 0-1)
COLORS = {
    'primary': (1, 0.42, 0.21, 1),      # Orange #FF6B35
    'secondary': (0, 0.31, 0.54, 1),    # Blue #004E89
    'accent': (0.97, 0.72, 0, 1),       # Yellow #F7B801
    'success': (0.02, 0.84, 0.63, 1),   # Green #06D6A0
    'warning': (0.94, 0.28, 0.44, 1),   # Red #EF476F
    'bg_dark': (0.04, 0.05, 0.15, 1),   # Dark background
    'bg_light': (0.97, 0.97, 0.98, 1),  # Light background
}

# Font Sizes (density-independent pixels)
FONT_SIZES = {
    'title': 32,
    'header': 24,
    'large': 20,
    'normal': 16,
    'small': 12,
}

# Quiz Settings
QUIZ_SETTINGS = {
    'questions_per_quick_practice': 5,
    'questions_per_topic': 10,
    'time_limit_per_question': None,  # None for no limit, or seconds
    'shuffle_questions': True,
    'shuffle_options': True,
    'show_difficulty': True,
}

# Spaced Repetition Settings (SM-2 Algorithm)
SPACED_REPETITION = {
    'initial_interval': 1,           # Days until first review
    'second_interval': 3,            # Days until second review
    'initial_ease_factor': 2.5,      # Starting ease factor
    'min_ease_factor': 1.3,          # Minimum ease factor
    'ease_increase_correct': 0.1,    # Increase for correct answer
    'ease_decrease_incorrect': 0.2,  # Decrease for incorrect answer
}

# Mastery Thresholds
MASTERY_THRESHOLDS = {
    'weak': 60,          # Below this % is considered weak
    'developing': 70,    # 60-70% is developing
    'good': 80,          # 70-80% is good
    'mastered': 80,      # 80%+ is mastered
}

# Performance Settings
PERFORMANCE = {
    'min_attempts_for_mastery': 20,  # Questions needed for reliable mastery
    'min_attempts_for_weakness': 4,  # Attempts before flagging as weak
    'recent_performance_window': 20,  # Last N questions for mastery calc
}

# Offline Settings
OFFLINE = {
    'cache_questions_per_topic': 20,     # Questions to cache per topic
    'fallback_questions_per_topic': 3,   # Fallback questions if no cache
    'auto_cache_on_practice': True,      # Auto-cache during practice
}

# API Settings
API_SETTINGS = {
    'model': 'claude-sonnet-4-20250514',
    'max_tokens': 1000,
    'retry_attempts': 3,
    'timeout_seconds': 30,
}

# UI Animation Settings
ANIMATIONS = {
    'enabled': True,
    'transition_duration': 0.3,
    'fade_in_duration': 0.6,
    'button_press_duration': 0.1,
}

# Progress Tracking
TRACKING = {
    'enable_session_tracking': True,
    'enable_time_tracking': True,
    'enable_streak_tracking': True,
    'streak_grace_period_hours': 36,  # Hours allowed between sessions
}

# Database Settings
DATABASE = {
    'path': 'btec_revision.db',
    'backup_enabled': True,
    'backup_frequency_days': 7,
}

# Notification Settings (for future implementation)
NOTIFICATIONS = {
    'enabled': False,
    'review_reminders': True,
    'streak_reminders': True,
    'achievement_alerts': True,
}

# Study Mode Presets
STUDY_MODES = {
    'quick_review': {
        'name': 'Quick Review',
        'questions': 5,
        'difficulty': 'mixed',
        'time_limit': None,
    },
    'deep_practice': {
        'name': 'Deep Practice',
        'questions': 20,
        'difficulty': 'progressive',  # Gets harder as you succeed
        'time_limit': None,
    },
    'exam_simulation': {
        'name': 'Exam Simulation',
        'questions': 30,
        'difficulty': 'mixed',
        'time_limit': 1800,  # 30 minutes
    },
    'weakness_focus': {
        'name': 'Focus on Weaknesses',
        'questions': 10,
        'difficulty': 'adaptive',  # Matches weak areas
        'time_limit': None,
    },
}

# Achievement Thresholds
ACHIEVEMENTS = {
    'first_question': {'name': 'First Steps', 'description': 'Answer your first question'},
    'streak_7': {'name': 'Week Warrior', 'description': '7-day streak'},
    'streak_30': {'name': 'Month Master', 'description': '30-day streak'},
    'questions_100': {'name': 'Century', 'description': '100 questions answered'},
    'questions_500': {'name': 'Scholar', 'description': '500 questions answered'},
    'questions_1000': {'name': 'Expert', 'description': '1000 questions answered'},
    'accuracy_90': {'name': 'Precision', 'description': '90%+ accuracy on 50+ questions'},
    'all_topics': {'name': 'Completionist', 'description': 'Practice all topics'},
    'perfect_quiz': {'name': 'Flawless', 'description': 'Perfect score on 10+ question quiz'},
}

# Accessibility Settings
ACCESSIBILITY = {
    'high_contrast_mode': False,
    'larger_text': False,
    'reduce_animations': False,
    'screen_reader_support': True,
}

# Export Settings
EXPORT = {
    'formats': ['json', 'csv'],
    'include_personal_data': False,
    'include_timestamps': True,
}

# Custom Topic Categories (can be extended)
CUSTOM_CATEGORIES = []

# Debug Settings
DEBUG = {
    'enabled': False,
    'verbose_logging': False,
    'show_api_calls': False,
    'mock_api_responses': False,
}
