import time
import serial

from APIdoLTR.app.database.database import SessionLocal
from APIdoLTR.app.models.readings import Reading

arduino = serial.Serial(port='COM4', baudrate=115200, timeout=.1)
time.sleep(2)

def write_read(x): 
	arduino.write(bytes(x, 'utf-8')) 
	time.sleep(1) 
	data = arduino.readline().decode("ascii").strip() 
	return float(data) 

def generate_reading():

    db = SessionLocal()

    try:
        reading = Reading(
            setpoint=write_read('0'),
            control_signal=write_read('2'),
            temperature=write_read('1')
        )

        db.add(reading)
        db.commit()

        print(
            f"Salvo: temperatura={reading.temperature} "
            f"controle={reading.control_signal}"
        )

    finally:
        db.close()


while True:
    generate_reading()
    time.sleep(2)