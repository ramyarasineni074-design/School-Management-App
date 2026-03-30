from extensions import db


class Teacher(db.Model):
    __tablename__ = 'teachers'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    phone = db.Column(db.String(20), nullable=False)
    qualification = db.Column(db.String(150), nullable=False)
    experience = db.Column(db.Integer, nullable=False)
    address = db.Column(db.Text, nullable=False)
    photo = db.Column(db.String(255), nullable=True)

    #  FIXED
    assignments = db.relationship(
        'TeacherAssignment',
        back_populates='teacher',
        cascade='all, delete'
    )

    def __repr__(self):
        return f"<Teacher {self.id}>"