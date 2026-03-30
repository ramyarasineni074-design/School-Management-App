from extensions import db


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_first_login = db.Column(db.Boolean, default=True, nullable=False)

    teacher = db.relationship(
        'Teacher',
        backref='user',
        uselist=False,
        cascade='all, delete'
    )

    student = db.relationship(
        'Student',
        backref='user',
        uselist=False,
        cascade='all, delete'
    )

    def __repr__(self):
        return f"<User {self.name}>"