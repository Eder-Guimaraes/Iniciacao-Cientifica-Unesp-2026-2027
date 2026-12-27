from app.database.database import Base
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, UTC

class Status(Base):
    __tablename__ = "system_status"

    id = Column(Integer, primary_key=True, index=True)

    state = Column(String, nullable=False)
    summary = Column(String)

    timestamp = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)