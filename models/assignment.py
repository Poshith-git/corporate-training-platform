from datetime import datetime
from database.db import db


class Assignment(db.Model):
    __tablename__ = "assignments"

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    assigned_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="assigned")  # assigned | in_progress | completed

    employee = db.relationship("User", foreign_keys=[employee_id])
    course = db.relationship("Course", back_populates="assignments")

    __table_args__ = (
        db.UniqueConstraint("employee_id", "course_id", name="uq_employee_course"),
    )

    def __repr__(self):
        return f"<Assignment emp={self.employee_id} course={self.course_id} status={self.status}>"
