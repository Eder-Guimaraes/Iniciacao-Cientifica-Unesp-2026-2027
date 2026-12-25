import json
import os
import time
import logging

import serial

from dotenv import load_dotenv
from pydantic import ValidationError

from database.database import SessionLocal
from models.readings import Reading

from schemas.messages import MessageRequest
from schemas.reading import ReadingRequest
from schemas.status import StatusRequest
from schemas.event import EventRequest
from schemas.alert import AlertRequest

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

            logger.debug("Mensagem recebida: %s", line)

            try:
                raw_message = json.loads(line)

                data = MessageRequest.model_validate(raw_message)

                self.process_message(data)

            except ValidationError as e:
                logger.error("Mensagem inválida recebida: %s", e)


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
            status = Reading(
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
                event = Reading( #vamos criar uma model diferente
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
            alert = Reading(
                level=data.level,
                code=data.code,
                description=data.description,
            )

            db.add(alert)
            db.commit()

        finally:
            db.close()
        

    #Função que processa as leituras e decide seu tipo
    def process_message(self, data: MessageRequest):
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
            