from threading import Thread
from contextlib import asynccontextmanager

from fastapi import FastAPI

from database.database import Base, engine
from routers import readings
from services.serial_service import SerialService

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
    print("Encerrando aplicação...")


app = FastAPI(lifespan=lifespan)

Base.metadata.create_all(bind=engine)

app.include_router(readings.router)