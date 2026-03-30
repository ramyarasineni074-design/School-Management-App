from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify,current_app
from extensions import db
from utils.decorators import teacher_required,handle_exceptions

from models.user import User
from models.teacher import Teacher
from models.student import Student
from models.subject import Subject
from models.assignment import TeacherAssignment
from models.marks import Mark
from models.class_model import Class

teacher_bp = Blueprint('teacher_bp', __name__, url_prefix='/teacher')


# ==================================================
# AUTH HELPERS
# ==================================================


def get_logged_in_teacher():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return Teacher.query.filter_by(user_id=user_id).first()


# ==================================================
# DASHBOARD (UNCHANGED)
# ==================================================
@teacher_bp.route('/dashboard')
@teacher_required
@handle_exceptions
def teacher_dashboard():
    

    teacher = get_logged_in_teacher()
    if not teacher:
        return redirect(url_for('auth_bp.login'))

    assignments = TeacherAssignment.query.filter_by(teacher_id=teacher.id).all()

    unique_class_ids = set()
    unique_subject_ids = set()
    dashboard_assignments = []

    for item in assignments:
        unique_class_ids.add(item.class_id)
        unique_subject_ids.add(item.subject_id)

        class_name = item.class_rel.class_name if item.class_rel else ''
        subject_name = item.subject.subject_name if item.subject else ''

        dashboard_assignments.append({
            'class_name': class_name,
            'subject_name': subject_name
        })

    total_students = 0
    if unique_class_ids:
        total_students = Student.query.filter(Student.class_id.in_(list(unique_class_ids))).count()

    return render_template(
        'teacher/dashboard.html',
        teacher=teacher,
        active_page='dashboard',
        total_assigned_classes=len(unique_class_ids),
        total_assigned_subjects=len(unique_subject_ids),
        total_students=total_students,
        assignments=dashboard_assignments
    )


# ==================================================
# MARKS PAGE
# ==================================================
@teacher_bp.route('/marks')
@teacher_required
@handle_exceptions
def teacher_marks_page():
    
    return render_template(
        'teacher/manage_marks.html',
        page_size=current_app.config.get('PAGE_SIZE', 5) ,
        active_page='marks',
        page_title='Manage Marks',
        page_subtitle='Enter and update student marks.'
    )


# ==================================================
# LOAD STUDENTS (FAST)
# ==================================================
@teacher_bp.route('/students/by-class-subject/<int:class_id>/<int:subject_id>')
@teacher_required
@handle_exceptions
def teacher_students_by_class_subject(class_id, subject_id):
   
    teacher = get_logged_in_teacher()

    allowed = TeacherAssignment.query.filter_by(
        teacher_id=teacher.id,
        class_id=class_id,
        subject_id=subject_id
    ).first()

    if not allowed:
        return jsonify({'success': False}), 403

    students = Student.query.filter_by(class_id=class_id).order_by(Student.id.asc()).all()

    return jsonify({
        'success': True,
        'data': [
            {'id': s.id, 'name': s.user.name if s.user else ''}
            for s in students
        ]
    })


# ==================================================
# GET MARKS 
# ==================================================
@teacher_bp.route('/marks/by-class-subject')
@teacher_required
@handle_exceptions
def teacher_marks_by_class_subject():
    
    class_id = request.args.get('class_id')
    subject_id = request.args.get('subject_id')

    if not class_id or not subject_id:
        return jsonify({'success': False}), 400

    teacher = get_logged_in_teacher()

    allowed = TeacherAssignment.query.filter_by(
        teacher_id=teacher.id,
        class_id=int(class_id),
        subject_id=int(subject_id)
    ).first()

    if not allowed:
        return jsonify({'success': False}), 403

    #  FAST SINGLE QUERY (NO N+1)
    rows = db.session.execute(db.text("""
        SELECT m.id AS mark_id, m.student_id, m.marks
        FROM marks m
        JOIN students s ON s.id = m.student_id
        WHERE s.class_id = :class_id
        AND m.subject_id = :subject_id
    """), {
        "class_id": int(class_id),
        "subject_id": int(subject_id)
    }).fetchall()

    data = [
        {
            "mark_id": r.mark_id,
            "student_id": r.student_id,
            "marks": r.marks
        }
        for r in rows
    ]

    return jsonify({'success': True, 'data': data})


# ==================================================
# SAVE MARK (INSERT OR UPDATE)
# ==================================================
@teacher_bp.route('/marks/save', methods=['POST'])
@teacher_required
@handle_exceptions
def teacher_save_mark():
    

    teacher = get_logged_in_teacher()

    student_id = request.form.get('student_id')
    subject_id = request.form.get('subject_id')
    marks_value = request.form.get('marks')

    if not student_id or not subject_id or not marks_value:
        return jsonify({'success': False}), 400

    student = db.session.get(Student, int(student_id))

    allowed = TeacherAssignment.query.filter_by(
        teacher_id=teacher.id,
        class_id=student.class_id,
        subject_id=int(subject_id)
    ).first()

    if not allowed:
        return jsonify({'success': False}), 403

    existing = Mark.query.filter_by(
        student_id=int(student_id),
        subject_id=int(subject_id)
    ).first()

    if existing:
        existing.marks = float(marks_value)
    else:
        mark = Mark(
            student_id=int(student_id),
            subject_id=int(subject_id),
            marks=float(marks_value)
        )
        db.session.add(mark)

    db.session.commit()

    return jsonify({'success': True})


# ==================================================
# DELETE MARK
# ==================================================
@teacher_bp.route('/marks/delete-by-student', methods=['POST'])
@teacher_required
@handle_exceptions
def teacher_delete_mark_by_student():
    
    data = request.get_json()

    student_id = data.get('student_id')
    subject_id = data.get('subject_id')

    if not student_id or not subject_id:
        return jsonify({'success': False}), 400

    mark = Mark.query.filter_by(
        student_id=int(student_id),
        subject_id=int(subject_id)
    ).first()

    if mark:
        db.session.delete(mark)
        db.session.commit()

    return jsonify({'success': True})


# ==================================================
# CLASSES
# ==================================================
@teacher_bp.route('/classes')
@teacher_required
@handle_exceptions
def teacher_classes():
    
    teacher = get_logged_in_teacher()

    assignments = TeacherAssignment.query.filter_by(teacher_id=teacher.id).all()
    class_ids = list(set([a.class_id for a in assignments]))

    classes = Class.query.filter(Class.id.in_(class_ids)).all()

    return jsonify({
        'success': True,
        'data': [
            {'id': c.id, 'class_name': c.class_name}
            for c in classes
        ]
    })


# ==================================================
# SUBJECTS
# ==================================================
@teacher_bp.route('/subjects/<int:class_id>')
@teacher_required
@handle_exceptions
def teacher_subjects(class_id):
    
    teacher = get_logged_in_teacher()

    assignments = TeacherAssignment.query.filter_by(
        teacher_id=teacher.id,
        class_id=class_id
    ).all()

    subject_ids = [a.subject_id for a in assignments]

    subjects = Subject.query.filter(Subject.id.in_(subject_ids)).all()

    return jsonify({
        'success': True,
        'data': [
            {'id': s.id, 'subject_name': s.subject_name}
            for s in subjects
        ]
    })


# ==================================================
# PROFILE
# ==================================================
@teacher_bp.route('/profile')
@teacher_required
@handle_exceptions
def teacher_profile_page():
   

    teacher = get_logged_in_teacher()
    if not teacher:
        return redirect(url_for('auth_bp.login'))

    return render_template(
        'teacher/profile.html',
        teacher=teacher,
        active_page='profile',
        page_title='My Profile',
        page_subtitle='Your personal and professional details.'
    )


# ==================================================
# STUDENTS MARKS PAGE 
# ==================================================
@teacher_bp.route('/students-marks')
@teacher_required
@handle_exceptions
def teacher_students_marks_page():
   

    teacher = get_logged_in_teacher()
    if not teacher:
        return redirect(url_for('auth_bp.login'))

    return render_template(
        'teacher/students_marks.html',
        teacher=teacher,
        active_page='students_marks',
        page_title='Students & Marks',
        page_subtitle='View all students with their marks.'
    )


# ==================================================
# STUDENTS MARKS DATA (RESTORE THIS)
# ==================================================
@teacher_bp.route('/students-marks/data')
@teacher_required
@handle_exceptions
def teacher_students_marks_data():
   
    teacher = get_logged_in_teacher()
    assignments = TeacherAssignment.query.filter_by(teacher_id=teacher.id).all()

    class_ids = list(set(a.class_id for a in assignments))
    subject_ids = list(set(a.subject_id for a in assignments))

    if not class_ids:
        return jsonify({'success': True, 'data': []})

    #  OPTIMIZED QUERY (NO N+1)
    rows = db.session.execute(db.text("""
        SELECT 
            s.id AS student_id,
            u.name AS student_name,
            c.class_name,
            sub.id AS subject_id,
            sub.subject_name,
            m.id AS mark_id,
            m.marks
        FROM teacher_assignments ta
        JOIN students s ON s.class_id = ta.class_id
        JOIN users u ON u.id = s.user_id
        JOIN classes c ON c.id = s.class_id
        JOIN subjects sub ON sub.id = ta.subject_id
        LEFT JOIN marks m 
            ON m.student_id = s.id 
            AND m.subject_id = ta.subject_id
        WHERE ta.teacher_id = :teacher_id
        ORDER BY s.id
    """), {
        "teacher_id": teacher.id
    }).fetchall()

    data = []
    student_map = {}

    for r in rows:
        sid = r.student_id

        if sid not in student_map:
            student_map[sid] = {
                'id': sid,
                'name': r.student_name,
                'class_name': r.class_name,
                'marks': []
            }

        if r.subject_id:
            student_map[sid]['marks'].append({
                'subject_id': r.subject_id,
                'subject_name': r.subject_name,
                'marks': r.marks,
                'mark_id': r.mark_id
            })

    data = list(student_map.values())

    return jsonify({'success': True, 'data': data})

# ==================================================
# STUDENTS PAGE 
# ==================================================
@teacher_bp.route('/students')
@teacher_required
@handle_exceptions
def teacher_students_page():


    teacher = get_logged_in_teacher()
    if not teacher:
        return redirect(url_for('auth_bp.login'))

    class_ids = [
        a.class_id for a in TeacherAssignment.query.filter_by(teacher_id=teacher.id)
    ]

    students = []
    if class_ids:
        students = Student.query.filter(Student.class_id.in_(class_ids)).all()

    return render_template(
        'teacher/students.html',
        students=students,
        active_page='students',
        page_title='My Students',
        page_subtitle='Students in your assigned classes.'
    )