# listener.py  →  pip install pyserial
import serial
import sqlite3
import json
from datetime import datetime

DB_PATH  = "vuelo.db"
PUERTO   = "COM3"        # Linux: /dev/ttyUSB0  |  Mac: /dev/cu.usbserial-...
BAUDRATE = 115200

# Crear tabla si no existe
con = sqlite3.connect(DB_PATH)
con.execute("""
    CREATE TABLE IF NOT EXISTS mediciones (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_esp  INTEGER,
        ts_pc   TEXT,
        temp    REAL, pres REAL, hum REAL, alt REAL,
        ax REAL, ay REAL, az REAL,
        gx REAL, gy REAL, gz REAL
    )
""")
con.commit()

print(f"Escuchando en {PUERTO}...")
ser = serial.Serial(PUERTO, BAUDRATE, timeout=2)

while True:
    linea = ser.readline().decode("utf-8", errors="ignore").strip()
    if not linea:
        continue
    try:
        d = json.loads(linea)
        con.execute("""
            INSERT INTO mediciones
            (ts_esp, ts_pc, temp, pres, hum, alt, ax, ay, az, gx, gy, gz)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            d["ts"], datetime.now().isoformat(),
            d["temp"], d["pres"], d["hum"], d["alt"],
            d["ax"], d["ay"], d["az"],
            d["gx"], d["gy"], d["gz"]
        ))
        con.commit()
        print(f"Alt: {d['alt']:.1f}m  Temp: {d['temp']:.1f}°C  Az: {d['az']:.2f}")
    except (json.JSONDecodeError, KeyError):
        pass  # ignora líneas corruptas o de debug