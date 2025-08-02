from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import sqlite3
from datetime import datetime, timedelta
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import threading

# Initialize Flask app
app = Flask(__name__)

# Configure CORS to allow all origins
CORS(app, resources={r"/*": {"origins": "*"}})

# Simple configuration
app.config["SECRET_KEY"] = "your-secret-key-change-in-production"

# Database file path
DB_FILE = "/tmp/email_marketing.db"

# Thread lock for database operations
db_lock = threading.Lock()

def init_database():
    """Initialize SQLite database with users table"""
    with db_lock:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                company TEXT,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        
        conn.commit()
        conn.close()

def get_user_by_email(email):
    """Get user by email from database"""
    with db_lock:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, email, name, company, password_hash, created_at FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return {
                "id": row[0],
                "email": row[1],
                "name": row[2],
                "company": row[3],
                "password_hash": row[4],
                "created_at": row[5]
            }
        return None

def get_user_by_id(user_id):
    """Get user by ID from database"""
    with db_lock:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, email, name, company, password_hash, created_at FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return {
                "id": row[0],
                "email": row[1],
                "name": row[2],
                "company": row[3],
                "password_hash": row[4],
                "created_at": row[5]
            }
        return None

def create_user(email, name, company, password_hash):
    """Create new user in database"""
    with db_lock:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        created_at = datetime.utcnow().isoformat()
        
        cursor.execute("""
            INSERT INTO users (email, name, company, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (email, name, company, password_hash, created_at))
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {
            "id": user_id,
            "email": email,
            "name": name,
            "company": company,
            "created_at": created_at
        }

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"message": "Token is missing"}), 401
        
        try:
            if token.startswith("Bearer "):
                token = token[7:]
            data = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            current_user_id = data["user_id"]
        except:
            return jsonify({"message": "Token is invalid"}), 401
        
        return f(current_user_id, *args, **kwargs)
    return decorated

# Initialize database on startup
init_database()

@app.route("/api/health")
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.utcnow().isoformat()})

@app.route("/api/auth/register", methods=["POST"])
def register():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"message": "No data provided"}), 400
        
        email = data.get("email")
        password = data.get("password")
        name = data.get("name", "")
        company = data.get("company", "")
        
        if not email or not password:
            return jsonify({"message": "Email and password are required"}), 400
        
        # Check if user already exists
        existing_user = get_user_by_email(email)
        if existing_user:
            return jsonify({"message": "Email already exists"}), 400
        
        # Create password hash
        password_hash = generate_password_hash(password)
        
        # Create user in database
        user = create_user(email, name, company, password_hash)
        
        # Generate JWT token
        token = jwt.encode({
            "user_id": user["id"],
            "email": user["email"],
            "exp": datetime.utcnow() + timedelta(days=30)
        }, app.config["SECRET_KEY"], algorithm="HS256")
        
        return jsonify({
            "success": True,
            "message": "User registered successfully",
            "token": token,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "company": user["company"],
                "created_at": user["created_at"]
            }
        }), 201
        
    except Exception as e:
        return jsonify({"message": f"Registration failed: {str(e)}"}), 500

@app.route("/api/auth/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"message": "No data provided"}), 400
        
        email = data.get("email")
        password = data.get("password")
        
        if not email or not password:
            return jsonify({"message": "Email and password are required"}), 400
        
        # Find user in database
        user = get_user_by_email(email)
        if not user:
            return jsonify({"message": "Invalid credentials"}), 401
        
        # Check password
        if not check_password_hash(user["password_hash"], password):
            return jsonify({"message": "Invalid credentials"}), 401
        
        # Generate JWT token
        token = jwt.encode({
            "user_id": user["id"],
            "email": user["email"],
            "exp": datetime.utcnow() + timedelta(days=30)
        }, app.config["SECRET_KEY"], algorithm="HS256")
        
        return jsonify({
            "success": True,
            "message": "Login successful",
            "token": token,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "company": user["company"],
                "created_at": user["created_at"]
            }
        })
        
    except Exception as e:
        return jsonify({"message": f"Login failed: {str(e)}"}), 500

@app.route("/api/auth/me", methods=["GET"])
@token_required
def get_current_user(current_user_id):
    try:
        user = get_user_by_id(current_user_id)
        
        if not user:
            return jsonify({"message": "User not found"}), 404
        
        return jsonify({
            "success": True,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "company": user["company"],
                "created_at": user["created_at"]
            }
        })
        
    except Exception as e:
        return jsonify({"message": f"Failed to get user: {str(e)}"}), 500

@app.route("/api/dashboard/stats")
@token_required
def dashboard_stats(current_user_id):
    return jsonify({
        "total_contacts": 1250,
        "total_campaigns": 45,
        "open_rate": 24.5,
        "click_rate": 3.2,
        "recent_campaigns": [
            {"name": "Welcome Series", "sent": 150, "opened": 45, "clicked": 8},
            {"name": "Product Launch", "sent": 500, "opened": 125, "clicked": 25}
        ]
    })

# Mock endpoints for frontend compatibility
@app.route("/api/contacts", methods=["GET", "POST"])
@token_required
def contacts(current_user_id):
    if request.method == "POST":
        return jsonify({"success": True, "message": "Contact created"}), 201
    return jsonify({"contacts": [], "total": 0})

@app.route("/api/campaigns", methods=["GET", "POST"])
@token_required
def campaigns(current_user_id):
    if request.method == "POST":
        return jsonify({"success": True, "message": "Campaign created"}), 201
    return jsonify({"campaigns": [], "total": 0})

@app.route("/api/templates", methods=["GET", "POST"])
@token_required
def templates(current_user_id):
    if request.method == "POST":
        return jsonify({"success": True, "message": "Template created"}), 201
    return jsonify({"templates": [], "total": 0})

@app.route("/api/automations", methods=["GET", "POST"])
@token_required
def automations(current_user_id):
    if request.method == "POST":
        return jsonify({"success": True, "message": "Automation created"}), 201
    return jsonify({"automations": [], "total": 0})

@app.route("/api/landing-pages", methods=["GET", "POST"])
@token_required
def landing_pages(current_user_id):
    if request.method == "POST":
        return jsonify({"success": True, "message": "Landing page created"}), 201
    return jsonify({"landing_pages": [], "total": 0})

@app.route("/api/analytics/dashboard")
@token_required
def analytics_dashboard(current_user_id):
    return jsonify({
        "emails_sent": 12547,
        "emails_sent_change": 5.2,
        "open_rate": 24.3,
        "open_rate_change": 1.2,
        "click_rate": 3.8,
        "click_rate_change": 0.3,
        "unsubscribe_rate": 0.5,
        "unsubscribe_rate_change": -0.1,
        "total_contacts": 15847,
        "monthly_growth": 8.3,
        "revenue": 24747.01,
        "revenue_change": 12.0
    })

@app.route("/api/analytics/campaigns")
@token_required
def analytics_campaigns(current_user_id):
    return jsonify({
        "campaigns": [
            {"name": "Welcome Series", "sent": 150, "opened": 45, "clicked": 8, "open_rate": 30.0},
            {"name": "Product Launch", "sent": 500, "opened": 125, "clicked": 25, "open_rate": 25.0}
        ]
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

