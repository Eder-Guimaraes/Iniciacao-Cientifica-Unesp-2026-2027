import json
import os
import time
import logging

import serial

from dotenv import load_dotenv
from pydantic import ValidationError

from app.database.database import SessionLocal
from app.models.readings import Reading
from app.models.alert import Alert
from app.models.event import Event
from app.models.status import Status

from app.schemas.messages import MessageRequest
from app.schemas.reading import ReadingRequest
from app.schemas.status import StatusRequest
from app.schemas.event import EventRequest
from app.schemas.alert import AlertRequest

logger = logging.getLogger(__name__)

load_dotenv()

class SerialService:

    def __init__(self):
        self.serial = None

    def start(self):
        while True:
            try:
                self._connect()

                logger.info("Serial conectada na porta %s", self.serial.port)

                self._read_loop()

            except serial.SerialException:
                logger.warning("Arduino não conectado. Tentando novamente...")
                time.sleep(5)

    def _connect(self):
        self.serial = serial.Serial(
            port=os.getenv("SERIAL_PORT"),
            baudrate=int(os.getenv("SERIAL_BAUDRATE")),
            timeout=1
        )

    def _read_loop(self):
        while True:
            line = self.serial.readline().decode("utf-8").strip()

            if not line:
                continue

            logger.info("Mensagem recebida: %s", line)

            try:
                raw_message = json.loads(line)

                data = MessageRequest.model_validate(raw_message)

                self._process_message(data)

            except json.JSONDecodeError:
                logger.error("JSON inválido recebido da serial.")

            except ValidationError as e:
                logger.error("Mensagem inválida recebida: %s", e)

            except Exception:
                logger.exception("Erro inesperado.")


    def _save_reading(self, data: ReadingRequest):

        db = SessionLocal()

        try:
            reading = Reading(
                setpoint=data.setpoint,
                control_signal=data.control_signal,
                temperature=data.temperature
            )

            db.add(reading)
            db.commit()

        finally:
            db.close()


    def _save_status(self, data: StatusRequest):

        db = SessionLocal()

        try:
            status = Status(
                state = data.state,
                summary = data.summary,
            )

            db.add(status)
            db.commit()

        finally:
            db.close()

    def _save_event(self, data: EventRequest):
    
            db = SessionLocal()
    
            try:
                event = Event( #vamos criar uma model diferente
                    event=data.event,
                    description=data.description,
                )
    
                db.add(event)
                db.commit()
    
            finally:
                db.close()

    def _save_alert(self, data: AlertRequest):

        db = SessionLocal()

        try:
            alert = Alert(
                level=data.level,
                code=data.code,
                description=data.description,
            )

            db.add(alert)
            db.commit()

        finally:
            db.close()
        

    #Função que processa as leituras e decide seu tipo
    def _process_message(self, data: MessageRequest):
        match data.type:

            case "reading":
                reading = ReadingRequest.model_validate(data.data)
                self._save_reading(reading)

            case "status":
                status = StatusRequest.model_validate(data.data)
                self._save_status(status)

            case "event":
                event = EventRequest.model_validate(data.data)
                self._save_event(event)

            case "alert":
                alert = AlertRequest.model_validate(data.data)
                self._save_alert(alert)
            