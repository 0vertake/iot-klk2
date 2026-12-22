"""Zadatak 3 - IR daljinski + LCD. Izraz stize preko MQTT-a, cifre + OK salju odgovor"""
import json
import time
from datetime import datetime

import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO

from PCF8574 import PCF8574_GPIO
from Adafruit_LCD1602 import Adafruit_CharLCD

BROKER = "192.168.x.y"        # IP asistenta
INDEKS = "SV12_3456"          # svoj broj indeksa

# IR (ir_receiver.py)
pin = 17
Buttons = [0x300ff22dd, 0x300ffc23d, 0x300ff629d, 0x300ffa857, 0x300ff9867, 0x300ffb04f, 0x300ff6897, 0x300ff02fd, 0x300ff30cf, 0x300ff18e7, 0x300ff7a85, 0x300ff10ef, 0x300ff38c7, 0x300ff5aa5, 0x300ff42bd, 0x300ff4ab5, 0x300ff52ad]
ButtonsNames = ["LEFT", "RIGHT", "UP", "DOWN", "2", "3", "1", "OK", "4", "5", "6", "7", "8", "9", "*", "0", "#"]

GPIO.setmode(GPIO.BCM)
GPIO.setup(pin, GPIO.IN)


def getBinary():
    num1s = 0
    binary = 1
    command = []
    previousValue = 0
    value = GPIO.input(pin)

    while value:
        time.sleep(0.0001)
        value = GPIO.input(pin)

    startTime = datetime.now()

    while True:
        if previousValue != value:
            now = datetime.now()
            pulseTime = now - startTime
            startTime = now
            command.append((previousValue, pulseTime.microseconds))

        if value:
            num1s += 1
        else:
            num1s = 0

        if num1s > 10000:
            break

        previousValue = value
        value = GPIO.input(pin)

    for (typ, tme) in command:
        if typ == 1:
            if tme > 1000:
                binary = binary * 10 + 1
            else:
                binary *= 10

    if len(str(binary)) > 34:
        binary = int(str(binary)[:34])

    return binary


def convertHex(binaryValue):
    tmpB2 = int(str(binaryValue), 2)
    return hex(tmpB2)


def read_button():
    inData = convertHex(getBinary())
    for button in range(len(Buttons)):
        if hex(Buttons[button]) == inData:
            return ButtonsNames[button]
    return None


# LCD (LCD1602.py)
try:
    mcp = PCF8574_GPIO(0x27)
except:
    mcp = PCF8574_GPIO(0x3F)
lcd = Adafruit_CharLCD(pin_rs=0, pin_e=2, pins_db=[4, 5, 6, 7], GPIO=mcp)
mcp.output(3, 1)
lcd.begin(16, 2)

task_id = None
expression = ""
answer = ""


def on_connect(client, userdata, flags, rc):
    client.subscribe("matematika/zadatak")


def on_message(client, userdata, msg):
    global task_id, expression, answer
    data = json.loads(msg.payload.decode())
    task_id = data["task_id"]
    expression = data["expression"]
    answer = ""
    lcd.clear()
    lcd.message(expression)


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    while True:
        button = read_button()
        if task_id is None or button is None:
            continue
        if button.isdigit():
            answer += button
        elif button == "OK" and answer:
            client.publish(f"matematika/odgovor/{INDEKS}", json.dumps({
                "task_id": task_id,
                "answer": int(answer),
            }))
        lcd.clear()
        lcd.message(f"{expression}\n= {answer}")
except KeyboardInterrupt:
    lcd.clear()
    GPIO.cleanup()
