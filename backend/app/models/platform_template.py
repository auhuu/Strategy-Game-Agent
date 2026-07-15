from sqlalchemy import Boolean, Column, DateTime, Integer, JSON, String, UniqueConstraint, func

from backend.app.db.session import Base


class PlatformTemplate(Base):
    __tablename__ = "platform_templates"
    __table_args__ = (UniqueConstraint("platform", "version", name="uq_platform_template_version"),)

    id = Column(Integer, primary_key=True)
    platform = Column(String(64), nullable=False, index=True)
    version = Column(String(64), nullable=False)
    name = Column(String(120), nullable=False)
    config = Column(JSON, nullable=False, default=dict)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
