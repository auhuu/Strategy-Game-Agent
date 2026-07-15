from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class ContentCandidate(Base):
    __tablename__ = "content_candidates"
    __table_args__ = (UniqueConstraint("task_id", "version_id", name="uq_candidate_task_version"),)

    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey("optimization_tasks.id"), nullable=False, index=True)
    version_id = Column(String(64), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    topic_tags = Column(JSON, nullable=False, default=list)
    cover_suggestion = Column(Text, nullable=False)
    strategy_tags = Column(JSON, nullable=False, default=list)
    revision_reason = Column(Text, nullable=False)
    risk_warning = Column(Text, nullable=False)
    publishing_suggestion = Column(Text, nullable=False)
    overall_score = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    task = relationship("OptimizationTask", back_populates="candidates")
    evaluations = relationship("AgentEvaluation", back_populates="candidate")
