from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from models.database import Base


class ExamPaper(Base):
    __tablename__ = "exam_papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    year = Column(Integer)
    subject = Column(String(50))
    total_score = Column(Integer, default=150)
    duration = Column(Integer, default=180)
    description = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<ExamPaper(title='{self.title}', year={self.year})>"
