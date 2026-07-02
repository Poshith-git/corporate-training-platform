from database.db import db


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    department_name = db.Column(db.String(120), unique=True, nullable=False)

    users = db.relationship("User", back_populates="department")
    courses = db.relationship("Course", back_populates="department")

    def __repr__(self):
        return f"<Department {self.department_name}>"
