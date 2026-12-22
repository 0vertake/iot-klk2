import paho.mqtt.client as mqtt

import json
import paho.mqtt.subscribe as subscribe


import RPi.GPIO as GPIO
import time


#disable warnings (optional)
GPIO.setwarnings(False)

GPIO.setmode(GPIO.BCM)

RED_PIN = 26
GREEN_PIN = 13
BLUE_PIN = 19

pins = [RED_PIN, GREEN_PIN, BLUE_PIN]

#set pins as outputs
GPIO.setup(RED_PIN, GPIO.OUT)
GPIO.setup(GREEN_PIN, GPIO.OUT)
GPIO.setup(BLUE_PIN, GPIO.OUT)

pwms = []
for pin in pins:
    pwms.append(GPIO.PWM(pin, 100))
    pwms[-1].start(0)

# these GPIO pins are connected to the keypad
# change these according to your connections!
R1 = 25
R2 = 8
R3 = 7
R4 = 1

rows = [R1, R2, R3, R4]

C1 = 12
C2 = 16
C3 = 20
C4 = 21

cols = [C1, C2, C3, C4]

GPIO.setup(R1, GPIO.OUT)
GPIO.setup(R2, GPIO.OUT)
GPIO.setup(R3, GPIO.OUT)
GPIO.setup(R4, GPIO.OUT)

# Make sure to configure the input pins to use the internal pull-down resistors

GPIO.setup(C1, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
GPIO.setup(C2, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
GPIO.setup(C3, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
GPIO.setup(C4, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

colors = {
    "1": [255, 0, 0],
    "2": [0, 255, 0],
    "3": [0, 0, 255],
    "4": [255, 0, 255],
    "5": [0, 255, 255],
    "6": [255, 255, 255],
    "7": [122, 0, 0],
    "8": [0, 122, 0],
    "9": [0, 0, 122]
}

keys = [["1","2","3","A"], ["4","5","6","B"], ["7","8","9","C"], ["*","0","#","D"]]

def read_key():
    for row, chars in zip(rows, keys):
        GPIO.output(row, GPIO.HIGH)
        for col, ch in zip(cols, chars):
            if GPIO.input(col) == 1:
                while GPIO.input(col) == 1:
                    time.sleep(0.1)
                GPIO.output(row, GPIO.LOW)
                return ch
        GPIO.output(row, GPIO.LOW)

    return None
            

# msg = subscribe.simple("paho/test/simple", hostname="localhost")
# print("%s %s" % (msg.topic, msg.payload))

# The callback for when the client receives a CONNACK response from the server.
def on_connect(client, userdata, flags, rc):
    print("Connected with result code "+str(rc))

    # Subscribing in on_connect() means that if we lose the connection and
    # reconnect then subscriptions will be renewed.
    client.subscribe("/boja/set")

# The callback for when a PUBLISH message is received from the server.
def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    set_color(data["r"], data["g"], data["b"])

def set_color(r, g, b):
    for pwm, val in zip(pwms, [r,g,b]):
        pwm.ChangeDutyCycle(val * 100 /255)

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)

client.loop_start()

try:
    while True:
        key = read_key()
        if key in colors:
            client.publish("/boja/set",
                        json.dumps({
                "r": colors[key][0],
                "g": colors[key][1],
                "b": colors[key][2]
                }),
                            retain=True)
        time.sleep(0.05)
except KeyboardInterrupt:
    GPIO.cleanup()