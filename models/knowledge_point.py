from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from models.database import Base


class KnowledgePoint(Base):
    __tablename__ = "knowledge_points"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    category = Column(String(50))
    parent_id = Column(Integer, ForeignKey("knowledge_points.id"))
    description = Column(String(500))

    parent = relationship("KnowledgePoint", remote_side=[id], backref="children")

    def __repr__(self):
        return f"<KnowledgePoint(name='{self.name}', category='{self.category}')>"
