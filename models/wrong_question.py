from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.database import Base


class WrongQuestion(Base):
    __tablename__ = "wrong_questions"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user_answer = Column(Text)
    error_reason = Column(String(500))
    error_tags = Column(String(200))
    master_status = Column(String(20), default="not_understand")
    review_count = Column(Integer, default=0)
    next_review_time = Column(DateTime)
    last_review_time = Column(DateTime)
    related_video_url = Column(String(500))
    notes = Column(Text)
    is_archived = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    question = relationship("Question")
    user = relationship("User")

    def __repr__(self):
        return f"<WrongQuestion(question_id={self.question_id}, status='{self.master_status}')>"
