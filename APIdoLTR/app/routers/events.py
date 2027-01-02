from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.event import EventRequest, EventResponse
from app.services.event_service import EventService

from typing import Annotated

router = APIRouter(
    prefix="/events",
    tags=["Events"]
)

db_dependency = Annotated[Session, Depends(get_db)]

@router.get("/", response_model=list[EventResponse])
def get_events(db: db_dependency):
    return EventService.get_all(db)


@router.get("/{event_id}", response_model=EventResponse)
def get_event(db: db_dependency, event_id: int = Annotated[int, Path(gt=0)]):
    return EventService.get_by_id(db, event_id)


@router.post("/", response_model=EventResponse, status_code=201)
def create_event(event: EventRequest, db: db_dependency):
    return EventService.create(db, event)


@router.delete("/{event_id}", status_code=204)
def delete_event(db: db_dependency, event_id: int = Annotated[int, Path(gt=0)]):
    EventService.delete(db, event_id)