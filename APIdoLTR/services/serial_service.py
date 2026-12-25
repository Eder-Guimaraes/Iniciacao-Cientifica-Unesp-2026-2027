import json
import os
import time
import logging

import serial

from dotenv import load_dotenv

from database.database import SessionLocal
from models.readings import Reading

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

            logging.info(repr(line))

            data = json.loads(line)

            self.process_message(data)


    def _save_reading(self, data: dict):

        db = SessionLocal()

        try:
            reading = Reading(
                setpoint=data["setpoint"],
                control_signal=data["control_signal"],
                temperature=data["temperature"]
            )

            db.add(reading)
            db.commit()

        finally:
            db.close()


    def _save_status(self, data: dict):

        db = SessionLocal()

        try:
            status = Reading(
                state = data["state"],
                summary = data["summary"],
            )

            db.add(status)
            db.commit()

        finally:
            db.close()

    def _save_event(self, data: dict):
    
            db = SessionLocal()
    
            try:
                event = Reading( #vamos criar uma model diferente
                    event=data["event"],
                    description=data["description"],
                )
    
                db.add(event)
                db.commit()
    
            finally:
                db.close()

    def _save_alert(self, data: dict):

        db = SessionLocal()

        try:
            alert = Reading(
                level=data["level"],
                code=data["code"],
                description=data["description"],
            )

            db.add(alert)
            db.commit()

        finally:
            db.close()
        

    #Função que processa as leituras e decide seu tipo
    def process_message(self, data: dict):
        match data["type"]:

            case "reading":
                self._save_reading(data["data"])

            case "status":
                self._save_status(data["data"])

            case "event":
                self._save_event(data["data"])

            case "alert":
                self._save_alert(data["data"])

            case _:
                logger.error(f"Tipo de mensagem desconhecido: {data['type']}")
            