from threading import Thread
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from database.database import Base, engine
from routers import readings
from services.serial_service import SerialService

from models.readings import Reading
from models.status import Status
from models.event import Event
from models.alert import Alert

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