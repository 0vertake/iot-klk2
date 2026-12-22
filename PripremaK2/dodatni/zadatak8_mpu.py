"""Zadatak 8 - MPU6050. Ukupno ubrzanje preko praga (mpu/prag) -> mpu/udarac"""
import json
import math
import time

import paho.mqtt.client as mqtt
import MPU6050            # iz Vezbe6/MPU6050 (+ MPUConstants.py, Quaternion.py)

BROKER = "192.168.x.y"    # IP asistenta
INDEKS = "SV00_2023"

mpu = MPU6050.MPU6050()
mpu.dmp_initialize()

prag = None               # ne salji nista dok prag ne stigne


def on_connect(client, userdata, flags, rc):
    client.subscribe("mpu/prag")


def on_message(client, userdata, msg):
    global prag
    prag = json.loads(msg.payload.decode())["g"]


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    while True:
        ax, ay, az = (v / 16384.0 for v in mpu.get_acceleration())   # u g
        g = math.sqrt(ax**2 + ay**2 + az**2)
        if prag is not None and g > prag:
            client.publish(f"mpu/udarac/{INDEKS}", json.dumps({"g": round(g, 2)}))
            time.sleep(1)
        time.sleep(0.1)
except KeyboardInterrupt:
    pass
