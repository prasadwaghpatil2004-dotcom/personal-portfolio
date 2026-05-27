import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import db, Project, User, Message

app = Flask(__name__)

# Security key needed to run sessions, flash alerts, and forms securely
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'super-secret-dev-key-12345')

# 1. Locate the exact directory path where app.py is sitting on your machine
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Force the database file to be built directly inside that project folder path
DATABASE_URL = os.environ.get('DATABASE_URL', f'sqlite:///{os.path.join(BASE_DIR, "portfolio.db")}')
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Connect our database engine to our Flask app configuration
db.init_app(app)

with app.app_context():
    # Builds the portfolio database tables automatically on launch
    db.create_all()
    
    # 1. Auto-generate default projects if database is empty on first run
    if not Project.query.first():
        sample_project = Project(
            title="AI Chatbot Agent",
            description="An intelligent AI assistant built using Python, LangChain, and Flask to automate data queries.",
            technologies="Python, Flask, LangChain, OpenAI API",
            image_url="https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=600&auto=format&fit=crop",
            github_link="https://github.com",
            live_demo_link="#"
        )
        db.session.add(sample_project)
        db.session.commit()

    # 2. Auto-generate your secure Admin login profile if it doesn't exist yet
    if not User.query.filter_by(username="admin").first():
        admin_user = User(username="admin")
        admin_user.set_password("Admin@2026")  # Feel free to change this default password!
        db.session.add(admin_user)
        db.session.commit()

# ==========================================
# PUBLIC SITE VISITOR ROUTES
# ==========================================

@app.route('/')
def home():
    """Queries all project rows from SQLite and displays them on the home screen grid."""
    projects = Project.query.all()
    return render_template('index.html', projects=projects)

@app.route('/project/<int:project_id>')
def project_detail(project_id):
    """Dynamic deep-dive route for a single featured workspace piece."""
    project = Project.query.get_or_404(project_id)
    return render_template('project_detail.html', project=project)

@app.route('/contact', methods=['POST'])
def contact():
    """Processes recruiter details and commits them straight into the Message database table."""
    name = request.form.get('name')
    email = request.form.get('email')
    message = request.form.get('message')
    
    # Pack parameters into a model row entry object
    new_message = Message(name=name, email=email, message_text=message)
    
    # Save the object row directly to our portfolio database
    db.session.add(new_message)
    db.session.commit()
    
    flash("Thank you! Your message has been saved straight to my admin inbox.", "success")
    return redirect(url_for('home'))

# ==========================================
# ADMINISTRATIVE CONTROL ROUTING MODULES
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Validates password hashes to authenticate administrative portal access."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['admin_logged_in'] = True
            flash("Welcome back, Chief!", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials, please try again.", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Clears user session tokens and routes back to public index views."""
    session.pop('admin_logged_in', None)
    return redirect(url_for('home'))

@app.route('/admin', methods=['GET', 'POST'])
def admin_dashboard():
    """Admin hub allowing creation of projects and real-time viewing of recruiter messages."""
    # Security Guard: Kick anyone back out who isn't explicitly logged in as admin
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        # Create a brand new project record card using values from our HTML browser dashboard form
        new_project = Project(
            title=request.form.get('title'),
            description=request.form.get('description'),
            technologies=request.form.get('technologies'),
            image_url=request.form.get('image_url') or "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=600&auto=format&fit=crop",
            github_link=request.form.get('github_link'),
            live_demo_link=request.form.get('live_demo_link')
        )
        db.session.add(new_project)
        db.session.commit()
        flash("Project added to your portfolio grid successfully!", "success")
        return redirect(url_for('home'))
        
    # Query all recruiter message logs from SQLite database to list them in the dashboard
    all_messages = Message.query.all()
    return render_template('admin.html', messages=all_messages)

@app.route('/admin/delete/<int:project_id>', methods=['POST'])
def delete_project(project_id):
    """Admin endpoint to instantly wipe specific row records out of database tables."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    flash("Project removed successfully.", "success")
    return redirect(url_for('home'))

if __name__ == '__main__':
    # Launches server locally on Port 5000 with interactive dynamic reloading active
    app.run(debug=True, port=5000)