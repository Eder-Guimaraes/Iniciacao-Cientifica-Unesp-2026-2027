from sqlalchemy import BigInteger, Column, DateTime, Integer, String
from sqlalchemy.orm import relationship
from app.database.database import Base


class Device(Base):
    __tablename__ = "device"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    location = Column(String, nullable=True)
    timeout_seconds = Column(Integer, nullable=False, default=15)
    last_seen_at = Column(DateTime(timezone=True), nullable=True)
    uptime_ms = Column(BigInteger, nullable=True)

    readings = relationship(
        "Reading",
        back_populates="device",
        cascade="all, delete-orphan"
    )
