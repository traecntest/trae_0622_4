from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    exam_paper_id = Column(Integer, ForeignKey("exam_papers.id"))
    question_number = Column(Integer)
    question_type = Column(String(20))
    content = Column(Text, nullable=False)
    options = Column(Text)
    correct_answer = Column(Text)
    analysis = Column(Text)
    knowledge_point_ids = Column(String(200))
    difficulty = Column(Integer, default=3)
    score = Column(Integer, default=5)
    created_at = Column(DateTime, server_default=func.now())

    exam_paper = relationship("ExamPaper", backref="questions")

    def __repr__(self):
        return f"<Question(id={self.id}, type='{self.question_type}')>"
