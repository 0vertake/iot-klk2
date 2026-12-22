"""Zadatak 2 - UDS + LCD. Cilj stize preko MQTT-a, Enter salje rezultat"""
import json
import time

import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO

from PCF8574 import PCF8574_GPIO
from Adafruit_LCD1602 import Adafruit_CharLCD

BROKER = "192.168.x.y"        # IP asistenta
INDEKS = "SV12_3456"          # svoj broj indeksa

# UDS (uds.py)
GPIO.setmode(GPIO.BCM)
TRIG_PIN = 4
ECHO_PIN = 17
GPIO.setup(TRIG_PIN, GPIO.OUT)
GPIO.setup(ECHO_PIN, GPIO.IN)


def get_distance(timeout=0.04):
    GPIO.output(TRIG_PIN, False)
    time.sleep(0.05)

    GPIO.output(TRIG_PIN, True)
    time.sleep(0.00001)
    GPIO.output(TRIG_PIN, False)

    deadline = time.time() + timeout
    while GPIO.input(ECHO_PIN) == 0:
        if time.time() > deadline:
            return None
    pulse_start = time.time()

    deadline = pulse_start + timeout
    while GPIO.input(ECHO_PIN) == 1:
        if time.time() > deadline:
            return None
    pulse_end = time.time()

    return (pulse_end - pulse_start) * 34300 / 2


# LCD (LCD1602.py)
try:
    mcp = PCF8574_GPIO(0x27)
except:
    mcp = PCF8574_GPIO(0x3F)
lcd = Adafruit_CharLCD(pin_rs=0, pin_e=2, pins_db=[4, 5, 6, 7], GPIO=mcp)
mcp.output(3, 1)
lcd.begin(16, 2)

target = None


def on_connect(client, userdata, flags, rc):
    client.subscribe("rastojanje/zadatak")


def on_message(client, userdata, msg):
    global target
    target = json.loads(msg.payload.decode())["target_cm"]
    lcd.clear()
    lcd.message(f"Cilj: {target} cm")


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    while True:
        input("Enter = zavrsi pokusaj")
        distance = get_distance()
        if target is None or distance is None:
            continue
        client.publish(f"rastojanje/rezultat/{INDEKS}", json.dumps({
            "target_cm": target,
            "measured_cm": round(distance, 1),
            "error_cm": round(abs(distance - target), 1),
        }))
        lcd.clear()
        lcd.message(f"Cilj: {target} cm\nIzmereno: {distance:.1f}")
except KeyboardInterrupt:
    lcd.clear()
    GPIO.cleanup()
