"""Zadatak 4 - DHT11. Na svakih N sekundi (dht/interval) salje merenje"""
import json
import time

import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO
import LA_DHT as DHT      # iz Vezbe3/dht

BROKER = "192.168.x.y"    # IP asistenta
INDEKS = "SV00_2023"

GPIO.setmode(GPIO.BCM)
dht = DHT.DHT(17)

interval = 2              # dok asistent ne posalje svoj


def on_connect(client, userdata, flags, rc):
    client.subscribe("dht/interval")


def on_message(client, userdata, msg):
    global interval
    interval = json.loads(msg.payload.decode())["seconds"]


client = mqtt.Client()   # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

try:
    while True:
        if dht.readDHT11() == dht.DHTLIB_OK:
            client.publish(f"dht/merenje/{INDEKS}", json.dumps({
                "temperature": dht.temperature,
                "humidity": dht.humidity,
            }))
        time.sleep(interval)
except KeyboardInterrupt:
    GPIO.cleanup()
