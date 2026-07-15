from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class OptimizationTask(Base):
    __tablename__ = "optimization_tasks"

    id = Column(Integer, primary_key=True)
    content_goal = Column(Text, nullable=False)
    platform = Column(String(64), nullable=False, index=True)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=True, index=True)
    mode = Column(String(64), nullable=False, default="single_round")
    status = Column(String(64), nullable=False, default="pending", index=True)
    existing_content = Column(Text, nullable=True)
    optimization_goal = Column(Text, nullable=True)
    constraints = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    user_profile = relationship("UserProfile", back_populates="tasks")
    candidates = relationship("ContentCandidate", back_populates="task", cascade="all, delete-orphan")
    rounds = relationship("GameRound", back_populates="task", cascade="all, delete-orphan")
    evaluations = relationship("AgentEvaluation", back_populates="task", cascade="all, delete-orphan")
