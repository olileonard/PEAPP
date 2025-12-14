// Global state
let currentQuiz = {
    questions: [],
    currentIndex: 0,
    score: 0,
    startTime: null,
    topicIds: []
};

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    showDashboard();
});

// Navigation
function showDashboard() {
    hideAllSections();
    document.getElementById('dashboard').classList.add('active');
    loadStats();
}

function showTopics() {
    hideAllSections();
    document.getElementById('topics-section').classList.add('active');
    loadTopics();
}

function showQuiz() {
    hideAllSections();
    document.getElementById('quiz-section').classList.add('active');
}

function showResults() {
    hideAllSections();
    document.getElementById('results-section').classList.add('active');
}

function hideAllSections() {
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
}

// Loading
function showLoading() {
    document.getElementById('loading-overlay').classList.add('active');
}

function hideLoading() {
    document.getElementById('loading-overlay').classList.remove('active');
}

// API calls
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    const response = await fetch(`/api/${endpoint}`, options);
    return await response.json();
}

// Load stats
async function loadStats() {
    try {
        const stats = await apiCall('stats');
        
        document.getElementById('total-answered').textContent = stats.total_answered;
        document.getElementById('accuracy').textContent = `${stats.accuracy.toFixed(1)}%`;
        document.getElementById('topics-started').textContent = stats.topics_started;
        document.getElementById('streak').textContent = stats.current_streak;
        
        // Animate numbers
        animateValue('total-answered', 0, stats.total_answered, 1000);
        animateValue('topics-started', 0, stats.topics_started, 1000);
        animateValue('streak', 0, stats.current_streak, 1000);
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Animate number
function animateValue(id, start, end, duration) {
    const element = document.getElementById(id);
    const range = end - start;
    const increment = range / (duration / 16);
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            current = end;
            clearInterval(timer);
        }
        element.textContent = Math.round(current);
    }, 16);
}

// Load topics
async function loadTopics() {
    showLoading();
    try {
        const topics = await apiCall('topics');
        
        // Group by category
        const categorized = {};
        topics.forEach(topic => {
            if (!categorized[topic.category]) {
                categorized[topic.category] = [];
            }
            categorized[topic.category].push(topic);
        });
        
        // Render
        const container = document.getElementById('topics-container');
        container.innerHTML = '';
        
        for (const [category, categoryTopics] of Object.entries(categorized)) {
            const categoryDiv = document.createElement('div');
            categoryDiv.className = 'topic-category';
            
            categoryDiv.innerHTML = `
                <h3 class="category-title">${category}</h3>
                <div class="topic-grid" id="category-${category.replace(/\s+/g, '-')}"></div>
            `;
            
            container.appendChild(categoryDiv);
            
            const grid = categoryDiv.querySelector('.topic-grid');
            categoryTopics.forEach(topic => {
                const card = createTopicCard(topic);
                grid.appendChild(card);
            });
        }
    } catch (error) {
        console.error('Error loading topics:', error);
    } finally {
        hideLoading();
    }
}

// Create topic card
function createTopicCard(topic) {
    const card = document.createElement('div');
    card.className = 'topic-card';
    
    const masteryColor = getMasteryColor(topic.mastery_level);
    
    card.innerHTML = `
        <div class="topic-name">${topic.name}</div>
        <div class="topic-description">${topic.description}</div>
        <div class="topic-stats">
            <div class="topic-stat">
                <span class="topic-stat-label">Mastery</span>
                <span class="topic-stat-value" style="color: ${masteryColor}">${topic.mastery_level.toFixed(0)}%</span>
            </div>
            <div class="topic-stat">
                <span class="topic-stat-label">Accuracy</span>
                <span class="topic-stat-value">${topic.accuracy.toFixed(0)}%</span>
            </div>
            <div class="topic-stat">
                <span class="topic-stat-label">Attempts</span>
                <span class="topic-stat-value">${topic.attempts}</span>
            </div>
        </div>
        <button class="topic-btn" onclick="startTopicQuiz(${topic.id})">Practice This Topic</button>
    `;
    
    return card;
}

function getMasteryColor(mastery) {
    if (mastery >= 80) return '#06D6A0';
    if (mastery >= 60) return '#F7B801';
    if (mastery >= 40) return '#FF6B35';
    return '#EF476F';
}

// Quick practice
async function quickPractice() {
    showLoading();
    try {
        const topics = await apiCall('topics');
        
        if (topics.length === 0) {
            alert('No topics available!');
            return;
        }
        
        // Select 3 random topics
        const shuffled = topics.sort(() => 0.5 - Math.random());
        const selected = shuffled.slice(0, Math.min(3, topics.length));
        
        await startQuizWithTopics(selected.map(t => t.id));
    } catch (error) {
        console.error('Error starting quick practice:', error);
        alert('Error starting quiz. Please try again.');
    } finally {
        hideLoading();
    }
}

// Focus on weaknesses
async function focusWeaknesses() {
    showLoading();
    try {
        const weakTopics = await apiCall('weak-topics');
        
        if (weakTopics.length === 0) {
            alert('No weak areas identified yet! Keep practicing to build your profile.');
            hideLoading();
            return;
        }
        
        const topicIds = weakTopics.slice(0, 3).map(t => t.id);
        await startQuizWithTopics(topicIds);
    } catch (error) {
        console.error('Error loading weak topics:', error);
        alert('Error loading weak topics. Please try again.');
    } finally {
        hideLoading();
    }
}

// Due for review
async function dueReview() {
    showLoading();
    try {
        const dueTopics = await apiCall('due-topics');
        
        if (dueTopics.length === 0) {
            alert('All caught up! No topics due for review right now. Great job staying on track!');
            hideLoading();
            return;
        }
        
        const topicIds = dueTopics.map(t => t.id);
        await startQuizWithTopics(topicIds);
    } catch (error) {
        console.error('Error loading due topics:', error);
        alert('Error loading due topics. Please try again.');
    } finally {
        hideLoading();
    }
}

// Start topic quiz
async function startTopicQuiz(topicId) {
    await startQuizWithTopics([topicId]);
}

// Start quiz with topic IDs
async function startQuizWithTopics(topicIds) {
    showLoading();
    try {
        currentQuiz.questions = [];
        currentQuiz.currentIndex = 0;
        currentQuiz.score = 0;
        currentQuiz.startTime = Date.now();
        currentQuiz.topicIds = topicIds;
        
        // Load questions for each topic
        for (const topicId of topicIds) {
            const questions = await apiCall(`topics/${topicId}/questions?count=3`);
            currentQuiz.questions.push(...questions);
        }
        
        // Shuffle questions
        currentQuiz.questions.sort(() => 0.5 - Math.random());
        
        if (currentQuiz.questions.length === 0) {
            alert('No questions available. Please try again later.');
            return;
        }
        
        showQuiz();
        displayQuestion();
    } catch (error) {
        console.error('Error starting quiz:', error);
        alert('Error loading questions. Please try again.');
    } finally {
        hideLoading();
    }
}

// Display question
function displayQuestion() {
    const question = currentQuiz.questions[currentQuiz.currentIndex];
    const totalQuestions = currentQuiz.questions.length;
    
    // Update progress
    document.getElementById('question-progress').textContent = 
        `Question ${currentQuiz.currentIndex + 1} of ${totalQuestions}`;
    
    const progressPercent = ((currentQuiz.currentIndex + 1) / totalQuestions) * 100;
    document.getElementById('progress-fill').style.width = `${progressPercent}%`;
    
    // Update difficulty
    document.getElementById('question-difficulty').textContent = 
        question.difficulty.charAt(0).toUpperCase() + question.difficulty.slice(1);
    
    // Update question text
    document.getElementById('question-text').textContent = question.question;
    
    // Display answer options based on type
    const optionsContainer = document.getElementById('answer-options');
    optionsContainer.innerHTML = '';
    
    if (question.type === 'multiple_choice') {
        question.options.forEach(option => {
            const optionDiv = document.createElement('div');
            optionDiv.className = 'answer-option';
            optionDiv.textContent = option;
            optionDiv.onclick = () => selectOption(optionDiv, option);
            optionsContainer.appendChild(optionDiv);
        });
        
        document.getElementById('submit-btn').style.display = 'none';
    } else if (question.type === 'true_false') {
        ['True', 'False'].forEach(option => {
            const optionDiv = document.createElement('div');
            optionDiv.className = 'answer-option';
            optionDiv.textContent = option;
            optionDiv.onclick = () => selectOption(optionDiv, option);
            optionsContainer.appendChild(optionDiv);
        });
        
        document.getElementById('submit-btn').style.display = 'none';
    } else {
        // Text input for fill_blank or short_answer
        const input = document.createElement('input');
        input.type = 'text';
        input.className = 'answer-input';
        input.placeholder = 'Type your answer here...';
        input.id = 'text-answer';
        optionsContainer.appendChild(input);
        
        document.getElementById('submit-btn').style.display = 'block';
    }
}

// Select option
function selectOption(element, answer) {
    // Deselect all
    document.querySelectorAll('.answer-option').forEach(opt => {
        opt.classList.remove('selected');
    });
    
    // Select clicked
    element.classList.add('selected');
    
    // Auto-submit for multiple choice and true/false
    setTimeout(() => {
        currentQuiz.selectedAnswer = answer;
        submitAnswer();
    }, 300);
}

// Submit answer
async function submitAnswer() {
    const question = currentQuiz.questions[currentQuiz.currentIndex];
    let userAnswer = currentQuiz.selectedAnswer;
    
    // Get answer from text input if applicable
    if (!userAnswer) {
        const textInput = document.getElementById('text-answer');
        if (textInput) {
            userAnswer = textInput.value.trim();
        }
    }
    
    if (!userAnswer) {
        alert('Please provide an answer!');
        return;
    }
    
    showLoading();
    
    try {
        const timeTaken = Math.floor((Date.now() - currentQuiz.startTime) / 1000);
        
        const result = await apiCall('answer', 'POST', {
            question_id: question.id,
            topic_id: question.topic_id,
            answer: userAnswer,
            correct_answer: question.correct_answer,
            question: question.question,
            time_taken: timeTaken
        });
        
        if (result.is_correct) {
            currentQuiz.score++;
        }
        
        // Show feedback
        showFeedback(result.is_correct, result.feedback);
    } catch (error) {
        console.error('Error submitting answer:', error);
        alert('Error submitting answer. Please try again.');
    } finally {
        hideLoading();
        currentQuiz.selectedAnswer = null;
    }
}

// Show feedback modal
function showFeedback(isCorrect, feedbackText) {
    const modal = document.getElementById('feedback-modal');
    const header = document.getElementById('feedback-header');
    const icon = document.getElementById('feedback-icon');
    const title = document.getElementById('feedback-title');
    const text = document.getElementById('feedback-text');
    
    if (isCorrect) {
        header.className = 'feedback-header correct';
        icon.textContent = '✓';
        title.textContent = 'Correct!';
    } else {
        header.className = 'feedback-header incorrect';
        icon.textContent = '✗';
        title.textContent = 'Incorrect';
    }
    
    text.textContent = feedbackText;
    modal.classList.add('active');
}

// Next question
function nextQuestion() {
    document.getElementById('feedback-modal').classList.remove('active');
    
    currentQuiz.currentIndex++;
    
    if (currentQuiz.currentIndex < currentQuiz.questions.length) {
        displayQuestion();
        currentQuiz.startTime = Date.now();
    } else {
        displayResults();
    }
}

// Display results
function displayResults() {
    const totalQuestions = currentQuiz.questions.length;
    const accuracy = (currentQuiz.score / totalQuestions) * 100;
    
    document.getElementById('final-score').textContent = 
        `${currentQuiz.score}/${totalQuestions}`;
    document.getElementById('final-accuracy').textContent = 
        `${accuracy.toFixed(1)}%`;
    
    let message = '';
    if (accuracy >= 80) {
        message = '🌟 Excellent work! You\'re mastering this content!';
    } else if (accuracy >= 60) {
        message = '👍 Good effort! Keep practicing to improve further.';
    } else {
        message = '💪 Don\'t give up! Review the material and try again.';
    }
    
    document.getElementById('results-message').textContent = message;
    
    showResults();
}

// Retry quiz
async function retryQuiz() {
    await startQuizWithTopics(currentQuiz.topicIds);
}

// Exit quiz
function exitQuiz() {
    if (confirm('Are you sure you want to exit this quiz? Your progress will be lost.')) {
        showDashboard();
    }
}

// Utility: Format time
function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}
