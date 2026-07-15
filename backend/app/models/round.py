from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, UniqueConstraint, func
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class GameRound(Base):
    __tablename__ = "game_rounds"
    __table_args__ = (UniqueConstraint("task_id", "round_number", name="uq_round_task_number"),)

    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey("optimization_tasks.id"), nullable=False, index=True)
    round_number = Column(Integer, nullable=False, index=True)
    status = Column(String(64), nullable=False, default="completed", index=True)
    score_breakdown = Column(JSON, nullable=False, default=dict)
    conflict_points = Column(JSON, nullable=False, default=list)
    adjustment_suggestions = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    task = relationship("OptimizationTask", back_populates="rounds")
    evaluations = relationship("AgentEvaluation", back_populates="round", cascade="all, delete-orphan")
