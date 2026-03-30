from extensions import db


class Subject(db.Model):
    __tablename__ = 'subjects'

    id = db.Column(db.Integer, primary_key=True)
    subject_name = db.Column(db.String(100), nullable=False, unique=True)

    #  FIXED
    assignments = db.relationship('TeacherAssignment', back_populates='subject', cascade='all, delete')

    # this is fine (no conflict here)
    marks = db.relationship('Mark', back_populates='subject', cascade='all, delete')
    
    def __repr__(self):
        return f"<Subject {self.subject_name}>"