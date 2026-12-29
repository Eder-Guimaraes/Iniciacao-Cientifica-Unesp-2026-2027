from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.status import Status

from datetime import datetime


class StatusService:

    def get_all_status(self, db: Session, start: datetime | None = None, end: datetime | None = None):
        query = db.query(Status)
        
        if start is not None and end is not None:
            query = query.filter((Status.timestamp >= start) & (Status.timestamp <= end))
            return query.all()

        elif start is not None and end is None:
            query = query.filter(Status.timestamp >= start).order_by(Status.timestamp.asc()).limit(50)
            return query.all()

        elif start is None and end is None:
            query = query.order_by(Status.timestamp.desc()).limit(50)
            return query.all()

        else:
            raise HTTPException(status_code=400, detail="O parâmetro 'end' só pode ser utilizado junto com 'start'.")

    def get_latest_reading(self, db: Session):
        status = (
            db.query(Status)
            .order_by(Status.id.desc())
            .first()
        )

        if status is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No status found."
            )

        return status