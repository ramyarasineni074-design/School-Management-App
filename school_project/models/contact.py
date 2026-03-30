from extensions import db

class Contact(db.Model):
    __tablename__ = 'contacts'

    id = db.Column(db.Integer, primary_key=True)

    role = db.Column(db.String(20), nullable=False)  # student / teacher / parent
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)

    #  ADDED (IMPORTANT)
    phone = db.Column(db.String(20), nullable=False)

    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)

    status = db.Column(db.String(20), default='pending')  # pending / approved

    def __repr__(self):
        return f"<Contact {self.id} - {self.role}>"