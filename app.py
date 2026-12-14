from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from pypdf import PdfReader
from docx import Document
from werkzeug.utils import secure_filename
from career_model import recommend_careers

app = Flask(__name__)
app.secret_key = "edupath_ai_secret_key_2026"

DATABASE = "database.db"


# Database Connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create Database Table
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            education TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS performance_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject1 INTEGER,
            subject2 INTEGER,
            subject3 INTEGER,
            subject4 INTEGER,
            subject5 INTEGER,
            total INTEGER,
            percentage REAL,
            grade TEXT,
            feedback TEXT,
            suggestion TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    conn.commit()
    conn.close()


# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        fullname = request.form['fullname']
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        education = request.form['education']

        hashed_password = generate_password_hash(password)

        conn = get_db()

        try:
            conn.execute("""
                INSERT INTO students
                (fullname, email, username, password, education)
                VALUES (?, ?, ?, ?, ?)
            """, (fullname, email, username,
                  hashed_password, education))

            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            flash("Email or Username already exists!", "error")

        finally:
            conn.close()

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_db()

        student = conn.execute(
            "SELECT * FROM students WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if student and check_password_hash(student['password'], password):

            session['student_id'] = student['id']
            session['student_name'] = student['fullname']

            return redirect(url_for('dashboard'))

        else:
            flash("Invalid username or password!", "error")

    return render_template('login.html')


# Dashboard
@app.route('/dashboard')
def dashboard():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    return render_template('dashboard.html')

# Career Recommendation
@app.route('/career', methods=['GET', 'POST'])
def career():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        education = request.form['education']
        interest = request.form['interest']
        skills = request.form['skills']
        goal = request.form['goal']

        recommendations = recommend_careers(
            interest,
            skills,
            goal
        )

        careers = [
            item['career'] for item in recommendations
        ]

        return render_template(
            'career_result.html',
            education=education,
            interest=interest,
            skills=skills,
            goal=goal,
            careers=careers,
            recommendations=recommendations
        )

    return render_template('career.html')

# Learning Roadmap
@app.route('/roadmap', methods=['GET', 'POST'])
def roadmap():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        career = request.form['career']

        roadmaps = {
            'Python Developer': [
                'Step 1: Learn Python Basics',
                'Step 2: Practice Data Structures and Algorithms',
                'Step 3: Learn Object-Oriented Programming',
                'Step 4: Learn Flask or Django',
                'Step 5: Build Python Projects',
                'Step 6: Learn Git and Deployment'
            ],

            'Web Developer': [
                'Step 1: Learn HTML',
                'Step 2: Learn CSS and Responsive Design',
                'Step 3: Learn JavaScript',
                'Step 4: Learn Frontend Framework Basics',
                'Step 5: Learn Backend and Databases',
                'Step 6: Build and Deploy Projects'
            ],

            'Data Scientist': [
                'Step 1: Learn Python',
                'Step 2: Learn Mathematics and Statistics',
                'Step 3: Learn NumPy and Pandas',
                'Step 4: Learn Data Visualization',
                'Step 5: Study Machine Learning Basics',
                'Step 6: Build Data Projects'
            ],

            'Java Developer': [
                'Step 1: Learn Java Basics',
                'Step 2: Learn OOP Concepts',
                'Step 3: Practice Collections and Exception Handling',
                'Step 4: Learn SQL and Database Connectivity',
                'Step 5: Learn Spring Boot Basics',
                'Step 6: Build Java Projects'
            ],

            'Cybersecurity': [
                'Step 1: Learn Computer and Networking Basics',
                'Step 2: Understand Operating Systems',
                'Step 3: Learn Security Fundamentals',
                'Step 4: Study Safe and Legal Security Concepts',
                'Step 5: Learn Risk Assessment',
                'Step 6: Practice in Authorized Learning Labs'
            ],

            'Cloud Computing': [
                'Step 1: Learn Networking Basics',
                'Step 2: Learn Linux Fundamentals',
                'Step 3: Understand Cloud Computing Concepts',
                'Step 4: Explore Cloud Services',
                'Step 5: Learn Cloud Security Basics',
                'Step 6: Build and Deploy a Cloud Project'
            ]
        }

        steps = roadmaps.get(career, [])

        return render_template(
            'roadmap_result.html',
            career=career,
            steps=steps
        )

    return render_template('roadmap.html')

# Interview Preparation
@app.route('/interview', methods=['GET', 'POST'])
def interview():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        category = request.form['category']

        questions = {
            'Python': [
                {
                    'question': 'What is Python?',
                    'answer': 'Python is a high-level, interpreted programming language.'
                },
                {
                    'question': 'What are Python data types?',
                    'answer': 'Common data types include int, float, string, list, tuple and dictionary.'
                },
                {
                    'question': 'What is a list in Python?',
                    'answer': 'A list is an ordered and mutable collection of elements.'
                },
                {
                    'question': 'What is a function?',
                    'answer': 'A function is a reusable block of code that performs a specific task.'
                }
            ],

            'Java': [
                {
                    'question': 'What is Java?',
                    'answer': 'Java is an object-oriented, high-level programming language.'
                },
                {
                    'question': 'What is OOP?',
                    'answer': 'OOP stands for Object-Oriented Programming.'
                },
                {
                    'question': 'What is inheritance?',
                    'answer': 'Inheritance allows one class to acquire properties and methods of another class.'
                },
                {
                    'question': 'What is JVM?',
                    'answer': 'JVM stands for Java Virtual Machine. It executes Java bytecode.'
                }
            ],

            'SQL': [
                {
                    'question': 'What is SQL?',
                    'answer': 'SQL stands for Structured Query Language.'
                },
                {
                    'question': 'What is a primary key?',
                    'answer': 'A primary key uniquely identifies each record in a table.'
                },
                {
                    'question': 'What is a foreign key?',
                    'answer': 'A foreign key connects two tables using a reference to another table.'
                },
                {
                    'question': 'What is the SELECT command?',
                    'answer': 'SELECT is used to retrieve data from a database.'
                }
            ],

            'HR': [
                {
                    'question': 'Tell me about yourself.',
                    'answer': 'Introduce your education, skills, projects and career interests.'
                },
                {
                    'question': 'What are your strengths?',
                    'answer': 'Explain your strengths with a simple real-life example.'
                },
                {
                    'question': 'Why should we hire you?',
                    'answer': 'Explain your skills, willingness to learn and ability to contribute.'
                },
                {
                    'question': 'What are your career goals?',
                    'answer': 'Describe your professional interests and future learning goals.'
                }
            ],

            'Technical': [
                {
                    'question': 'What is an operating system?',
                    'answer': 'An operating system manages computer hardware and software resources.'
                },
                {
                    'question': 'What is DBMS?',
                    'answer': 'DBMS stands for Database Management System.'
                },
                {
                    'question': 'What is networking?',
                    'answer': 'Networking connects computers and devices to share information.'
                },
                {
                    'question': 'What is cloud computing?',
                    'answer': 'Cloud computing provides computing services over the internet.'
                }
            ]
        }

        interview_questions = questions.get(category, [])

        return render_template(
            'interview_result.html',
            category=category,
            questions=interview_questions
        )

    return render_template('interview.html')

# Admission Assistant
@app.route('/admission', methods=['GET', 'POST'])
def admission():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        qualification = request.form['qualification']
        course = request.form['course']

        try:
            percentage = float(request.form['percentage'])

            if percentage < 0 or percentage > 100:
                flash("Percentage must be between 0 and 100!", "error")
                return redirect(url_for('admission'))

        except (ValueError, KeyError):
            flash("Please enter a valid percentage!", "error")
            return redirect(url_for('admission'))

        course_details = {
            'Computer Engineering': {
                'stream': 'Engineering and Computer Technology',
                'documents': [
                    '10th Marksheet',
                    '12th or Diploma Marksheet',
                    'Entrance Exam Scorecard, if required',
                    'Identity Proof',
                    'Passport-size Photographs'
                ],
                'guidance': 'Check the current engineering admission brochure and entrance exam requirements.'
            },

            'Information Technology': {
                'stream': 'Information Technology',
                'documents': [
                    '10th Marksheet',
                    '12th or Diploma Marksheet',
                    'Entrance Exam Scorecard, if required',
                    'Identity Proof',
                    'Passport-size Photographs'
                ],
                'guidance': 'Check the official admission requirements of your selected institute.'
            },

            'Artificial Intelligence': {
                'stream': 'Artificial Intelligence',
                'documents': [
                    '10th Marksheet',
                    '12th or Diploma Marksheet',
                    'Entrance Exam Scorecard, if required',
                    'Identity Proof',
                    'Passport-size Photographs'
                ],
                'guidance': 'Review the course eligibility and entrance requirements published by the institute.'
            },

            'Data Science': {
                'stream': 'Data Science',
                'documents': [
                    '10th Marksheet',
                    '12th or Diploma Marksheet',
                    'Entrance Exam Scorecard, if required',
                    'Identity Proof',
                    'Passport-size Photographs'
                ],
                'guidance': 'Check the institute website for course-specific eligibility and admission details.'
            },

            'BCA': {
                'stream': 'Computer Applications',
                'documents': [
                    '10th Marksheet',
                    '12th Marksheet',
                    'School Leaving Certificate',
                    'Identity Proof',
                    'Passport-size Photographs'
                ],
                'guidance': 'Check the university requirements for subjects and minimum qualifying marks.'
            },

            'MCA': {
                'stream': 'Computer Applications',
                'documents': [
                    '10th Marksheet',
                    '12th Marksheet',
                    'Graduation Marksheet',
                    'Entrance Exam Scorecard, if required',
                    'Identity Proof'
                ],
                'guidance': 'Check graduation subject requirements and the applicable MCA entrance process.'
            },

            'BBA': {
                'stream': 'Business Administration',
                'documents': [
                    '10th Marksheet',
                    '12th Marksheet',
                    'School Leaving Certificate',
                    'Identity Proof',
                    'Passport-size Photographs'
                ],
                'guidance': 'Check the selected college website for BBA admission criteria.'
            },

            'MBA': {
                'stream': 'Management Studies',
                'documents': [
                    '10th Marksheet',
                    '12th Marksheet',
                    'Graduation Marksheet',
                    'Entrance Exam Scorecard, if required',
                    'Identity Proof'
                ],
                'guidance': 'Check graduation eligibility and the entrance exam requirements of your chosen institute.'
            }
        }

        details = course_details.get(course)

        return render_template(
            'admission_result.html',
            qualification=qualification,
            course=course,
            percentage=percentage,
            details=details
        )

    return render_template('admission.html')

# Performance Analysis
@app.route('/performance', methods=['GET', 'POST'])
def performance():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        try:
            marks = [
                int(request.form['subject1']),
                int(request.form['subject2']),
                int(request.form['subject3']),
                int(request.form['subject4']),
                int(request.form['subject5'])
            ]

            if any(mark < 0 or mark > 100 for mark in marks):
                flash("Marks must be between 0 and 100!", "error")
                return redirect(url_for('performance'))

            total = sum(marks)
            percentage = total / 5

            if percentage >= 90:
                grade = "A+"
                feedback = "Excellent Performance!"
                suggestion = "Keep maintaining your excellent performance."

            elif percentage >= 80:
                grade = "A"
                feedback = "Very Good Performance!"
                suggestion = "Continue practicing to improve further."

            elif percentage >= 70:
                grade = "B"
                feedback = "Good Performance!"
                suggestion = "Keep working hard."

            elif percentage >= 60:
                grade = "C"
                feedback = "Average Performance!"
                suggestion = "Focus more on your studies."

            else:
                grade = "D"
                feedback = "Needs Improvement!"
                suggestion = "Practice regularly and improve your skills."

            # Save performance in database
            conn = get_db()

            conn.execute("""
                INSERT INTO performance_results
                (student_id, subject1, subject2, subject3,
                 subject4, subject5, total, percentage,
                 grade, feedback, suggestion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session['student_id'],
                marks[0],
                marks[1],
                marks[2],
                marks[3],
                marks[4],
                total,
                percentage,
                grade,
                feedback,
                suggestion
            ))

            conn.commit()
            conn.close()

            return render_template(
                'performance_result.html',
                marks=marks,
                total=total,
                percentage=percentage,
                grade=grade,
                feedback=feedback,
                suggestion=suggestion
            )

        except (ValueError, KeyError):
            flash("Please enter valid marks!", "error")
            return redirect(url_for('performance'))

    return render_template('performance.html')

# Resume Analyzer
@app.route('/resume', methods=['GET', 'POST'])
def resume():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        uploaded_file = request.files.get('resume_file')

        if not uploaded_file or uploaded_file.filename == '':
            flash("Please upload your resume!", "error")
            return redirect(url_for('resume'))

        filename = secure_filename(uploaded_file.filename)
        file_extension = filename.rsplit('.', 1)[-1].lower()

        if file_extension not in ['pdf', 'docx']:
            flash("Only PDF and DOCX files are allowed!", "error")
            return redirect(url_for('resume'))

        uploaded_file.seek(0, 2)
        file_size = uploaded_file.tell()
        uploaded_file.seek(0)

        if file_size > 5 * 1024 * 1024:
            flash("File size must be less than 5 MB!", "error")
            return redirect(url_for('resume'))

        try:
            resume_text = ""

            if file_extension == 'pdf':
                pdf_reader = PdfReader(uploaded_file)

                for page in pdf_reader.pages:
                    resume_text += page.extract_text() or ""

            elif file_extension == 'docx':
                document = Document(uploaded_file)

                for paragraph in document.paragraphs:
                    resume_text += paragraph.text + "\n"

            if not resume_text.strip():
                flash("No readable text found in this resume!", "error")
                return redirect(url_for('resume'))

            skill_list = [
                'python', 'java', 'c', 'c++', 'sql',
                'html', 'css', 'javascript', 'flask',
                'machine learning', 'data science',
                'communication', 'teamwork',
                'problem solving', 'aws', 'spring boot',
                'react', 'mysql', 'cloud computing',
                'power bi', 'excel', 'git'
            ]

            resume_lower = resume_text.lower()

            found_skills = [
                skill for skill in skill_list
                if skill in resume_lower
            ]

            suggestions = []

            if len(found_skills) < 3:
                suggestions.append(
                    "Add more relevant technical and soft skills to your resume."
                )

            if len(resume_text.split()) < 100:
                suggestions.append(
                    "Add more details about your education, projects and experience."
                )

            if not suggestions:
                suggestions.append(
                    "Good! Keep updating your resume with new skills and projects."
                )

            return render_template(
                'resume_result.html',
                filename=filename,
                found_skills=found_skills,
                suggestions=suggestions,
                word_count=len(resume_text.split())
            )

        except Exception:
            flash(
                "Unable to read this file. Please upload a valid PDF or DOCX resume.",
                "error"
            )
            return redirect(url_for('resume'))

    return render_template('resume.html')
# Logout
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('home'))


if __name__ == '__main__':

    create_table()

    app.run(debug=True)