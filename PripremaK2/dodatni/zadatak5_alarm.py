"""Zadatak 5 - PIR + aktivni buzzer. Pokret dok je alarm ukljucen -> poruka + zvuk"""
import json
import time

import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO

BROKER = "192.168.x.y"    # IP asistenta
INDEKS = "SV00_2023"
PIR_PIN = 4
BUZZER_PIN = 17

GPIO.setmode(GPIO.BCM)
GPIO.setup(PIR_PIN, GPIO.IN)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

armed = False


def on_connect(client, userdata, flags, rc):
    client.subscribe("alarm/stanje")


def on_message(client, userdata, msg):
    global armed
    armed = json.loads(msg.payload.decode())["armed"]


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    prev = 0
    while True:
        now = GPIO.input(PIR_PIN)
        if now and not prev and armed:          # 0 -> 1 = pokret pocinje
            client.publish(f"alarm/pokret/{INDEKS}", json.dumps({"motion": True}))
            GPIO.output(BUZZER_PIN, GPIO.HIGH)  # aktivni buzzer: samo struja
            time.sleep(1)
            GPIO.output(BUZZER_PIN, GPIO.LOW)
        prev = now
        time.sleep(0.05)
except KeyboardInterrupt:
    GPIO.cleanup()
