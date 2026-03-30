from extensions import db


class Class(db.Model):
    __tablename__ = 'classes'

    id = db.Column(db.Integer, primary_key=True)
    class_name = db.Column(db.String(50), nullable=False, unique=True)

    students = db.relationship('Student',  back_populates='class_rel', cascade='all, delete')

    #  FIXED (use back_populates instead of backref)
    assignments = db.relationship('TeacherAssignment', back_populates='class_rel', cascade='all, delete')

    def __repr__(self):
        return f"<Class {self.class_name}>"