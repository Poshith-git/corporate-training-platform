from models.user import User
from models.department import Department
from models.course import Course, Module
from models.assignment import Assignment
from models.quiz import Quiz, Question
from models.result import Result, Certificate
from models.progress import ModuleCompletion

__all__ = [
    "User",
    "Department",
    "Course",
    "Module",
    "Assignment",
    "Quiz",
    "Question",
    "Result",
    "Certificate",
    "ModuleCompletion",
]
