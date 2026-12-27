from threading import Thread
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.database.database import Base, engine
from app.routers import readings
from app.services.serial_service import SerialService

from app.models.readings import Reading
from app.models.status import Status
from app.models.event import Event
from app.models.alert import Alert

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

serial_service = SerialService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # código executado quando a aplicação inicia
    Thread(
        target=serial_service.start,
        daemon=True
    ).start()

    yield

    # código executado quando a aplicação encerra
    logging.info("Encerrando aplicação...")


app = FastAPI(lifespan=lifespan)

Base.metadata.create_all(bind=engine)

app.include_router(readings.router)