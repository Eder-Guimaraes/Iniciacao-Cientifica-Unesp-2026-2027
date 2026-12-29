from fastapi import APIRouter, Depends, Path, Query
from app.database.database import SessionLocal
from sqlalchemy.orm import Session
from app.services.reading_service import ReadingService
from app.schemas.reading import ReadingResponse

from typing import Annotated, Optional
from datetime import datetime

router = APIRouter(prefix="/readings", tags=["Readings Managment"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

reading_service = ReadingService()

#os getis
@router.get("/", response_model=list[ReadingResponse])
def get_all_readings(
    db: db_dependency, 
    start: Optional[datetime] = Query(None), 
    end: Optional[datetime] = Query(None)
):
    return reading_service.get_all_readings(db, start, end)

@router.get("/latest", response_model=ReadingResponse)
def get_latest_reading(db: db_dependency):
    return reading_service.get_latest_reading(db)

@router.get("/{reading_id}", response_model=ReadingResponse)
def get_reading_by_id(db: db_dependency, reading_id: Annotated[int, Path(gt=0)]):
    return reading_service.get_reading_by_id(db, reading_id)