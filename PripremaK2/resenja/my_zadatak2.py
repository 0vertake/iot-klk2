import RPi.GPIO as GPIO
import Adafruit_LCD1602 as ada
import PCF8574 as pcf
import time
import json


import paho.mqtt.client as mqtt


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

try:
	mcp = pcf.PCF8574_GPIO(0x27)
except:
	try:
		mcp = pcf.PCF8574_GPIO(0x3F)
	except:
		print ('I2C Address Error !')
		exit(1)
# Create LCD, passing in MCP GPIO adapter.
lcd = ada.Adafruit_CharLCD(pin_rs=0, pin_e=2, pins_db=[4,5,6,7], GPIO=mcp)
mcp.output(3,1)     # turn on LCD backlight
lcd.begin(16,2)   

# msg = subscribe.simple("paho/test/simple", hostname="localhost")
# print("%s %s" % (msg.topic, msg.payload))

# The callback for when the client receives a CONNACK response from the server.
def on_connect(client, userdata, flags, rc):
    print("Connected with result code "+str(rc))
    client.subscribe("rastojanje/zadatak")

target = None

# The callback for when a PUBLISH message is received from the server.
def on_message(client, userdata, msg):
    global target
    target = int(json.loads(msg.payload.decode())["target_cm"])
    lcd.clear()
    lcd.message(f"Cilj: {target} cm")

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)

# Blocking call that processes network traffic, dispatches callbacks and
# handles reconnecting.
# Other loop*() functions are available that give a threaded interface and a
# manual interface.
client.loop_start()

try:
    while True:
        input("Press enter to measure")
        
        measured_cm = get_distance()
        if target is None or measured_cm is None:
             continue
        
        measured_cm = round(measured_cm, 1)
        client.publish("rastojanje/rezultat/SV12_3456", json.dumps({
            "target_cm" : target,
            "measured_cm" : measured_cm,
            "error_cm": abs(target - measured_cm)
        }))
        lcd.clear()
        lcd.message(f"Cilj: {target} cm\nIzmereno: {measured_cm}")

except KeyboardInterrupt:
     GPIO.cleanup()