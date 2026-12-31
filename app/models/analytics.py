from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, Index
from app.database import Base

class PageView(Base):
    __tablename__ = "page_views"
    id = Column(Integer, primary_key=True)
    visitor_id = Column(String(64), nullable=False, index=True)
    path = Column(String(500), nullable=False, index=True)
    viewed_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)

Index("ix_page_views_viewed_path", PageView.viewed_at, PageView.path)
