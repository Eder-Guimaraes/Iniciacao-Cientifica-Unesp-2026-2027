import json
import os
import time

import serial

from dotenv import load_dotenv

from database.database import SessionLocal
from models.readings import Reading

load_dotenv()

def start_serial_service():

    while True:
        try:
            ser = serial.Serial(
                port=os.getenv("SERIAL_PORT"),
                baudrate=int(os.getenv("SERIAL_BAUDRATE")),
                timeout=1
            )

            print("Serial conectada!")

            while True:
                line = ser.readline().decode("utf-8").strip()

                if not line:
                    continue

                print(repr(line))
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

        except serial.SerialException:
            print("Arduino não conectado. Tentando novamente...")
            time.sleep(5)