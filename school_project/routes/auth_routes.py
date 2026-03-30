from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app,jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from models.user import User
from extensions import db
from utils.decorators import login_required,handle_exceptions
from routes.admin_routes import send_credentials_email,generate_random_password


auth_bp = Blueprint('auth_bp', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
@handle_exceptions
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not email or not password:
            flash('Email and password are required.', 'danger')
            return redirect(url_for('auth_bp.login'))

        # Hardcoded admin login
        if (
            email == current_app.config['ADMIN_EMAIL'] and
            password == current_app.config['ADMIN_PASSWORD']
        ):
            session.clear()
            session['user_id'] = 'admin'
            session['user_name'] = 'Admin'
            session['role'] = 'admin'
            return redirect(url_for('admin_bp.admin_dashboard'))

        # Database login for teacher / student
        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password, password):
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('auth_bp.login'))

        session.clear()
        session['user_id'] = user.id
        session['user_name'] = user.name
        session['role'] = user.role

        if user.is_first_login:
            return redirect(url_for('auth_bp.change_password'))

        if user.role == 'teacher':
            return redirect(url_for('teacher_bp.teacher_dashboard'))

        if user.role == 'student':
            return redirect(url_for('student_bp.student_dashboard'))

        flash('Invalid user role.', 'danger')
        return redirect(url_for('auth_bp.login'))

    return render_template('common/login.html')


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
@handle_exceptions
def change_password():
    user_id = session.get('user_id')
    role = session.get('role')

    if not user_id or role not in ['teacher', 'student']:
        flash('Please login first.', 'danger')
        return redirect(url_for('auth_bp.login'))

    user = db.session.get(User, user_id)
    if not user:
        session.clear()
        flash('User not found.', 'danger')
        return redirect(url_for('auth_bp.login'))

    if request.method == 'POST':
        current_password = request.form.get('current_password', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if not current_password or not new_password or not confirm_password:
            flash('All fields are required.', 'danger')
            return redirect(url_for('auth_bp.change_password'))

        if not check_password_hash(user.password, current_password):
            flash('Current password is incorrect.', 'danger')
            return redirect(url_for('auth_bp.change_password'))

        if len(new_password) < 6:
            flash('New password must be at least 6 characters.', 'danger')
            return redirect(url_for('auth_bp.change_password'))

        if new_password != confirm_password:
            flash('New password and confirm password do not match.', 'danger')
            return redirect(url_for('auth_bp.change_password'))

        if check_password_hash(user.password, new_password):
            flash('New password must be different from current password.', 'danger')
            return redirect(url_for('auth_bp.change_password'))

        user.password = generate_password_hash(new_password)
        user.is_first_login = False
        db.session.commit()

        flash('Password changed successfully.', 'success')

        #  redirect based on role
        if user.role == 'teacher':
            return redirect(url_for('teacher_bp.teacher_dashboard'))

        if user.role == 'student':
            return redirect(url_for('student_bp.student_dashboard'))

        # fallback
        return redirect(url_for('auth_bp.login'))
    
    return render_template('common/change_password.html')


# forgot password

@auth_bp.route('/forgot-password', methods=['POST'])
@handle_exceptions
def forgot_password():

    email = request.form.get('email', '').strip()

    if not email:
        return jsonify({'success': False, 'message': 'Email is required'}), 400

    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify({'success': False, 'message': 'Email not found'}), 404

    #  Generate new password
    new_password = generate_random_password()
    hashed_password = generate_password_hash(new_password)

    user.password = hashed_password
    user.is_first_login = True   #  force password change after login


    try:
        db.session.commit()

        send_credentials_email(
            to_email=user.email,
            user_name=user.name,
            user_role=user.role,
            login_email=user.email,
            plain_password=new_password
        )

        return jsonify({
            'success': True,
            'message': 'New password sent to your email'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f' If this email is registered, a password has been sent'
        }), 500


@auth_bp.route('/logout')
@handle_exceptions
def logout():
    session.clear()
    return redirect(url_for('common_bp.home'))