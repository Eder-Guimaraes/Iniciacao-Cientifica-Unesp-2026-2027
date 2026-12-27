from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.readings import Reading

class ReadingService:

    def get_all_readings(self, db: Session):
        readings = (
            db.query(Reading)
            .order_by(Reading.id.desc())
            .limit(50)
            .all()
        )
        
        return readings

    def get_latest_reading(self, db: Session):
        reading = (
            db.query(Reading)
            .order_by(Reading.id.desc())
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