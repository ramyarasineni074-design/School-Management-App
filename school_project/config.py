import os

class Config:
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:Ramya@localhost:5432/School_role_based'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'mysecretkey123'

    # Fix: save uploads to static/uploads so they are served directly
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

    ADMIN_NAME = 'Admin'
    ADMIN_EMAIL = 'admin@gmail.com'
    ADMIN_PASSWORD = 'admin123'

    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'ramyarasineni074@gmail.com'
    MAIL_PASSWORD = 'qvam ehgv hvkx fncd'
    MAIL_DEFAULT_SENDER = 'ramyarasineni074@gmail.com'


    PAGE_SIZE = 3;
