import json
import os
import time

import serial

from dotenv import load_dotenv

from database.database import SessionLocal
from models.readings import Reading

load_dotenv()


class SerialService:

    def __init__(self):
        self.serial = None

    def start(self):
        while True:
            try:
                self._connect()

                print("Serial conectada!")

                self._read_loop()

            except serial.SerialException:
                print("Arduino não conectado. Tentando novamente...")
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

            print(repr(line))

            self._save_reading(line)

    def _save_reading(self, line: str):
        data = json.loads(line)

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