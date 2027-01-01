from app.database.database import Base
from sqlalchemy import Column, Integer, Float, DateTime, String
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

from datetime import datetime, UTC

class Reading(Base):
    __tablename__ = "readings"

    id = Column(Integer, primary_key=True, index=True)

    device_id = Column(
        String,
        ForeignKey("device.id"),
        nullable=False,
        index=True
    )

    setpoint = Column(Float, nullable=False)
    control_signal = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)

    timestamp = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC))

    device = relationship(
        "Device",
        back_populates="readings"
    )