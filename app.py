"""
RAG Assistant Web App - Production Ready
Secure authentication with proper session handling
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, make_response
from flask_cors import CORS
from dotenv import load_dotenv
import os
import sys
from functools import wraps
import secrets

# Load environment variables
print("Trace: Loading dotenv...")
load_dotenv()
print("Trace: Dotenv loaded.")

# Ensure data directories exist
data_dir = os.path.join(os.path.dirname(__file__), 'data')
uploads_dir = os.path.join(data_dir, 'uploads')
chroma_dir = os.path.join(data_dir, 'chroma_db')
os.makedirs(data_dir, exist_ok=True)
os.makedirs(uploads_dir, exist_ok=True)
os.makedirs(chroma_dir, exist_ok=True)
print("Trace: Data directories verified.")

# Add src folder to path
print("Trace: Adding src to sys.path...")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
print("Trace: sys.path updated.")

# Initialize Flask App from ROOT directory
print("Trace: Initializing Flask app...")
app = Flask(__name__)
print("Trace: Flask app initialized.")
app.template_folder = os.path.join(os.path.dirname(__file__), 'templates')
app.static_folder = os.path.join(os.path.dirname(__file__), 'static')
app.static_url_path = '/static'

# Configuration - CRITICAL for production security
is_production = os.getenv('ENVIRONMENT', 'development').lower() == 'production'
secret_key = os.getenv('SECRET_KEY')
if not secret_key:
    if is_production:
        raise ValueError('SECRET_KEY environment variable must be set in production')
    secret_key = 'dev-key-change-this-in-production'

app.config['SECRET_KEY'] = secret_key
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload
app.config['SESSION_COOKIE_NAME'] = 'rag_session'
app.config['SESSION_COOKIE_SECURE'] = is_production  # HTTPS only in production
app.config['SESSION_COOKIE_HTTPONLY'] = True  # No JavaScript access
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict' if is_production else 'Lax'  # Strict CSRF protection in prod
app.config['PERMANENT_SESSION_LIFETIME'] = 86400 * 7  # 7 days
app.config['SESSION_REFRESH_EACH_REQUEST'] = True  # Refresh on each request

# Enable CORS
CORS(app)

# Import database for users
print("Trace: Importing database...")
from database import db
print("Trace: Database imported.")

# ============================================================================
# LOGIN REQUIRED DECORATOR
# ============================================================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================================================
# ROUTES
# ============================================================================

# === IMPORTS FOR FEATURE MODULES ===
print("Trace: Importing RAG Assistant...")
from rag_assistant import HALFreeRAGAssistant
print("Trace: Importing Analytics...")
from analytics import ExportManager, AnalyticsReporter
print("Trace: Importing AI Services...")
from ai_services import summarizer, graph_builder, multi_llm
print("Trace: Importing Document Loader...")
from document_loader import DocumentLoader
print("Trace: All imports completed.")
import json
from datetime import datetime

# === GLOBALS ===
print("Trace: Initializing globals...")
try:
    assistant = HALFreeRAGAssistant()
    # Initialize collection on startup
    assistant.retriever.create_or_load_collection()
    print("Trace: Collection initialized.")
except Exception as e:
    print(f"Warning: Could not initialize collection: {e}")
    # Continue anyway - collection will be created when needed

doc_loader = DocumentLoader()
print("Trace: Globals initialized.")

# === CHAT/ASK API ===
@app.route('/api/ask', methods=['POST'])
def ask():
    data = request.json
    question = data.get('question')
    session_id = request.headers.get('X-Session-ID', data.get('session_id', 'default_session'))
    
    if not question:
        return jsonify({"error": "No question provided"}), 400
        
    import time
    start_time = time.time()
    
    # Get answer from RAG assistant
    result = assistant.answer_question(question)
    
    duration_ms = int((time.time() - start_time) * 1000)
    result['response_time_ms'] = duration_ms
    
    # Save to database (handle error responses safely)
    chat_id = db.add_chat(
        session_id=session_id,
        question=question,
        answer=result.get('answer', ''),
        sources=result.get('sources', []),
        confidence=result.get('confidence_score', 0.0),
        status=result.get('status', 'error'),
        response_time_ms=duration_ms
    )
    result['chat_id'] = chat_id
    
    # Track analytics (tolerate missing fields)
    db.track_query(
        query=question,
        confidence=result.get('confidence_score', 0.0),
        doc_coverage=result.get('retrieved_documents_count', 0)
    )
    
    return jsonify(result)

@app.route('/api/batch-ask', methods=['POST'])
def batch_ask():
    data = request.json
    questions = data.get('questions', [])
    results = assistant.batch_answer(questions)
    return jsonify({"results": results})

# === DOCUMENTS API ===
@app.route('/api/documents', methods=['GET'])
def list_documents():
    docs = db.get_all_documents()
    formatted_docs = []
    for d in docs:
        formatted_docs.append({
            "filename": d['filename'],
            "file_size": d['file_size'],
            "doc_type": d['doc_type'],
            "status": "Active" if not d['is_duplicate'] else "Duplicate",
            "upload_date": d['upload_date'],
            "author": d.get('author', 'N/A')
        })
    return jsonify({"documents": formatted_docs})

@app.route('/api/upload', methods=['POST'])
def upload_document():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
    
    author = request.form.get('author', '')
    version = request.form.get('version', '')
    
    if file:
        upload_dir = os.path.join(os.path.dirname(__file__), 'data', 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, file.filename)
        
        try:
            file.save(file_path)
            
            # Ensure collection exists before adding documents
            if not assistant.retriever.collection:
                assistant.retriever.create_or_load_collection()
            
            from langchain_community.document_loaders import TextLoader, PyPDFLoader
            if file.filename.endswith('.txt'):
                loader = TextLoader(file_path, encoding='utf-8')
            elif file.filename.endswith('.pdf'):
                loader = PyPDFLoader(file_path)
            else:
                return jsonify({"status": "error", "message": "Unsupported format. Supported: .txt, .pdf"}), 400
                
            raw_docs = loader.load()
            if not raw_docs:
                return jsonify({"status": "error", "message": "Could not extract content from file"}), 400
                
            split_docs = doc_loader.split_documents(raw_docs)
            
            if not split_docs:
                return jsonify({"status": "error", "message": "No content chunks created from document"}), 400
            
            assistant.retriever.add_documents(split_docs)
            
            db.add_document(
                filename=file.filename,
                source=file.filename,
                author=author,
                version=version,
                doc_type=file.filename.split('.')[-1],
                file_size=os.path.getsize(file_path),
                chunk_count=len(split_docs)
            )
            
            return jsonify({
                "status": "success", 
                "message": f"Document {file.filename} uploaded and processed successfully",
                "chunks": len(split_docs)
            })
        except Exception as e:
            import traceback
            error_msg = str(e)
            print(f"Upload error: {error_msg}")
            print(traceback.format_exc())
            return jsonify({"status": "error", "message": f"Error processing file: {error_msg}"}), 500

@app.route('/api/check-duplicates', methods=['POST'])
def check_duplicates():
    from ai_services import duplicate_detector
    docs = db.get_all_documents()
    duplicates = duplicate_detector.find_duplicates(docs)
    for doc1, doc2, sim in duplicates:
        db.mark_duplicate(doc2, doc1)
    
    return jsonify({
        "total_documents": len(docs),
        "duplicates_found": len(duplicates),
        "duplicates": [{"doc1": d[0], "doc2": d[1], "similarity": d[2]} for d in duplicates]
    })

@app.route('/api/clear-collection', methods=['POST'])
def clear_collection():
    assistant.retriever.clear_collection()
    return jsonify({"status": "success", "message": "Collection cleared"})

@app.route('/api/document/<doc_name>', methods=['DELETE'])
def delete_document(doc_name):
    # Delete from vector DB
    assistant.retriever.delete_document(doc_name)
    
    # Delete from filesystem
    upload_path = os.path.join(os.path.dirname(__file__), 'data', 'uploads', doc_name)
    if os.path.exists(upload_path):
        os.remove(upload_path)
        
    # Delete from metadata DB
    db.delete_document(doc_name)
    
    return jsonify({"status": "success", "message": f"Deleted {doc_name}"})

# === ANALYTICS API ===
@app.route('/api/analytics/performance', methods=['GET'])
def analytics_performance():
    metrics = db.get_performance_metrics()
    return jsonify(metrics)

@app.route('/api/analytics/coverage', methods=['GET'])
def analytics_coverage():
    docs = db.get_all_documents()
    history = db.get_chat_history("global", limit=100) 
    report = AnalyticsReporter.generate_coverage_report(docs, history)
    return jsonify(report)

@app.route('/api/feedback-stats', methods=['GET'])
def feedback_stats():
    stats = db.get_feedback_stats()
    return jsonify(stats)

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    data = request.json
    chat_id = data.get('chat_id')
    helpful = data.get('helpful')
    rating = data.get('rating', 0)
    feedback_text = data.get('feedback_text', '')
    
    fid = db.add_feedback(chat_id, helpful, rating, feedback_text)
    return jsonify({"status": "success", "feedback_id": fid})

# === HISTORY API ===
@app.route('/api/chat-history/<session_id>', methods=['GET'])
def chat_history_api(session_id):
    history = db.get_chat_history(session_id)
    return jsonify({"history": history})

@app.route('/api/summarize/<session_id>', methods=['POST'])
def summarize_conversation(session_id):
    history = db.get_chat_history(session_id)
    if not history:
        return jsonify({"error": "No history found"}), 404
        
    summary, topics = summarizer.summarize_conversation(history)
    db.add_summary(session_id, summary, topics)
    return jsonify({"summary": summary, "key_topics": topics})

# === EXPORT API ===
@app.route('/api/export/<session_id>/<fmt>', methods=['GET'])
def export_conversation(session_id, fmt):
    history = db.get_chat_history(session_id)
    if not history:
        return jsonify({"error": "No history to export"}), 404
        
    if fmt == 'markdown':
        content = ExportManager.export_to_markdown(history)
        return jsonify({"content": content})
    elif fmt == 'json':
        content = ExportManager.export_to_json(history)
        return jsonify({"content": content})
    elif fmt == 'csv':
        content = ExportManager.export_to_csv(history)
        return jsonify({"content": content})
    elif fmt == 'pdf':
        pdf_bytes = ExportManager.export_to_pdf(history)
        return (pdf_bytes, 200, {'Content-Type': 'application/pdf', 'Content-Disposition': 'attachment; filename="conversation.pdf"'})
    else:
        return jsonify({"error": "Invalid format"}), 400

# === SETTINGS API ===
@app.route('/api/llm/models', methods=['GET'])
def llm_models():
    provider = request.args.get('provider', 'openai')
    models = multi_llm.get_available_models(provider)
    return jsonify({"models": models})

@app.route('/api/llm/switch', methods=['POST'])
def switch_llm():
    data = request.json
    provider = data.get('provider', 'openai')
    model = data.get('model')
    if multi_llm.switch_model(provider, model):
        # Update assistant model as well
        assistant.llm.model_name = model
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "Failed to switch model"}), 400

@app.route('/api/knowledge-graph', methods=['POST'])
def build_knowledge_graph():
    docs = db.get_all_documents()
    # We need content which isn't in DB usually. 
    # For now extract from what we have or sample
    report = graph_builder.build_graph(docs)
    return jsonify(report)

# === SUGGESTIONS API ===
@app.route('/api/suggestions', methods=['GET'])
def suggestions():
    prefix = request.args.get('prefix', '')
    from advanced_retrieval import query_suggestions
    # Populate from history if empty
    if not query_suggestions._cache:
        history = db.get_chat_history("global", limit=100)
        for h in history:
            query_suggestions.add_query(h['question'])
            
    suggs = query_suggestions.get_suggestions(prefix)
    return jsonify({"suggestions": suggs})

# === ABOUT API ===
@app.route('/api/about', methods=['GET'])
def about_api():
    return jsonify({
        "team": [
            {"name": "Munuganda Sai Kireeti", "role": "Project Lead & Full Stack Developer"},
            {"name": "Bodhankar Akanksha", "role": "AI/ML Specialist & Full stack Developer"}
        ],
        "mission": "Innovating AI with Responsibility"
    })

# === DARK MODE (handled client-side, no backend needed) ===

@app.route('/')
def index():
    # Check if user is logged in
    print(f"DEBUG: Session keys: {list(session.keys())}")
    print(f"DEBUG: Username in session: {'username' in session}")
    
    if 'username' not in session:
        print("DEBUG: Redirecting to get-started")
        return redirect(url_for('get_started'))
    
    # User is logged in, show dashboard
    print("DEBUG: Showing dashboard to logged in user")
    user = {'username': session['username']}
    return render_template('index.html', user=user)

@app.route('/get-started')
def get_started():
    return render_template('get_started.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            return render_template('login.html', error='Username and password required')
        
        # Verify user credentials
        if db.verify_password(username, password):
            user_data = db.get_user_by_username(username)
            if user_data:
                # Create session - explicitly set session as permanent
                session.permanent = True
                session['user_id'] = str(user_data['id'])
                session['username'] = user_data['username']
                db.update_last_login(user_data['id'])
                
                # Ensure response has Set-Cookie header
                resp = make_response(redirect(url_for('index')))
                return resp
        
        return render_template('auth.html', error='Invalid username or password', active_tab='login')
    
    return render_template('auth.html', active_tab='login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        # Validation
        if not all([username, email, password, confirm_password]):
            return render_template('auth.html', error='All fields required', active_tab='signup')
        
        if password != confirm_password:
            return render_template('auth.html', error='Passwords do not match', active_tab='signup')
        
        if len(password) < 6:
            return render_template('auth.html', error='Password must be at least 6 characters', active_tab='signup')
        
        # Check if user already exists
        if db.get_user_by_username(username):
            return render_template('auth.html', error='Username already exists', active_tab='signup')
        
        # Create user
        try:
            user_id = db.create_user(username, email, password)
            if user_id:
                # Create session - explicitly set session as permanent
                session.permanent = True
                session['user_id'] = str(user_id)
                session['username'] = username
                
                # Ensure response has Set-Cookie header
                resp = make_response(redirect(url_for('index')))
                return resp
            else:
                return render_template('auth.html', error='Error creating account', active_tab='signup')
        except Exception as e:
            return render_template('auth.html', error=f'Error creating account: {str(e)}', active_tab='signup')
    
    return render_template('auth.html', active_tab='signup')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'RAG Assistant API'})

@app.route('/api/info')
def api_info():
    # Merge assistant info with generic info
    try:
        info = assistant.get_assistant_info()
    except Exception as e:
        info = {
            "name": "Hallucination-Free RAG Assistant",
            "description": "An AI assistant that grounds responses in retrieved documents",
            "llm_model": "gpt-3.5-turbo",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
            "collection_stats": {"status": "Error", "error": str(e)}
        }
    
    info.update({
        'user': session.get('username', 'Guest'),
        'message': 'Welcome to RAG Assistant',
        'features': ['Q&A', 'Documents', 'Analytics', 'History', 'Export', 'Settings', 'About Us']
    })
    return jsonify(info)

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Server error'}), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print(" RAG Assistant - Production Ready")
    print("="*60)
    print(f"\n Environment: {os.getenv('ENVIRONMENT', 'development').upper()}")
    print("\n Starting Flask Web Server...\n")
    print(" Access the application at:")
    print("   http://localhost:5000/\n")
    print(" First time? Create an account on the login page")
    print(" Login required for dashboard access\n")
    print("To stop the server: Press Ctrl+C\n")
    print("="*60 + "\n")
    
    # Run the app - debug only in development
    app.run(
        debug=not is_production,
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        use_reloader=not is_production
    )
