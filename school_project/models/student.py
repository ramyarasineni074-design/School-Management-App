from extensions import db

class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    parent_name = db.Column(db.String(150), nullable=False)
    parent_phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    photo = db.Column(db.String(255), nullable=True)

     #  ADD THIS (IMPORTANT)
    class_rel = db.relationship('Class',back_populates='students')

    #  FIXED
    marks = db.relationship(
        'Mark',
        back_populates='student',
        cascade='all, delete'
    )

    def __repr__(self):
        return f"<Student {self.id}>"