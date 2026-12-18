from fastapi import APIRouter, Depends, HTTPException, Path
from models.readings import Reading
from database.database import SessionLocal
from sqlalchemy.orm import Session
from schemas.reading import ReadingRequest

from starlette import status
from typing import Annotated

router = APIRouter(prefix="/readings", tags=["Readings Managment"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

#os getis
@router.get("/")
def get_all_readings(db: db_dependency):
    readings = (
        db.query(Reading)
        .order_by(Reading.id.desc())
        .limit(50)
        .all()
    )

    return readings

@router.get("/latest")
def get_latest_reading(db: db_dependency):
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

@router.get("/{reading_id}")
def get_by_id_read(db: db_dependency, reading_id: Annotated[int, Path(gt=0)]):
    reading = db.query(Reading).filter(Reading.id == reading_id).first()

    if reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Reading {reading_id} not found."
        )

    return reading