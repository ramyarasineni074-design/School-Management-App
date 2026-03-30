from flask import Blueprint, render_template, request, jsonify
from models.contact import Contact
from models.teacher import Teacher
from models.student import Student
from extensions import db
from utils.decorators import handle_exceptions

common_bp = Blueprint('common_bp', __name__)


@common_bp.route('/')
@handle_exceptions
def home():
    total_students = db.session.execute(db.text('SELECT COUNT(*) FROM students')).scalar()
    total_teachers = db.session.execute(db.text('SELECT COUNT(*) FROM teachers')).scalar()
    total_classes  = db.session.execute(db.text('SELECT COUNT(*) FROM classes')).scalar()

    teachers = Teacher.query.order_by(Teacher.id.asc()).limit(3).all()
    teacher_list = []
    for t in teachers:
        teacher_list.append({
            'name': t.user.name if t.user else '',
            'qualification': t.qualification,
            'photo': t.photo
        })

    return render_template('common/index.html',
        total_students=total_students,
        total_teachers=total_teachers,
        total_classes=total_classes,
        teachers=teacher_list
    )


@common_bp.route('/about')
@handle_exceptions
def about():
    total_students = db.session.execute(db.text('SELECT COUNT(*) FROM students')).scalar()
    total_teachers = db.session.execute(db.text('SELECT COUNT(*) FROM teachers')).scalar()
    total_classes  = db.session.execute(db.text('SELECT COUNT(*) FROM classes')).scalar()
    return render_template('common/about.html',
        total_students=total_students,
        total_teachers=total_teachers,
        total_classes=total_classes
    )


@common_bp.route('/faculty')
@handle_exceptions
def faculty():
    teachers = Teacher.query.order_by(Teacher.id.asc()).all()
    teacher_list = []
    for t in teachers:
        teacher_list.append({
            'name': t.user.name if t.user else '',
            'qualification': t.qualification,
            'experience': t.experience,
            'photo': t.photo
        })
    return render_template('common/faculty.html', teachers=teacher_list)


@common_bp.route('/contact')
@handle_exceptions
def contact():
    return render_template('common/contact.html')


@common_bp.route('/contact/save', methods=['POST'])
@handle_exceptions
def save_contact():
    contact = Contact(
        role=request.form.get('role'),
        name=request.form.get('name'),
        email=request.form.get('email'),
        phone=request.form.get('phone'),
        subject=request.form.get('subject'),
        message=request.form.get('message')
    )
    db.session.add(contact)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Message sent successfully'})
