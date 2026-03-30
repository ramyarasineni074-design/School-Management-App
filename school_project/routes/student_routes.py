from flask import Blueprint, render_template, session, redirect, url_for
from extensions import db
from utils.decorators import student_required,handle_exceptions

from models.student import Student
from models.marks import Mark
from models.subject import Subject
from models.class_model import Class

student_bp = Blueprint('student_bp', __name__, url_prefix='/student')


# ==================================================
# AUTH HELPERS
# ==================================================



def get_logged_in_student():
    user_id = session.get('user_id')
    if not user_id:
        return None

    # 🔥 FIXED: correct mapping
    return Student.query.filter_by(user_id=user_id).first()


# ==================================================
# STUDENT DASHBOARD
# ==================================================
@student_bp.route('/dashboard')
@student_required
@handle_exceptions
def student_dashboard():

    student = get_logged_in_student()
    if not student:
        return redirect(url_for('auth_bp.login'))

    # Class name
    class_name = ''
    if student.class_rel:
        class_name = student.class_rel.class_name
    # Marks
    marks = Mark.query.filter_by(student_id=student.id).all()

    subject_ids = set(mark.subject_id for mark in marks)

    total_subjects = len(subject_ids)
    total_marks = len(marks)

    # Recent marks
    recent_marks = []
    for mark in marks[-5:]:
        subject_name = mark.subject.subject_name if mark.subject else ''
        recent_marks.append({
            'subject_name': subject_name,
            'marks': mark.marks
        })

    return render_template(
        'student/dashboard.html',
        active_page='dashboard',
        student=student,
        page_title='Student Dashboard',
        page_subtitle='View your academic performance.',
        class_name=class_name,
        total_subjects=total_subjects,
        total_marks=total_marks,
        recent_marks=recent_marks
    )


# ==================================================
# STUDENT PROFILE
# ==================================================
@student_bp.route('/profile')
@student_required
@handle_exceptions
def student_profile_page():

    student = get_logged_in_student()
    if not student:
        return redirect(url_for('auth_bp.login'))

    class_name = ''
    if student.class_rel:
        class_name = student.class_rel.class_name
    return render_template(
        'student/profile.html',
        student=student,
        class_name=class_name,
        active_page='profile',
        page_title='My Profile',
        page_subtitle='View your personal details.'
    )


# ==================================================
# STUDENT MARKS PAGE
# ==================================================
@student_bp.route('/marks')
@student_required
@handle_exceptions
def student_marks_page():
   
    student = get_logged_in_student()
    if not student:
        return redirect(url_for('auth_bp.login'))

    marks = Mark.query.filter_by(student_id=student.id)\
        .order_by(Mark.id.asc()).all()

    marks_data = []

    for mark in marks:
        subject_name = mark.subject.subject_name if mark.subject else ''

        marks_data.append({
            'subject_name': subject_name,
            'marks': mark.marks
        })

    return render_template(
        'student/marks.html',
        marks=marks_data,
        active_page='marks',
        page_title='My Marks',
        page_subtitle='View your subject marks and grades.'
    )

# ==================================================
# STUDENT STATISTICS / PERFORMANCE DASHBOARD
# ==================================================
@student_bp.route('/statistics')
@student_required
@handle_exceptions
def student_statistics():
    
    student = get_logged_in_student()
    if not student:
        return redirect(url_for('auth_bp.login'))

    class_name = student.class_rel.class_name if hasattr(student, 'class_rel') and student.class_rel else ''

    marks = Mark.query.filter_by(student_id=student.id).all()

    marks_data = []
    total_marks = 0
    highest = 0
    lowest = 100
    grade_counts = {'A+': 0, 'A': 0, 'B': 0, 'C': 0, 'F': 0}

    for mark in marks:
        subject_name = mark.subject.subject_name if mark.subject else ''
        m = mark.marks
        total_marks += m
        highest = max(highest, m)
        lowest = min(lowest, m)

        if m >= 90:
            grade = 'A+'
        elif m >= 80:
            grade = 'A'
        elif m >= 70:
            grade = 'B'
        elif m >= 60:
            grade = 'C'
        else:
            grade = 'F'

        grade_counts[grade] += 1
        marks_data.append({'subject': subject_name, 'marks': m, 'grade': grade})

    count = len(marks_data)
    average = round(total_marks / count, 1) if count else 0
    if count == 0:
        highest = 0
        lowest = 0

    overall_grade = 'N/A'
    if average >= 90:
        overall_grade = 'A+'
    elif average >= 80:
        overall_grade = 'A'
    elif average >= 70:
        overall_grade = 'B'
    elif average >= 60:
        overall_grade = 'C'
    elif count > 0:
        overall_grade = 'F'

    return render_template(
        'student/statistics.html',
        student=student,
        class_name=class_name,
        marks_data=marks_data,
        average=average,
        highest=highest,
        lowest=lowest,
        overall_grade=overall_grade,
        grade_counts=grade_counts,
        total_subjects=count,
        active_page='statistics',
        page_title='My Statistics',
        page_subtitle='Detailed view of your academic performance.'
    )
