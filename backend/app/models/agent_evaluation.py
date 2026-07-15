from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class AgentEvaluation(Base):
    __tablename__ = "agent_evaluations"

    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey("optimization_tasks.id"), nullable=False, index=True)
    round_id = Column(Integer, ForeignKey("game_rounds.id"), nullable=False, index=True)
    candidate_id = Column(Integer, ForeignKey("content_candidates.id"), nullable=True, index=True)
    agent_name = Column(String(64), nullable=False, index=True)
    candidate_version_id = Column(String(64), nullable=True, index=True)
    raw_output = Column(JSON, nullable=False, default=dict)
    structured_result = Column(JSON, nullable=False, default=dict)
    score = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    task = relationship("OptimizationTask", back_populates="evaluations")
    round = relationship("GameRound", back_populates="evaluations")
    candidate = relationship("ContentCandidate", back_populates="evaluations")
