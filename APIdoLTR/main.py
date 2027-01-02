from threading import Thread
from contextlib import asynccontextmanager
from app.core.logging import setup_logging

from fastapi import FastAPI
import logging

from app.database.database import Base, engine
from app.routers import readings
from app.routers import heartbeat
from app.routers import events
from app.services.serial_service import SerialService

from app.models.readings import Reading
from app.models.device import Device
from app.models.event import Event
from app.models.alert import Alert

logger = logging.getLogger(__name__)

setup_logging()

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
    logger.info("Encerrando aplicação...")


app = FastAPI(lifespan=lifespan)

Base.metadata.create_all(bind=engine)

app.include_router(readings.router)
app.include_router(heartbeat.router)
app.include_router(events.router)