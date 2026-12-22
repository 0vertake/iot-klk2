"""Zadatak 6 - taster + LED. Taster salje suprotno stanje na led/set, LED slusa led/set"""
import json
import time

import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO

BROKER = "192.168.x.y"    # IP asistenta
TOPIC = "led/set"
BUTTON_PIN = 17
LED_PIN = 27

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)   # pritisnut = 0
GPIO.setup(LED_PIN, GPIO.OUT)

led_on = False


def on_connect(client, userdata, flags, rc):
    client.subscribe(TOPIC)


def on_message(client, userdata, msg):
    global led_on
    led_on = json.loads(msg.payload.decode())["on"]
    GPIO.output(LED_PIN, led_on)


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    while True:
        if GPIO.input(BUTTON_PIN) == 0:                  # pritisnut
            client.publish(TOPIC, json.dumps({"on": not led_on}), retain=True)
            while GPIO.input(BUTTON_PIN) == 0:           # cekaj da se pusti
                time.sleep(0.01)
        time.sleep(0.05)
except KeyboardInterrupt:
    GPIO.cleanup()
