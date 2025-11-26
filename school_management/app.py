from flask import Flask, render_template, redirect, url_for, request, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///school.db'
db = SQLAlchemy(app)

# ---------- MODELS ----------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20))  # admin, teacher, parent

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    grade = db.Column(db.String(10))
    parent_contact = db.Column(db.String(15))
    maths = db.Column(db.Float)
    science = db.Column(db.Float)
    kannada = db.Column(db.Float)
    english = db.Column(db.Float)
    hindi = db.Column(db.Float)
    social_science = db.Column(db.Float)
    attendance = db.Column(db.Float)  # as percentage or number of days

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    subject = db.Column(db.String(50))
    phone = db.Column(db.String(15))
    classes_taught = db.Column(db.String(30))  # Example: "8,9,10" or "8th,9th"
    qualification = db.Column(db.String(100))

class Notice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    level = db.Column(db.String(20), default="normal")  # normal, important, urgent

# ---------- ROUTES ----------
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# LOGIN
# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        selected_role = request.form.get('role')  # get role from form

        user = User.query.filter_by(username=username).first()

        if user is None:
            flash("Invalid username", "danger")
            return render_template('login.html')

        if not check_password_hash(user.password, password):
            flash("Invalid password", "danger")
            return render_template('login.html')

        if user.role != selected_role:
            flash("User role does not match selected role", "danger")
            return render_template('login.html')

        # Successful login
        session['user_id'] = user.id
        session['role'] = user.role
        return redirect(url_for('dashboard'))

    return render_template('login.html')


# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', role=session['role'])

# STUDENTS
@app.route('/students')
def students():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('students.html', students=Student.query.all())

@app.route('/add_student', methods=['GET', 'POST'])
def add_student():
    if 'user_id' not in session or session['role'] != 'admin':
        flash("Only admin can add students!", "danger")
        return redirect(url_for('students'))
    if request.method == 'POST':
        new_student = Student(
            name=request.form['name'],
            grade=request.form['grade'],
            parent_contact=request.form['parent_contact'],
            maths=float(request.form['maths']),
            science=float(request.form['science']),
            kannada=float(request.form['kannada']),
            english=float(request.form['english']),
            hindi=float(request.form['hindi']),
            social_science=float(request.form['social_science']),
            attendance=float(request.form['attendance'])
        )
        db.session.add(new_student)
        db.session.commit()
        return redirect(url_for('students'))
    return render_template('add_student.html')
@app.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        student.name = request.form['name']
        student.grade = request.form['grade']
        student.parent_contact = request.form['parent_contact']
        student.maths = float(request.form['maths'])
        student.science = float(request.form['science'])
        student.kannada = float(request.form['kannada'])
        student.english = float(request.form['english'])
        student.hindi = float(request.form['hindi'])
        student.social_science = float(request.form['social_science'])
        student.attendance = float(request.form['attendance'])
        db.session.commit()
        flash('Student updated successfully!', 'success')
        return redirect(url_for('students'))
    return render_template('edit_student.html', student=student)


@app.route('/delete_student/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash('Student removed successfully!', 'success')
    return redirect(url_for('students'))


# TEACHERS
@app.route('/teachers')
def teachers():
    return render_template('teachers.html', teachers=Teacher.query.all())

@app.route('/add_teacher', methods=['GET', 'POST'])
def add_teacher():
    if 'user_id' not in session or session['role'] != 'admin':
        flash("Only admin can add teachers!", "danger")
        return redirect(url_for('teachers'))
    if request.method == 'POST':
        new_teacher = Teacher(
            name=request.form['name'],
            subject=request.form['subject'],
            phone=request.form['phone'],
            classes_taught=request.form['classes_taught'],
            qualification=request.form['qualification']
        )
        db.session.add(new_teacher)
        db.session.commit()
        return redirect(url_for('teachers'))
    return render_template('add_teacher.html')
@app.route('/edit_teacher/<int:teacher_id>', methods=['GET', 'POST'])
def edit_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    if request.method == 'POST':
        teacher.name = request.form['name']
        teacher.subject = request.form['subject']
        teacher.phone = request.form['phone']
        teacher.classes_taught = request.form['classes_taught']
        teacher.qualification = request.form['qualification']
        db.session.commit()
        flash('Teacher updated successfully!', 'success')
        return redirect(url_for('teachers'))
    return render_template('edit_teacher.html', teacher=teacher)

@app.route('/delete_teacher/<int:teacher_id>', methods=['POST'])
def delete_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    db.session.delete(teacher)
    db.session.commit()
    flash('Teacher removed successfully!', 'success')
    return redirect(url_for('teachers'))


# NOTICES
@app.route('/notices')
def notices():
    return render_template('notices.html', notices=Notice.query.all())

@app.route('/add_notice', methods=['GET', 'POST'])
def add_notice():
    if 'user_id' not in session or session['role'] not in ['admin', 'teacher']:
        flash("Only admin/teachers can post notices!", "danger")
        return redirect(url_for('notices'))
    if request.method == 'POST':
        new_notice = Notice(
            title=request.form['title'],
            description=request.form['description'],
            level=request.form.get('level', 'normal')
        )
        db.session.add(new_notice)
        db.session.commit()
        return redirect(url_for('notices'))
    return render_template('add_notice.html')


@app.route('/edit_notice/<int:notice_id>', methods=['GET', 'POST'])
def edit_notice(notice_id):
    notice = Notice.query.get_or_404(notice_id)
    if 'user_id' not in session or session['role'] not in ['admin', 'teacher']:
        flash("Only admin/teachers can edit notices!", "danger")
        return redirect(url_for('notices'))
    if request.method == 'POST':
        notice.title = request.form['title']
        notice.description = request.form['description']
        notice.level = request.form.get('level', 'normal')
        db.session.commit()
        flash('Notice updated successfully!', 'success')
        return redirect(url_for('notices'))
    return render_template('edit_notice.html', notice=notice)

@app.route('/delete_notice/<int:notice_id>', methods=['POST'])
def delete_notice(notice_id):
    notice = Notice.query.get_or_404(notice_id)
    if 'user_id' not in session or session['role'] not in ['admin', 'teacher']:
        flash("Only admin/teachers can delete notices!", "danger")
        return redirect(url_for('notices'))
    db.session.delete(notice)
    db.session.commit()
    flash('Notice removed successfully!', 'success')
    return redirect(url_for('notices'))

# ---------- INIT DB ----------
with app.app_context():
    db.create_all()
    # Add admin
    if not User.query.filter_by(username="admin").first():
        admin = User(
            username="admin",
            password=generate_password_hash("admin123"),
            role="admin"
        )
        db.session.add(admin)
    # Add principal
    if not User.query.filter_by(username="principal").first():
        principal = User(
            username="principal",
            password=generate_password_hash("principal123"),
            role="principal"
        )
        db.session.add(principal)
    # Add teacher
    if not User.query.filter_by(username="teacher").first():
        teacher = User(
            username="teacher",
            password=generate_password_hash("teacher123"),
            role="teacher"
        )
        db.session.add(teacher)
    # Add parent
    if not User.query.filter_by(username="parent").first():
        parent = User(
            username="parent",
            password=generate_password_hash("parent123"),
            role="parent"
        )
        db.session.add(parent)
    db.session.commit()


if __name__ == '__main__':
    app.run(debug=True)
