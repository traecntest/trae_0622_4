from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.database import Base


class StudyRecord(Base):
    __tablename__ = "study_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exam_paper_id = Column(Integer, ForeignKey("exam_papers.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    action = Column(String(50))
    is_correct = Column(Integer)
    time_spent = Column(Integer)
    detail = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User")
    exam_paper = relationship("ExamPaper")
    question = relationship("Question")

    def __repr__(self):
        return f"<StudyRecord(user_id={self.user_id}, action='{self.action}')>"
