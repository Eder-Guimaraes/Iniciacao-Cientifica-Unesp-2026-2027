from app.database.database import Base
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, UTC

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key = True, index = True)

    event = Column(String, nullable=False)
    description = Column(String, nullable=False)

    timestamp = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)