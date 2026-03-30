from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify, current_app
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from extensions import db, mail
from flask_mail import Message
from utils.decorators import admin_required,handle_exceptions
import os
import uuid
import secrets
import string

from models.user import User
from models.teacher import Teacher
from models.student import Student
from models.class_model import Class
from models.subject import Subject
from models.assignment import TeacherAssignment
from models.marks import Mark
from models.contact import Contact

admin_bp = Blueprint('admin_bp', __name__, url_prefix='/admin')



def save_uploaded_file(file):
    if not file or file.filename == '':
        return None

    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif'})
    upload_folder = current_app.config.get('UPLOAD_FOLDER', 'static/uploads')

    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in allowed_extensions:
        return None

    os.makedirs(upload_folder, exist_ok=True)

    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)

    return unique_filename


def generate_random_password(length=10):
    characters = string.ascii_letters + string.digits + '@#$%&*'
    return ''.join(secrets.choice(characters) for _ in range(length))


def send_credentials_email(to_email, user_name, user_role, login_email, plain_password):
    subject = f'{user_role.capitalize()} Account Created Successfully'
    body = f"""
Hello {user_name},

Your account has been created successfully in the School Management System.

Login Details:
Role: {user_role.capitalize()}
Email: {login_email}
Password: {plain_password}

Please login and change your password after first login.

Regards,
School Management System
"""

    msg = Message(
        subject=subject,
        recipients=[to_email]
    )
    msg.body = body
    mail.send(msg)


# ==================================================
# DASHBOARD
# ==================================================
@admin_bp.route('/dashboard')
@admin_required
@handle_exceptions 
def admin_dashboard():

    # Raw SQL counts for performance
    total_teachers = db.session.execute(db.text('SELECT COUNT(*) FROM teachers')).scalar()
    total_students = db.session.execute(db.text('SELECT COUNT(*) FROM students')).scalar()
    total_classes  = db.session.execute(db.text('SELECT COUNT(*) FROM classes')).scalar()
    total_subjects = db.session.execute(db.text('SELECT COUNT(*) FROM subjects')).scalar()

    return render_template(
        'admin/dashboard.html',
        active_page='dashboard',
        page_title='Admin Dashboard',
        page_subtitle='Manage your school system from one place.',
        page_size=current_app.config.get('PAGE_SIZE'),
        total_teachers=total_teachers,
        total_students=total_students,
        total_classes=total_classes,
        total_subjects=total_subjects
    )


# ==================================================
# PAGE ROUTES
# ==================================================
@admin_bp.route('/teachers')
@admin_required 
@handle_exceptions
def manage_teachers_page():

    return render_template(
        'admin/manage_teachers.html',
        active_page='teachers',
        page_title='Manage Teachers',
        page_size=current_app.config.get('PAGE_SIZE'),
        page_subtitle='Add, edit, view, and delete teacher records.'
    )


@admin_bp.route('/students')
@admin_required 
@handle_exceptions
def manage_students_page():
    return render_template(
        'admin/manage_students.html',
        active_page='students',
        page_title='Manage Students',
        page_size=current_app.config.get('PAGE_SIZE'),
        page_subtitle='Add, edit, view, and delete student records.'
    )


@admin_bp.route('/classes')
@admin_required 
@handle_exceptions
def manage_classes_page():
    return render_template(
        'admin/manage_classes.html',
        active_page='classes',
        page_title='Manage Classes',
        page_size=current_app.config.get('PAGE_SIZE'),
        page_subtitle='Create and manage classes and sections.'
    )


@admin_bp.route('/subjects')
@admin_required
@handle_exceptions 
def manage_subjects_page():

    return render_template(
        'admin/manage_subjects.html',
        active_page='subjects',
        page_size=current_app.config.get('PAGE_SIZE'),
        page_title='Manage Subjects'
        
    )


@admin_bp.route('/assign-teachers')
@admin_required 
@handle_exceptions
def assign_teachers_page():
    return render_template(
       'admin/assign_teachers.html',
        active_page='assignments',
        page_size=current_app.config.get('PAGE_SIZE'),
        page_title='Assign Teachers'
       
    )


@admin_bp.route('/marks')
@admin_required
@handle_exceptions 
def manage_marks_page():
    return render_template(
        'admin/manage_marks.html',
        active_page='marks',
        page_size=current_app.config.get('PAGE_SIZE'),
        page_title='Manage Marks'
       
    )


# ==================================================
# CLASSES ROUTES
# ==================================================
@admin_bp.route('/classes/data')
@admin_required 
@handle_exceptions
def get_classes():

    classes = Class.query.order_by(Class.id.asc()).all()

    data = []
    for class_item in classes:
       data.append({
      'id': class_item.id,
      'class_name': class_item.class_name
     })
    return jsonify({'success': True, 'data': data}), 200


@admin_bp.route('/classes/save', methods=['POST'])
@admin_required 
@handle_exceptions
def save_class():
    
    class_id = request.form.get('id')
    class_name = request.form.get('class_name', '').strip()

    if not class_name:
        return jsonify({'success': False, 'message': 'Class name is required'}), 400
    if class_id:
        class_item = db.session.get(Class, int(class_id))
        if not class_item:
            return jsonify({'success': False, 'message': 'Class not found'}), 404

        duplicate = Class.query.filter(
            Class.class_name == class_name,
            Class.id != int(class_id)
        ).first()
        if duplicate:
            return jsonify({'success': False, 'message': 'Class already exists'}), 400

        class_item.class_name = class_name
        message = 'Class updated successfully'
    else:
        existing_class = Class.query.filter_by(class_name=class_name).first()
        if existing_class:
            return jsonify({'success': False, 'message': 'Class already exists'}), 400

        class_item = Class(class_name=class_name)
        db.session.add(class_item)
        message = 'Class added successfully'

    db.session.commit()
    return jsonify({'success': True, 'message': message}), 200


@admin_bp.route('/classes/get/<int:class_id>')
@admin_required 
@handle_exceptions
def get_class_by_id(class_id):
    class_item = db.session.get(Class, class_id)
    if not class_item:
        return jsonify({'success': False, 'message': 'Class not found'}), 404

    return jsonify({
        'success': True,
        'data': {
            'id': class_item.id,
            'class_name': class_item.class_name
        }
    }), 200


@admin_bp.route('/classes/delete/<int:class_id>', methods=['DELETE'])
@admin_required 
@handle_exceptions
def delete_class(class_id):

    class_item = db.session.get(Class, class_id)
    if not class_item:
        return jsonify({'success': False, 'message': 'Class not found'}), 404

    db.session.delete(class_item)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Class deleted successfully'}), 200


# ==================================================
# SUBJECTS ROUTES
# ==================================================
@admin_bp.route('/subjects/data')
@admin_required
@handle_exceptions 
def get_subjects():
    
    subjects = Subject.query.order_by(Subject.id.asc()).all()

    data = []
    for subject in subjects:
        data.append({
            'id': subject.id,
            'subject_name': subject.subject_name
        })

    return jsonify({'success': True, 'data': data}), 200


@admin_bp.route('/subjects/save', methods=['POST'])
@admin_required 
@handle_exceptions
def save_subject():

    subject_id = request.form.get('id')
    subject_name = request.form.get('subject_name', '').strip()

    if not subject_name:
        return jsonify({'success': False, 'message': 'Subject name is required'}), 400

    if subject_id:
        subject = db.session.get(Subject, int(subject_id))
        if not subject:
            return jsonify({'success': False, 'message': 'Subject not found'}), 404

        duplicate = Subject.query.filter(
            Subject.subject_name == subject_name,
            Subject.id != int(subject_id)
        ).first()
        if duplicate:
            return jsonify({'success': False, 'message': 'Subject already exists'}), 400

        subject.subject_name = subject_name
        message = 'Subject updated successfully'
    else:
        existing_subject = Subject.query.filter_by(
            subject_name=subject_name
        ).first()
        if existing_subject:
            return jsonify({'success': False, 'message': 'Subject already exists'}), 400

        subject = Subject(
            subject_name=subject_name
        )
        db.session.add(subject)
        message = 'Subject added successfully'

    db.session.commit()
    return jsonify({'success': True, 'message': message}), 200



@admin_bp.route('/subjects/get/<int:subject_id>')
@admin_required 
@handle_exceptions
def get_subject_by_id(subject_id):

    subject = db.session.get(Subject, subject_id)
    if not subject:
        return jsonify({'success': False, 'message': 'Subject not found'}), 404

    return jsonify({
        'success': True,
        'data': {
            'id': subject.id,
            'subject_name': subject.subject_name
        }
    }), 200


@admin_bp.route('/subjects/delete/<int:subject_id>', methods=['DELETE'])
@admin_required 
@handle_exceptions
def delete_subject(subject_id):
    

    subject = db.session.get(Subject, subject_id)
    if not subject:
        return jsonify({'success': False, 'message': 'Subject not found'}), 404

    db.session.delete(subject)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Subject deleted successfully'}), 200
# ==================================================
# TEACHERS ROUTES
# ==================================================
@admin_bp.route('/teachers/data')
@admin_required
@handle_exceptions 
def get_teachers():

    teachers = Teacher.query.order_by(Teacher.id.asc()).all()

    data = []
    for teacher in teachers:
        data.append({
            'id': teacher.id,
            'name': teacher.user.name if teacher.user else '',
            'email': teacher.user.email if teacher.user else '',
            'phone': teacher.phone,
            'qualification': teacher.qualification,
            'experience': teacher.experience,
            'address': teacher.address,
            'photo': teacher.photo
        })

    return jsonify({'success': True, 'data': data}), 200


@admin_bp.route('/teachers/save', methods=['POST'])
@admin_required 
@handle_exceptions
def save_teacher():

    teacher_id = request.form.get('id')
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    qualification = request.form.get('qualification', '').strip()
    experience = request.form.get('experience', '').strip()
    address = request.form.get('address', '').strip()
    photo_file = request.files.get('photo')

    if not name or not email or not phone or not qualification or not experience or not address:
        return jsonify({'success': False, 'message': 'All teacher fields are required'}), 400

    if teacher_id:
        teacher = db.session.get(Teacher, int(teacher_id))
        if not teacher:
            return jsonify({'success': False, 'message': 'Teacher not found'}), 404

        duplicate_email = User.query.filter(
            User.email == email,
            User.id != teacher.user_id
        ).first()
        if duplicate_email:
            return jsonify({'success': False, 'message': 'Email already exists'}), 400

        duplicate_phone = Teacher.query.filter(
            Teacher.phone == phone,
            Teacher.id != int(teacher_id)
        ).first()
        if duplicate_phone:
            return jsonify({'success': False, 'message': 'Phone already exists'}), 400

        teacher.user.name = name
        teacher.user.email = email
        teacher.phone = phone
        teacher.qualification = qualification
        teacher.experience = int(experience)
        teacher.address = address

        new_photo = save_uploaded_file(photo_file)
        if photo_file and photo_file.filename != '' and not new_photo:
            return jsonify({'success': False, 'message': 'Invalid image file'}), 400
        if new_photo:
            teacher.photo = new_photo

        message = 'Teacher updated successfully'

    else:
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return jsonify({'success': False, 'message': 'Email already exists'}), 400

        existing_phone = Teacher.query.filter_by(phone=phone).first()
        if existing_phone:
            return jsonify({'success': False, 'message': 'Phone already exists'}), 400

        photo_name = save_uploaded_file(photo_file)
        if photo_file and photo_file.filename != '' and not photo_name:
            return jsonify({'success': False, 'message': 'Invalid image file'}), 400

        plain_password = generate_random_password()
        hashed_password = generate_password_hash(plain_password)

        user = User(
            name=name,
            email=email,
            password=hashed_password,
            role='teacher',
            is_first_login=True
        )
        db.session.add(user)
        db.session.flush()

        teacher = Teacher(
            user_id=user.id,
            phone=phone,
            qualification=qualification,
            experience=int(experience),
            address=address,
            photo=photo_name
        )
        db.session.add(teacher)
        db.session.flush()

        try:
            send_credentials_email(
                to_email=email,
                user_name=name,
                user_role='teacher',
                login_email=email,
                plain_password=plain_password
            )
            db.session.commit()
            return jsonify({'success': True, 'message': 'Teacher added successfully and credentials sent to email'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'Teacher not saved — email delivery failed: {str(e)}'}), 400

    db.session.commit()
    return jsonify({'success': True, 'message': message}), 200


@admin_bp.route('/teachers/get/<int:teacher_id>')
@admin_required 
@handle_exceptions
def get_teacher_by_id(teacher_id):

    teacher = db.session.get(Teacher, teacher_id)
    if not teacher:
        return jsonify({'success': False, 'message': 'Teacher not found'}), 404

    return jsonify({
        'success': True,
        'data': {
            'id': teacher.id,
            'name': teacher.user.name if teacher.user else '',
            'email': teacher.user.email if teacher.user else '',
            'phone': teacher.phone,
            'qualification': teacher.qualification,
            'experience': teacher.experience,
            'address': teacher.address,
            'photo': teacher.photo
        }
    }), 200


@admin_bp.route('/teachers/delete/<int:teacher_id>', methods=['DELETE'])
@admin_required 
@handle_exceptions
def delete_teacher(teacher_id):
    
    teacher = db.session.get(Teacher, teacher_id)
    if not teacher:
        return jsonify({'success': False, 'message': 'Teacher not found'}), 404

    user = teacher.user
    db.session.delete(teacher)

    if user:
        db.session.delete(user)

    db.session.commit()

    return jsonify({'success': True, 'message': 'Teacher deleted successfully'}), 200


# ==================================================
# STUDENTS ROUTES
# ==================================================
@admin_bp.route('/students/data')
@admin_required
@handle_exceptions 
def get_students():
    
    students = Student.query.order_by(Student.id.asc()).all()

    data = []
    for student in students:
        class_name = ''
        if student.class_rel:
            class_name = student.class_rel.class_name

        data.append({
            'id': student.id,
            'name': student.user.name if student.user else '',
            'email': student.user.email if student.user else '',
            'age': student.age,
            'gender': student.gender,
            'class_id': student.class_id,
            'class_name': class_name,
            'parent_name': student.parent_name,
            'parent_phone': student.parent_phone,
            'address': student.address,
            'photo': student.photo
        })

    return jsonify({'success': True, 'data': data}), 200


@admin_bp.route('/students/save', methods=['POST'])
@admin_required 
@handle_exceptions
def save_student():
   

    student_id = request.form.get('id')
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    age = request.form.get('age', '').strip()
    gender = request.form.get('gender', '').strip()
    class_id = request.form.get('class_id')
    parent_name = request.form.get('parent_name', '').strip()
    parent_phone = request.form.get('parent_phone', '').strip()
    address = request.form.get('address', '').strip()
    photo_file = request.files.get('photo')

    if not all([name, email, age, gender, class_id, parent_name, parent_phone, address]):
        return jsonify({'success': False, 'message': 'All student fields are required'}), 400

    class_item = db.session.get(Class, int(class_id))
    if not class_item:
        return jsonify({'success': False, 'message': 'Selected class not found'}), 404

    if student_id:
        student = db.session.get(Student, int(student_id))
        if not student:
            return jsonify({'success': False, 'message': 'Student not found'}), 404

        duplicate_email = User.query.filter(
            User.email == email,
            User.id != student.user_id
        ).first()
        if duplicate_email:
            return jsonify({'success': False, 'message': 'Email already exists'}), 400

        student.user.name = name
        student.user.email = email
        student.age = int(age)
        student.gender = gender
        student.class_id = int(class_id)
        student.parent_name = parent_name
        student.parent_phone = parent_phone
        student.address = address

        new_photo = save_uploaded_file(photo_file)
        if photo_file and photo_file.filename != '' and not new_photo:
            return jsonify({'success': False, 'message': 'Invalid image file'}), 400
        if new_photo:
            student.photo = new_photo

        message = 'Student updated successfully'

    else:
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return jsonify({'success': False, 'message': 'Email already exists'}), 400


        photo_name = save_uploaded_file(photo_file)
        if photo_file and photo_file.filename != '' and not photo_name:
            return jsonify({'success': False, 'message': 'Invalid image file'}), 400

        plain_password = generate_random_password()
        hashed_password = generate_password_hash(plain_password)

        user = User(
            name=name,
            email=email,
            password=hashed_password,
            role='student',
            is_first_login=True
        )
        db.session.add(user)
        db.session.flush()

        student = Student(
            user_id=user.id,
            class_id=int(class_id),
            age=int(age),
            gender=gender,
            parent_name=parent_name,
            parent_phone=parent_phone,
            address=address,
            photo=photo_name
        )
        db.session.add(student)
        db.session.flush()

        try:
            send_credentials_email(
                to_email=email,
                user_name=name,
                user_role='student',
                login_email=email,
                plain_password=plain_password
            )
            db.session.commit()
            return jsonify({'success': True, 'message': 'Student added successfully and credentials sent to email'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'Student not saved — email delivery failed: {str(e)}'}), 400

    db.session.commit()
    return jsonify({'success': True, 'message': message}), 200


@admin_bp.route('/students/get/<int:student_id>')
@admin_required 
@handle_exceptions
def get_student_by_id(student_id):
    
    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'success': False, 'message': 'Student not found'}), 404

    class_name = student.class_rel.class_name if student.class_rel else ''
    return jsonify({
        'success': True,
        'data': {
            'id': student.id,
            'name': student.user.name if student.user else '',
            'email': student.user.email if student.user else '',
            'age': student.age,
            'gender': student.gender,
            'class_id': student.class_id,
            'class_name': class_name,
            'parent_name': student.parent_name,
            'parent_phone': student.parent_phone,
            'address': student.address,
            'photo': student.photo
        }
    }), 200


@admin_bp.route('/students/delete/<int:student_id>', methods=['DELETE'])
@admin_required 
@handle_exceptions
def delete_student(student_id):
   
    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'success': False, 'message': 'Student not found'}), 404

    user = student.user
    db.session.delete(student)

    if user:
        db.session.delete(user)

    db.session.commit()

    return jsonify({'success': True, 'message': 'Student deleted successfully'}), 200


# ==================================================
# ASSIGNMENT ROUTES
# ==================================================
@admin_bp.route('/assign-teachers/data')
@admin_required
@handle_exceptions 
def get_assignments():
    

    assignments = TeacherAssignment.query.order_by(TeacherAssignment.id.asc()).all()

    data = []
    for assignment in assignments:
        teacher_name = assignment.teacher.user.name if assignment.teacher and assignment.teacher.user else ''
        subject_name = assignment.subject.subject_name if assignment.subject else ''
        class_name = ''
        if assignment.class_rel:
            class_name = assignment.class_rel.class_name

        data.append({
            'id': assignment.id,
            'teacher_id': assignment.teacher_id,
            'class_id': assignment.class_id,
            'subject_id': assignment.subject_id,
            'teacher_name': teacher_name,
            'class_name': class_name,
            'subject_name': subject_name
        })

    return jsonify({'success': True, 'data': data}), 200


@admin_bp.route('/assign-teachers/save', methods=['POST'])
@admin_required 
@handle_exceptions
def save_assignment():
    

    assignment_id = request.form.get('id')
    teacher_id = request.form.get('teacher_id')
    class_id = request.form.get('class_id')
    subject_id = request.form.get('subject_id')

    if not teacher_id or not class_id or not subject_id:
        return jsonify({'success': False, 'message': 'Teacher, class, and subject are required'}), 400

    teacher = db.session.get(Teacher, int(teacher_id))
    class_item = db.session.get(Class, int(class_id))
    subject = db.session.get(Subject, int(subject_id))

    if not teacher or not class_item or not subject:
        return jsonify({'success': False, 'message': 'Invalid teacher, class, or subject'}), 404

    if assignment_id:
        assignment = db.session.get(TeacherAssignment, int(assignment_id))
        if not assignment:
            return jsonify({'success': False, 'message': 'Assignment not found'}), 404

        duplicate = TeacherAssignment.query.filter(
            TeacherAssignment.teacher_id == int(teacher_id),
            TeacherAssignment.class_id == int(class_id),
            TeacherAssignment.subject_id == int(subject_id),
            TeacherAssignment.id != int(assignment_id)
        ).first()
        if duplicate:
            return jsonify({'success': False, 'message': 'This assignment already exists'}), 400

        assignment.teacher_id = int(teacher_id)
        assignment.class_id = int(class_id)
        assignment.subject_id = int(subject_id)
        message = 'Assignment updated successfully'
    else:
        existing_assignment = TeacherAssignment.query.filter_by(
            teacher_id=int(teacher_id),
            class_id=int(class_id),
            subject_id=int(subject_id)
        ).first()
        if existing_assignment:
            return jsonify({'success': False, 'message': 'This assignment already exists'}), 400

        assignment = TeacherAssignment(
            teacher_id=int(teacher_id),
            class_id=int(class_id),
            subject_id=int(subject_id)
        )
        db.session.add(assignment)
        message = 'Assignment added successfully'

    db.session.commit()
    return jsonify({'success': True, 'message': message}), 200


@admin_bp.route('/assign-teachers/get/<int:assignment_id>')
@admin_required
@handle_exceptions 
def get_assignment_by_id(assignment_id):

    assignment = db.session.get(TeacherAssignment, assignment_id)
    if not assignment:
        return jsonify({'success': False, 'message': 'Assignment not found'}), 404

    return jsonify({
        'success': True,
        'data': {
            'id': assignment.id,
            'teacher_id': assignment.teacher_id,
            'class_id': assignment.class_id,
            'subject_id': assignment.subject_id
        }
    }), 200


@admin_bp.route('/assign-teachers/delete/<int:assignment_id>', methods=['DELETE'])
@admin_required 
@handle_exceptions
def delete_assignment(assignment_id):

    assignment = db.session.get(TeacherAssignment, assignment_id)
    if not assignment:
        return jsonify({'success': False, 'message': 'Assignment not found'}), 404

    db.session.delete(assignment)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Assignment deleted successfully'}), 200


# ==================================================
# MARKS ROUTES
# ==================================================
@admin_bp.route('/marks/data')
@admin_required 
@handle_exceptions
def get_marks():
    
    marks = Mark.query.order_by(Mark.id.asc()).all()

    data = []
    for mark in marks:
        student_name = mark.student.user.name if mark.student and mark.student.user else ''
        subject_name = mark.subject.subject_name if hasattr(mark, 'subject') and mark.subject else ''

        data.append({
            'id': mark.id,
            'student_id': mark.student_id,
            'subject_id': mark.subject_id,
            'student_name': student_name,
            'subject_name': subject_name,
            'marks': mark.marks
        })

    return jsonify({'success': True, 'data': data}), 200


@admin_bp.route('/marks/save', methods=['POST'])
@admin_required
@handle_exceptions 
def save_mark():
    

    mark_id = request.form.get('id')
    student_id = request.form.get('student_id')
    subject_id = request.form.get('subject_id')
    marks_value = request.form.get('marks', '').strip()

    if not student_id or not subject_id  or not marks_value:
        return jsonify({'success': False, 'message': 'All mark fields are required'}), 400

    student = db.session.get(Student, int(student_id))
    subject = db.session.get(Subject, int(subject_id))

    if not student or not subject:
        return jsonify({'success': False, 'message': 'Invalid student or subject'}), 404

    if mark_id:
        mark = db.session.get(Mark, int(mark_id))
        if not mark:
            return jsonify({'success': False, 'message': 'Mark record not found'}), 404

        mark.student_id = int(student_id)
        mark.subject_id = int(subject_id)
        mark.marks = float(marks_value)
        message = 'Marks updated successfully'
    else:
        mark = Mark(
            student_id=int(student_id),
            subject_id=int(subject_id),
            marks=float(marks_value)
        )
        db.session.add(mark)
        message = 'Marks added successfully'

    db.session.commit()
    return jsonify({'success': True, 'message': message}), 200


@admin_bp.route('/marks/get/<int:mark_id>')
@admin_required
@handle_exceptions 
def get_mark_by_id(mark_id):
    
    mark = db.session.get(Mark, mark_id)
    if not mark:
        return jsonify({'success': False, 'message': 'Mark record not found'}), 404

    return jsonify({
        'success': True,
        'data': {
            'id': mark.id,
            'student_id': mark.student_id,
            'subject_id': mark.subject_id,
            'marks': mark.marks
        }
    }), 200


@admin_bp.route('/marks/delete/<int:mark_id>', methods=['DELETE'])
@admin_required 
@handle_exceptions
def delete_mark(mark_id):
   

    mark = db.session.get(Mark, mark_id)
    if not mark:
        return jsonify({'success': False, 'message': 'Mark record not found'}), 404

    db.session.delete(mark)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Marks deleted successfully'}), 200



# ==================================================
# CONTACT REQUESTS ROUTES
# ==================================================


@admin_bp.route('/contacts')
@admin_required
@handle_exceptions 
def admin_contacts():
    

    page     = request.args.get('page', 1, type=int)
    per_page = 5
    total    = db.session.execute(db.text('SELECT COUNT(*) FROM contacts')).scalar()
    contacts = Contact.query.order_by(Contact.id.desc()).offset((page - 1) * per_page).limit(per_page).all()
    total_pages = max(1, (total + per_page - 1) // per_page)

    return render_template(
        'admin/contacts.html',
        contacts=contacts,
        active_page='contacts',
        page_title='Contact Requests',
        page_subtitle='View messages sent by students, teachers, and parents.',
        current_page=page,
        total_pages=total_pages
    )

@admin_bp.route('/contacts/update-status/<int:contact_id>', methods=['POST'])
@admin_required 
@handle_exceptions
def update_contact_status(contact_id):
   
    contact = db.session.get(Contact, contact_id)
    if not contact:
        return jsonify({'success': False, 'message': 'Not found'}), 404

    new_status = request.form.get('status', '').strip()
    if new_status not in ('approved', 'rejected', 'pending'):
        return jsonify({'success': False, 'message': 'Invalid status'}), 400

    contact.status = new_status
    db.session.commit()

    return jsonify({'success': True, 'message': f'Status updated to {new_status}'})


# ==================================================
# STUDENTS BY CLASS (for marks entry)
# ==================================================
@admin_bp.route('/students/by-class/<int:class_id>')
@admin_required 
@handle_exceptions
def get_students_by_class(class_id):
    

    # Raw SQL: get students in class with their name
    sql = """
        SELECT s.id, u.name
        FROM students s
        JOIN users u ON u.id = s.user_id
        WHERE s.class_id = :class_id
        ORDER BY u.name ASC
    """
    rows = db.session.execute(db.text(sql), {'class_id': class_id}).fetchall()
    data = [{'id': row[0], 'name': row[1]} for row in rows]
    return jsonify({'success': True, 'data': data})


# ==================================================
# EXISTING MARKS FOR CLASS + SUBJECT (raw SQL)
# ==================================================
@admin_bp.route('/marks/by-class-subject')
@admin_required 
@handle_exceptions
def get_marks_by_class_subject():
    

    class_id = request.args.get('class_id')
    subject_id = request.args.get('subject_id')
    if not class_id or not subject_id:
        return jsonify({'success': False, 'message': 'class_id and subject_id required'}), 400

    # Raw SQL join: marks + student + user
    sql = """
        SELECT m.id, m.student_id, m.marks, u.name
        FROM marks m
        JOIN students s ON s.id = m.student_id
        JOIN users u ON u.id = s.user_id
        WHERE s.class_id = :class_id AND m.subject_id = :subject_id
        ORDER BY u.name ASC
    """
    rows = db.session.execute(db.text(sql), {
        'class_id': int(class_id),
        'subject_id': int(subject_id)
    }).fetchall()
    data = [{'mark_id': row[0], 'student_id': row[1], 'marks': row[2], 'student_name': row[3]} for row in rows]
    return jsonify({'success': True, 'data': data})


# ==================================================
# DELETE MARK BY STUDENT + SUBJECT
# ==================================================
@admin_bp.route('/marks/delete-by-student', methods=['POST'])
@admin_required 
@handle_exceptions
def delete_mark_by_student():

    data = request.get_json()
    student_id = data.get('student_id')
    subject_id = data.get('subject_id')

    if not student_id or not subject_id:
        return jsonify({'success': False, 'message': 'Missing data'}), 400

    mark = Mark.query.filter_by(student_id=int(student_id), subject_id=int(subject_id)).first()
    if mark:
        db.session.delete(mark)
        db.session.commit()

    return jsonify({'success': True, 'message': 'Mark deleted successfully'})
