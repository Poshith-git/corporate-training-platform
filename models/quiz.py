from database.db import db


class Quiz(db.Model):
    __tablename__ = "quizzes"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    passing_marks = db.Column(db.Integer, default=60)  # percentage

    course = db.relationship("Course", back_populates="quiz")
    questions = db.relationship("Question", back_populates="quiz", cascade="all, delete-orphan")
    results = db.relationship("Result", back_populates="quiz", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Quiz for course {self.course_id}>"


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    question = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)  # 'a' | 'b' | 'c' | 'd'

    quiz = db.relationship("Quiz", back_populates="questions")

    def __repr__(self):
        return f"<Question {self.id}>"
