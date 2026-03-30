from flask import Flask
from werkzeug.security import generate_password_hash

from config import Config
from extensions import db, mail

from routes.common_routes import common_bp
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.teacher_routes import teacher_bp
from routes.student_routes import student_bp

from models.user import User
from models.teacher import Teacher
from models.student import Student
from models.class_model import Class
from models.subject import Subject
from models.assignment import TeacherAssignment
from models.marks import Mark


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
mail.init_app(app)

app.register_blueprint(common_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(teacher_bp)
app.register_blueprint(student_bp)


with app.app_context():
    db.create_all()

    admin_user = User.query.filter_by(email=app.config['ADMIN_EMAIL']).first()

    if not admin_user:
        admin_user = User(
            name=app.config['ADMIN_NAME'],
            email=app.config['ADMIN_EMAIL'],
            password=generate_password_hash(app.config['ADMIN_PASSWORD']),
            role='admin',
            is_first_login=False
        )
        db.session.add(admin_user)
        db.session.commit()


if __name__ == '__main__':
    app.run(debug=True)