"""Zadatak 7 - pasivni buzzer. Svira notu sa buzzer/nota, pa potvrdjuje"""
import json
import time

import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO

BROKER = "192.168.x.y"    # IP asistenta
INDEKS = "SV00_2023"
BUZZER_PIN = 16

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)
buzz = GPIO.PWM(BUZZER_PIN, 440)

nota = None               # on_message samo zapamti, petlja svira


def on_connect(client, userdata, flags, rc):
    client.subscribe("buzzer/nota")


def on_message(client, userdata, msg):
    global nota
    nota = json.loads(msg.payload.decode())


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    while True:
        if nota is not None:
            n, nota = nota, None
            buzz.ChangeFrequency(n["frequency"])
            buzz.start(50)
            time.sleep(n["duration"])
            buzz.stop()
            client.publish(f"buzzer/odsvirano/{INDEKS}", json.dumps({"frequency": n["frequency"]}))
        time.sleep(0.01)
except KeyboardInterrupt:
    GPIO.cleanup()
