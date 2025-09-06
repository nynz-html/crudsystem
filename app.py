from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mail import Mail, Message
import os
from werkzeug.utils import secure_filename
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Database configuration
DATABASE = 'portfolio.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        conn = get_db_connection()
        conn.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

# Email configuration (optional)
app.config['MAIL_SERVER'] = 'smtp.example.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your-email@example.com'
app.config['MAIL_PASSWORD'] = 'your-email-password'
mail = Mail(app)

# Sample data (replace with your actual data)
about_data = {
    "name": "Your Name",
    "title": "Professional Title",
    "description": "A passionate professional with expertise in...",
    "skills": ["Skill 1", "Skill 2", "Skill 3", "Skill 4", "Skill 5"],
    "stats": [
        {"value": "5+", "label": "Years Experience"},
        {"value": "20+", "label": "Projects Completed"},
        {"value": "10+", "label": "Awards Won"}
    ]
}

education_data = [
    {
        "period": "2018 - 2022",
        "institution": "University Name",
        "degree": "Bachelor's Degree in Field of Study",
        "description": "Description of your education and achievements."
    },
    {
        "period": "2015 - 2018",
        "institution": "High School Name",
        "degree": "Science/Other Major",
        "description": "Description of your high school achievements."
    }
]

experience_data = [
    {
        "organization": "Organization Name",
        "position": "Position Held",
        "period": "Jan 2020 - Dec 2021",
        "description": "Detailed description of your role and achievements.",
        "responsibilities": [
            "Key responsibility or achievement",
            "Key responsibility or achievement",
            "Key responsibility or achievement"
        ]
    }
]

achievements_data = [
    {"title": "Award Name 1", "issuer": "Issuing Organization", "year": "2020", "image": "cert1.jpg"},
    {"title": "Award Name 2", "issuer": "Issuing Organization", "year": "2019", "image": "cert2.jpg"}
]

works_data = [
    {"title": "Project 1", "category": "design", "year": "2021", "image": "work1.jpg"},
    {"title": "Project 2", "category": "development", "year": "2020", "image": "work2.jpg"}
]

@app.route('/')
def index():
    return render_template('index.html', about=about_data)

@app.route('/about')
def about():
    return render_template('about.html', about=about_data)

@app.route('/education')
def education():
    return render_template('education.html', education=education_data)

@app.route('/experience')
def experience():
    return render_template('experience.html', experience=experience_data)

@app.route('/achievements')
def achievements():
    return render_template('achievements.html', achievements=achievements_data)

@app.route('/works')
def works():
    return render_template('works.html', works=works_data)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        subject = request.form['subject']
        message = request.form['message']
        
        # Save to database
        conn = get_db_connection()
        conn.execute('INSERT INTO messages (name, email, subject, message) VALUES (?, ?, ?, ?)',
                     (name, email, subject, message))
        conn.commit()
        conn.close()
        
        # Send email (optional)
        try:
            msg = Message(subject=f"New Portfolio Message: {subject}",
                          sender=email,
                          recipients=['your-email@example.com'])
            msg.body = f"From: {name} <{email}>\n\n{message}"
            mail.send(msg)
        except Exception as e:
            print(f"Error sending email: {e}")
        
        flash('Your message has been sent successfully!', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)