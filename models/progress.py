from datetime import datetime
from database.db import db


class ModuleCompletion(db.Model):
    __tablename__ = "module_completions"

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey("modules.id"), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship("User", foreign_keys=[employee_id])
    module = db.relationship("Module", foreign_keys=[module_id])

    __table_args__ = (
        db.UniqueConstraint("employee_id", "module_id", name="uq_employee_module"),
    )

    def __repr__(self):
        return f"<ModuleCompletion emp={self.employee_id} module={self.module_id}>"
