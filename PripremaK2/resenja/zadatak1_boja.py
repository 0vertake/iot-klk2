"""Zadatak 1 - RGB LED + keypad. Taster 0-7 = boja, salje se odmah na /boja/set (retained)"""
import json
import time

import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO

BROKER = "192.168.x.y"        # IP asistenta
TOPIC = "/boja/set"

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# RGB (RGB_led.py) - crvena sa 12 na 26, jer je 12 keypad C1
RGB_PINS = [26, 13, 19]
for pin in RGB_PINS:
    GPIO.setup(pin, GPIO.OUT)
pwms = [GPIO.PWM(pin, 100) for pin in RGB_PINS]
for p in pwms:
    p.start(0)

# keypad (tastatura.py)
ROWS = [25, 8, 7, 1]
COLS = [12, 16, 20, 21]
KEYS = [["1", "2", "3", "A"], ["4", "5", "6", "B"], ["7", "8", "9", "C"], ["*", "0", "#", "D"]]
for pin in ROWS:
    GPIO.setup(pin, GPIO.OUT)
for pin in COLS:
    GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

BOJE = {
    "0": (0, 0, 0),
    "1": (255, 0, 0),
    "2": (0, 255, 0),
    "3": (0, 0, 255),
    "4": (255, 255, 0),
    "5": (255, 0, 255),
    "6": (0, 255, 255),
    "7": (255, 255, 255),
}


def set_color(r, g, b):
    for p, v in zip(pwms, (r, g, b)):
        p.ChangeDutyCycle(v * 100 / 255)   # zajednicka anoda (boje obrnute)? -> 100 - v * 100 / 255


def read_key():
    for row, chars in zip(ROWS, KEYS):
        GPIO.output(row, GPIO.HIGH)
        for col, ch in zip(COLS, chars):
            if GPIO.input(col) == 1:
                while GPIO.input(col) == 1:    # cekaj da se pusti
                    time.sleep(0.01)
                GPIO.output(row, GPIO.LOW)
                return ch
        GPIO.output(row, GPIO.LOW)
    return None


def on_connect(client, userdata, flags, rc):
    client.subscribe(TOPIC)


def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    set_color(data["r"], data["g"], data["b"])


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    while True:
        key = read_key()
        if key in BOJE:
            r, g, b = BOJE[key]
            client.publish(TOPIC, json.dumps({"r": r, "g": g, "b": b}), retain=True)
        time.sleep(0.05)
except KeyboardInterrupt:
    GPIO.cleanup()
