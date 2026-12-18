from threading import Thread
from contextlib import asynccontextmanager

from fastapi import FastAPI

from database.database import Base, engine
from routers import readings
from services.serial_service import start_serial_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    # código executado quando a aplicação inicia
    Thread(
        target=start_serial_service,
        daemon=True
    ).start()

    yield

    # código executado quando a aplicação encerra
    print("Encerrando aplicação...")


app = FastAPI(lifespan=lifespan)

Base.metadata.create_all(bind=engine)

app.include_router(readings.router)