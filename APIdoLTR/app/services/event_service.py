from app.models.event import Event
from app.schemas.event import EventRequest

from sqlalchemy.orm import Session

from fastapi import HTTPException

class EventService:
    
    def get_all(db: Session):
        return (
            db.query(Event)
            .order_by(Event.timestamp.desc())
            .all()
        )
    

    def get_by_id(db: Session, event_id: int):
        event = (
            db.query(Event)
            .filter(Event.id == event_id)
            .first()
        )

        if not event:
            raise HTTPException(
                status_code=404,
                detail="Evento não encontrado."
            )

        return event


    def create(db: Session, event: EventRequest):
        db_event = Event(**event.model_dump())
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        return db_event


    def delete(db: Session, event_id: int):
        event = (
            db.query(Event)
            .filter(Event.id == event_id)
            .first()
        )

        if not event:
            raise HTTPException(
                status_code=404,
                detail="Evento não encontrado."
            )

        db.delete(event)
        db.commit()