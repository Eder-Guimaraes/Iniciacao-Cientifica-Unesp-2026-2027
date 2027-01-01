from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.readings import Reading

from datetime import datetime

class ReadingService:

    def get_all_readings(self, db: Session, start: datetime | None = None, end: datetime | None = None):
        query = db.query(Reading)

        if start is not None and end is not None:
            query = query.filter((Reading.timestamp >= start) & (Reading.timestamp <= end))
            return query.all()

        elif start is not None and end is None:
            query = query.filter(Reading.timestamp >= start).order_by(Reading.timestamp.asc()).limit(50)
            return query.all()

        elif start is None and end is None:
            query = query.order_by(Reading.timestamp.desc()).limit(50)
            return query.all()

        else:
            raise HTTPException(status_code=400, detail="O parâmetro 'end' só pode ser utilizado junto com 'start'.")

    def get_latest_reading(self, db: Session):
        reading = (
            db.query(Reading)
            .order_by(Reading.timestamp.desc())
            .first()
        )

        if reading is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No readings found."
            )

        return reading

    def get_reading_by_id(self, db: Session, reading_id: int):
        reading = db.query(Reading).filter(Reading.id == reading_id).first()

        if reading is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Reading {reading_id} not found."
            )

        return reading