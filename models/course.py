from datetime import datetime
from database.db import db


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    trainer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    trainer = db.relationship("User", foreign_keys=[trainer_id])
    department = db.relationship("Department", back_populates="courses")
    modules = db.relationship("Module", back_populates="course", cascade="all, delete-orphan")
    quiz = db.relationship("Quiz", back_populates="course", uselist=False, cascade="all, delete-orphan")
    assignments = db.relationship("Assignment", back_populates="course", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Course {self.title}>"


class Module(db.Model):
    __tablename__ = "modules"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    pdf_path = db.Column(db.String(255))
    video_path = db.Column(db.String(255))
    ppt_path = db.Column(db.String(255))
    order_index = db.Column(db.Integer, default=0)

    course = db.relationship("Course", back_populates="modules")

    def __repr__(self):
        return f"<Module {self.title}>"
