import Adafruit_LCD1602 as ada
import PCF8574 as pcf
import json
import paho.mqtt.client as mqtt

PCF8574_address = 0x27
PCF8574A_address = 0x3F

#-----------------------------------------#
# Name - IR-Finalized.py
# Description - The finalized code to read data from an IR sensor and then reference it with stored values
# Author - Lime Parallelogram
# License - Completely Free
# Date - 12/09/2019
#------------------------------------------------------------#
# Imports modules
import RPi.GPIO as GPIO
from datetime import datetime
import time

# Static program vars
pin = 17
Buttons = [0x300ff22dd, 0x300ffc23d, 0x300ff629d, 0x300ffa857, 0x300ff9867, 0x300ffb04f, 0x300ff6897, 0x300ff02fd, 0x300ff30cf, 0x300ff18e7, 0x300ff7a85, 0x300ff10ef, 0x300ff38c7, 0x300ff5aa5, 0x300ff42bd, 0x300ff4ab5, 0x300ff52ad]  # HEX code list
ButtonsNames = ["LEFT",   "RIGHT",      "UP",       "DOWN",       "2",          "3",          "1",        "OK",        "4",         "5",         "6",         "7",         "8",          "9",        "*",         "0",        "#"]  # String list in same order as HEX list

# Sets up GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(pin, GPIO.IN)

# Gets binary value


def getBinary():
    # Internal vars
    num1s = 0  # Number of consecutive 1s read
    binary = 1  # The binary value
    command = []  # The list to store pulse times in
    previousValue = 0  # The last value
    value = GPIO.input(pin)  # The current value

    # Waits for the sensor to pull pin low
    while value:
        time.sleep(0.0001) # This sleep decreases CPU utilization immensely
        value = GPIO.input(pin)
        
    # Records start time
    startTime = datetime.now()
    
    while True:
        # If change detected in value
        if previousValue != value:
            now = datetime.now()
            pulseTime = now - startTime #Calculate the time of pulse
            startTime = now #Reset start time
            command.append((previousValue, pulseTime.microseconds)) #Store recorded data
            
        # Updates consecutive 1s variable
        if value:
            num1s += 1
        else:
            num1s = 0
        
        # Breaks program when the amount of 1s surpasses 10000
        if num1s > 10000:
            break
            
        # Re-reads pin
        previousValue = value
        value = GPIO.input(pin)
        
    # Converts times to binary
    for (typ, tme) in command:
        if typ == 1: #If looking at rest period
            if tme > 1000: #If pulse greater than 1000us
                binary = binary *10 +1 #Must be 1
            else:
                binary *= 10 #Must be 0
            
    if len(str(binary)) > 34: #Sometimes, there is some stray characters
        binary = int(str(binary)[:34])
        
    return binary
    
# Convert value to hex
def convertHex(binaryValue):
    tmpB2 = int(str(binaryValue),2) #Temporarely propper base 2
    return hex(tmpB2)

def read_button():
    inData = convertHex(getBinary()) #Runs subs to get incoming hex value
    for button in range(len(Buttons)):#Runs through every value in list
        if hex(Buttons[button]) == inData: #Checks this against incoming
            return ButtonsNames[button] #Prints corresponding english name for button
    return None

try:
    mcp = pcf.PCF8574_GPIO(PCF8574_address)
except:
    try:
        mcp = pcf.PCF8574_GPIO(PCF8574A_address)
    except:
        print ('I2C Address Error !')
        exit(1)
lcd = ada.Adafruit_CharLCD(pin_rs=0, pin_e=2, pins_db=[4,5,6,7], GPIO=mcp)
mcp.output(3,1)
lcd.begin(16,2) 

task_id = None
expression = None
answer = None


def on_connect(client, userdata, flags, rc):
    client.subscribe("matematika/zadatak")

def on_message(client, userdata, msg):
    global task_id, expression, answer
    task = json.loads(msg.payload.decode())
    task_id = task["task_id"]
    expression = task["expression"]
    answer = ""
    lcd.clear()
    lcd.message(expression)

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883, 60)
client.loop_start()

try:
    while True:
        button = read_button()
        if expression is None or button is None:
            continue
        elif button.isdigit():
            answer += button
        elif button == "OK" and answer:
            client.publish("matematika/odgovor/SV12_3456", json.dumps({
                "task_id" : task_id,
                "answer" : int(answer)
            }))
        lcd.clear()
        lcd.message(f"{expression}\n= {answer}")
except KeyboardInterrupt:
    lcd.clear()
    GPIO.cleanup()