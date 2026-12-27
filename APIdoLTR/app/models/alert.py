from app.database.database import Base
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, UTC

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key = True, index = True)

    level = Column(String, nullable=False)
    code = Column(String)
    description = Column(String)

    timestamp = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)