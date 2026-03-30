from extensions import db


class TeacherAssignment(db.Model):
    __tablename__ = 'teacher_assignments'

    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)

    teacher = db.relationship('Teacher', back_populates='assignments')
    class_rel = db.relationship('Class', back_populates='assignments')
    subject = db.relationship('Subject', back_populates='assignments')

#     __table_args__ = (
#     db.UniqueConstraint('class_id', 'subject_id', name='unique_class_subject'),
# )

   

    def __repr__(self):
        return f"<TeacherAssignment {self.id}>"