from datetime import datetime
from database.db import db


class Result(db.Model):
    __tablename__ = "results"

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    score = db.Column(db.Float, nullable=False)  # percentage
    status = db.Column(db.String(10), nullable=False)  # pass | fail
    completion_date = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship("User", foreign_keys=[employee_id])
    quiz = db.relationship("Quiz", back_populates="results")

    def __repr__(self):
        return f"<Result emp={self.employee_id} score={self.score}>"


class Certificate(db.Model):
    __tablename__ = "certificates"

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    certificate_path = db.Column(db.String(255), nullable=False)
    generated_date = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship("User", foreign_keys=[employee_id])
    course = db.relationship("Course", foreign_keys=[course_id])

    def __repr__(self):
        return f"<Certificate emp={self.employee_id} course={self.course_id}>"
