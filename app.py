from flask import Flask, render_template, request, session, redirect, url_for, flash, jsonify
from flask_cors import CORS
from config.assessment_config import QUESTION_BANK, SCALE_ITEM_MAP, SEVERITY_THRESHOLDS
from models.user_model import User
from models.mood_model import Mood
from models.dass_model import DASS
from datetime import datetime
from functools import wraps
import google.generativeai as genai
import os
from dotenv import load_dotenv
import secrets

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)
app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(32))

# ==================== GEMINI API SETUP ====================

api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("⚠️  WARNING: GEMINI_API_KEY not found in .env file")
    print("   Create a .env file with: GEMINI_API_KEY=your_key_here")
    model = None
else:
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        print("✅ Gemini API configured successfully")
    except Exception as e:
        print(f"❌ Error configuring Gemini API: {e}")
        model = None

# ==================== IN-MEMORY STORAGE FOR CHAT ====================
# Store chat history per user
conversations = {}

# ==================== DECORATORS ====================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def interpret_score(score, thresholds):
    for low, high, label in thresholds:
        if low <= score <= high:
            return label
    return "Unknown"

# ============================================
# AUTHENTICATION ROUTES
# ============================================

@app.route("/", methods=["GET"])
def index():
    """Redirect to login if not authenticated, otherwise to dashboard"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            name = request.form.get("name")
            moodle_id = request.form.get("moodle_id")
            dob = request.form.get("dob")
            username = request.form.get("username")
            password = request.form.get("password")
            email = request.form.get("email")
            
            uid = User.create_user(name, moodle_id, dob, username, password, email)
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'error')
    
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        user = User.authenticate(username, password)
        if user:
            session['user_id'] = user['uid']
            session['username'] = user['username']
            session['name'] = user['name']
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

# ============================================
# DASHBOARD ROUTE
# ============================================

@app.route("/dashboard")
@login_required
def dashboard():
    """Main dashboard showing overview"""
    uid = session['user_id']
    today = datetime.now().date()
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    # Get today's mood
    today_mood = Mood.get_mood_for_date(uid, today)
    
    # Get latest DASS assessment
    latest_dass = DASS.get_latest_assessment(uid)
    
    # Get this month's moods
    monthly_moods = Mood.get_monthly_moods(uid, current_year, current_month)
    
    return render_template(
        'dashboard.html',
        today_mood=today_mood,
        latest_dass=latest_dass,
        monthly_moods=monthly_moods
    )

# ============================================
# THERAPIST FINDER ROUTES
# ============================================

@app.route('/therapist_finder')
def therapist_finder():
    return render_template('therapist_finder.html')

# ============================================
# MOOD TRACKING ROUTES
# ============================================

@app.route("/log-mood", methods=["GET", "POST"])
@login_required
def log_mood():
    """Log daily mood"""
    uid = session['user_id']
    today = datetime.now().date()
    
    if request.method == "POST":
        mood_value = request.form.get("mood_value")
        note = request.form.get("note", "").strip()
        
        try:
            Mood.add_mood_entry(uid, today, mood_value, note)
            flash('Mood logged successfully!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Error logging mood: {str(e)}', 'error')
    
    # Check if mood already exists for today
    existing_mood = Mood.get_mood_for_date(uid, today)
    
    return render_template(
        'log_mood.html',
        today=today,
        existing_mood=existing_mood
    )

@app.route("/monthly-report")
@login_required
def monthly_report():
    """Show monthly mood report"""
    uid = session['user_id']
    
    # Get month and year from query params, default to current
    month = int(request.args.get('month', datetime.now().month))
    year = int(request.args.get('year', datetime.now().year))
    
    # Get monthly data
    monthly_moods = Mood.get_monthly_moods(uid, year, month)
    analysis = Mood.get_monthly_analysis(uid, year, month)
    
    return render_template(
        'monthly_report.html',
        monthly_moods=monthly_moods,
        analysis=analysis,
        month=month,
        year=year
    )

# ============================================
# ASSESSMENT ROUTES
# ============================================

@app.route("/assessment")
@login_required
def mental_health_assessment():
    """Display DASS-42 assessment"""
    return render_template('assessment.html', questions=QUESTION_BANK)

@app.route("/submit-assessment", methods=["POST"])
@login_required
def submit_assessment():
    """Process DASS-42 assessment submission"""
    uid = session['user_id']
    
    # Collect responses
    responses = {}
    for item_id in QUESTION_BANK.keys():
        field_name = f"item_{item_id}"
        value = request.form.get(field_name)
        if value:
            responses[item_id] = int(value) - 1  # Convert 1-4 to 0-3 for DASS scoring
    
    # Calculate scale scores
    scores = {
        "depression": 0,
        "anxiety": 0,
        "stress": 0
    }
    
    for item_id, response in responses.items():
        if item_id in SCALE_ITEM_MAP["depressive_symptoms"]:
            scores["depression"] += response
        elif item_id in SCALE_ITEM_MAP["anxiety_symptoms"]:
            scores["anxiety"] += response
        elif item_id in SCALE_ITEM_MAP["stress_related_symptoms"]:
            scores["stress"] += response
    
    # Get interpretations
    interpretation = {
        "depression": interpret_score(scores["depression"], SEVERITY_THRESHOLDS["depressive_symptoms"]),
        "anxiety": interpret_score(scores["anxiety"], SEVERITY_THRESHOLDS["anxiety_symptoms"]),
        "stress": interpret_score(scores["stress"], SEVERITY_THRESHOLDS["stress_related_symptoms"])
    }
    
    # Save to database
    try:
        DASS.save_assessment(
            uid,
            scores["depression"],
            scores["anxiety"],
            scores["stress"]
        )
    except Exception as e:
        flash(f'Error saving assessment: {str(e)}', 'error')
    
    return render_template(
        'assessment_result.html',
        scores=scores,
        interpretation=interpretation
    )

@app.route("/assessment-history")
@login_required
def assessment_history():
    uid = session['user_id']
    assessments = DASS.get_assessment_history(uid, limit=10)
    return render_template('assessment_history.html', assessments=assessments)

@app.route('/depression-help')
def depression_help():
    return render_template('depression_help.html')

@app.route('/panic-attack-help')
def panic_attack_help():
    return render_template('panic_attack_help.html')

# ============================================
# CHATBOT ROUTES
# ============================================

@app.route('/chatbot')
@login_required
def chatbot():
    """Render the chatbot page"""
    return render_template('chatbot.html')

@app.route('/api/chat', methods=['POST'])
@login_required
def chat():
    """Handle chat messages from the chatbot"""
    try:
        if not model:
            return jsonify({
                'success': False,
                'error': 'AI model not initialized. Please check your GEMINI_API_KEY in .env file.'
            }), 500
        
        data = request.json
        user_id = session['user_id']  # Use session user_id instead of from request
        user_message = data.get('message', '').strip()
        
        # Validate input
        if not user_message:
            return jsonify({
                'success': False,
                'error': 'Message cannot be empty'
            }), 400
        
        # Initialize conversation history for new users
        if user_id not in conversations:
            conversations[user_id] = []
        
        # Get user's recent mood and assessment data for context
        latest_dass = DASS.get_latest_assessment(user_id)
        user_name = session.get('name', 'there')
        
        # Add user message to history
        conversations[user_id].append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })
        
        # ==================== SYSTEM PROMPT ====================
        system_prompt = f"""You are a compassionate and empathetic Mental Health Support AI Assistant for {user_name}.

Your role:
- Provide supportive, kind, and understanding responses
- Help users explore their feelings and emotions
- Offer practical coping strategies and self-care tips
- Encourage professional help when needed
- Never provide medical diagnoses or treatment plans
- Keep responses concise (2-4 sentences for better readability)
- Always be non-judgmental and validating

Safety Guidelines:
- If someone mentions self-harm or suicide, immediately encourage them to:
  - Contact emergency services (911 in US, 112 in India)
  - Call a crisis hotline (988 Suicide & Crisis Lifeline in US, AASRA 9820466726 in India)
  - Tell a trusted person immediately
- Remind users to seek professional help for serious concerns
- Never claim to be a replacement for professional mental health care

Tone: Warm, caring, professional, and supportive."""
        
        # Build conversation context
        conversation_text = system_prompt + "\n\n--- Conversation History ---\n"
        
        for msg in conversations[user_id]:
            role = "User" if msg['role'] == 'user' else "Assistant"
            conversation_text += f"{role}: {msg['content']}\n"
        
        conversation_text += "Assistant:"
        
        # Get response from Gemini API
        try:
            response = model.generate_content(conversation_text)
            bot_response = response.text.strip()
        except Exception as e:
            print(f"❌ Gemini API Error: {e}")
            return jsonify({
                'success': False,
                'error': f'API Error: {str(e)}'
            }), 500
        
        # Add bot response to conversation history
        conversations[user_id].append({
            'role': 'assistant',
            'content': bot_response,
            'timestamp': datetime.now().isoformat()
        })
        
        return jsonify({
            'success': True,
            'response': bot_response
        })
    
    except Exception as e:
        print(f"❌ Chat Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/clear-chat', methods=['POST'])
@login_required
def clear_chat():
    """Clear chat history for a user"""
    try:
        user_id = session['user_id']
        
        if user_id in conversations:
            conversations[user_id] = []
        
        return jsonify({'success': True, 'message': 'Chat cleared'})
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/chat-history', methods=['GET'])
@login_required
def get_chat_history():
    """Get chat history for a user"""
    try:
        user_id = session['user_id']
        history = conversations.get(user_id, [])
        
        return jsonify({
            'success': True,
            'history': history
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'Server is running',
        'api_configured': model is not None,
        'timestamp': datetime.now().isoformat()
    }), 200

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Page not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


from models.gratitude_model import Gratitude

# ============================================
# GRATITUDE JOURNAL ROUTES
# ============================================

@app.route('/gratitude-journal')
@login_required
def gratitude_journal():
    """Display gratitude journal page"""
    uid = session['user_id']  # Changed from session['uid'] to session['user_id']
    today = datetime.now().date()
    
    # Get today's entry
    today_entry = Gratitude.get_gratitude_for_date(uid, today)
    
    # Get recent entries
    recent_entries = Gratitude.get_recent_entries(uid, 10)
    
    # Get statistics
    total_entries = Gratitude.get_entry_count(uid)
    current_streak = Gratitude.get_streak(uid)
    
    return render_template('gratitude_journal.html',
                         today_entry=today_entry,
                         recent_entries=recent_entries,
                         total_entries=total_entries,
                         current_streak=current_streak,
                         today_date=today)

@app.route('/save-gratitude', methods=['POST'])
@login_required
def save_gratitude():
    """Save gratitude journal entry"""
    uid = session['user_id']  # Changed from session['uid'] to session['user_id']
    entry_date = request.form.get('entry_date')
    entry_text = request.form.get('entry_text', '').strip()
    
    # Validate entry text
    if not entry_text:
        flash('Please write something in your gratitude journal.', 'error')
        return redirect(url_for('gratitude_journal'))
    
    if len(entry_text) > 2500:
        flash('Entry is too long. Please keep it under 2500 characters.', 'error')
        return redirect(url_for('gratitude_journal'))
    
    # Parse date
    if entry_date:
        date_obj = datetime.strptime(entry_date, '%Y-%m-%d').date()
    else:
        date_obj = datetime.now().date()
    
    # Save entry
    Gratitude.add_gratitude_entry(uid, date_obj, entry_text)
    flash('Gratitude entry saved successfully!', 'success')
    
    return redirect(url_for('gratitude_journal'))

@app.route('/delete-gratitude/<date_str>', methods=['POST'])
@login_required
def delete_gratitude(date_str):
    """Delete gratitude journal entry"""
    uid = session['user_id']  # Changed from session['uid'] to session['user_id']
    
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        success = Gratitude.delete_entry(uid, date_obj)
        
        if success:
            flash('Entry deleted successfully.', 'success')
        else:
            flash('Entry not found.', 'error')
    except ValueError:
        flash('Invalid date format.', 'error')
    
    return redirect(url_for('gratitude_journal'))

# ============================================
# RUN APP
# ============================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Mental Health Tracker - Starting...")
    print("="*60)
    print(f"✅ Flask Server: http://localhost:5000")
    print(f"✅ Dashboard: http://localhost:5000/dashboard")
    print(f"✅ Chatbot: http://localhost:5000/chatbot")
    print(f"✅ API Health: http://localhost:5000/api/health")
    print("="*60)
    print("\n💡 Tips:")
    print("   - Check .env file has GEMINI_API_KEY")
    print("   - Open browser to http://localhost:5000")
    print("   - Press Ctrl+C to stop the server")
    print("   - Check terminal for error messages\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)