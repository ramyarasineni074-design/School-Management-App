from extensions import db

class Mark(db.Model):
    __tablename__ = 'marks'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    marks = db.Column(db.Float, nullable=False)

    # FIXED
    student = db.relationship('Student', back_populates='marks')
    subject = db.relationship('Subject', back_populates='marks')

    __table_args__ = (
        db.UniqueConstraint('student_id', 'subject_id', name='unique_student_subject'),
    )

    def __repr__(self):
        return f"<Mark {self.id}>"