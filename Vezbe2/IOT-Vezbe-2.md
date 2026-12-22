# IOT-Vezbe-2


## Slajd 1

INŽENJERSTVO

SOFTVERA ZA INTERNET / WEB OF

THINGS

Vežbe 2

![slajd 1](IOT-Vezbe-2_slajdovi/slajd_01.png)


## Slajd 2

BUTTON (DUGMENCE)

![slajd 2](IOT-Vezbe-2_slajdovi/slajd_02.png)


## Slajd 3

PULL-UP VS PULL-DOWN OTPORNICI

Pull-Up otpornici Pull-Down otpornici

Povežite između I/O pina i + napona, s otvorenim prekidačem povezanim između I/O pina i uzemljenja.

Povežite između I/O pina i uzemljenja, s otvorenim prekidačem povezanim između I/O pina i + napona.

Održava ulaz "Visokim" Održava ulaz "Niskim"

Češće korišćeni Ređe korišćeni


## Slajd 4

BUTTON (DUGMENCE)

◦Pull-Up wiring

![slajd 4](IOT-Vezbe-2_slajdovi/slajd_04.png)


## Slajd 5

Zadatak1 - code

import RPi.GPIO as GPIO

def button_pressed(event):

print("BUTTON PRESS DETECTED")

PORT_BUTTON = 17 GPIO.setmode(GPIO.BCM) GPIO.setup(PORT_BUTTON, GPIO.IN, pull_up_down = GPIO.PUD_UP) GPIO.add_event_detect(PORT_BUTTON, GPIO.FALLING, callback = button_pressed, bouncetime = 100)

input("Press any key to exit...")


## Slajd 6

BUZZER

![slajd 6](IOT-Vezbe-2_slajdovi/slajd_06.png)


## Slajd 7

Aktivni i pasivni Buzzer

◦Aktivni buzzer ima ugrađen oscilator, tako da je dovoljno da mu dovedemo jednostmernu struju kako bi ispuštao zvuk.

◦Pasivni buzzer nema ugrađen oscilator, negoje građen nalik na zvučnik. Oscilovanjem signala upravljamo frenkvencijom zvuka koji ispušta.

◦Uvek ispušta zvuk iste frekvencije

![slajd 7](IOT-Vezbe-2_slajdovi/slajd_07.png)


## Slajd 8

ZADATAK2

- WIRING

![slajd 8](IOT-Vezbe-2_slajdovi/slajd_08.png)


## Slajd 9

Zadatak 2 – active buzzer code

import RPi.GPIO as GPIO import time

GPIO.setmode(GPIO.BCM) buzzer_pin = 17 GPIO.setup(buzzer_pin, GPIO.OUT)

◦Možemo izmeniti frekvenciju percipiranog zvuka paljenjem/gašenjem buzzer-a odgovarajućom frekvencijom

def buzz(pitch, duration):

◦Rezultuje niskim kvalitetom zvuka

period = 1.0 / pitch delay = period / 2 cycles = int(duration * pitch) for i in range(cycles): GPIO.output(buzzer_pin, True) time.sleep(delay) GPIO.output(buzzer_pin, False) time.sleep(delay)

try:

while True: pitch = 440 duration = 0.1 buzz(pitch, duration) time.sleep(1) except KeyboardInterrupt:

GPIO.cleanup()


## Slajd 10

Impulsno širinska modulacija - Pulse Width Modulation (PWM)

◦Služi da od digitalnog signala napravimo analogni, tako što se visokom frekvencijom na izlazu šalju 1 ili 0

◦Frekvencija nam određuje koliko često menjamo signal

◦Radni ciklus (Duty Cycle) nam određuje odnos između trajanja 1 i 0

![slajd 10](IOT-Vezbe-2_slajdovi/slajd_10.png)


## Slajd 11

Passive buzzer code

import RPi.GPIO as GPIO import time

GPIO.setmode(GPIO.BCM) BUZZER_PIN = 16

GPIO.setup(BUZZER_PIN, GPIO.OUT) Buzz = GPIO.PWM(BUZZER_PIN, 440) # initial frequency

def buzz(pitch, duration):

Buzz.ChangeFrequency(pitch) # frequency Buzz.start(50) # duty cycle time.sleep(duration) Buzz.stop()


## Slajd 12

PIR (PASSIVE INFRARED) SENSOR

![slajd 12](IOT-Vezbe-2_slajdovi/slajd_12.png)


## Slajd 13

PIR Motion sensor

◦U sebi sadrži dva IR senzora, koji registruju IR toplotno zračenje (npr. ljudskog tela)

◦Pokret se detektuje kada se pojavi razlika između detektovanih vrednosti sa dva senzora

◦U teoriji, neće detektovati kretanje objekata sobne temperature

◦Povezuje se na napon od 5V i uzemljenje

◦Izlaz je digitalni signal


## Slajd 14

ZADATAK3 –

WIRING

(ČESTA GREŠKA KOD NAŠEG

MODELA)

![slajd 14](IOT-Vezbe-2_slajdovi/slajd_14.png)


## Slajd 15

Šta je ovo? :)

ZADATAK3 –

WIRING (ISPRAVAN

ZA NAŠ MODEL)

![slajd 15](IOT-Vezbe-2_slajdovi/slajd_15.png)


## Slajd 16

Zadatak3 - code

import RPi.GPIO as GPIO

PIR_PIN = 4

GPIO.setmode(GPIO.BCM) GPIO.setup(PIR_PIN, GPIO.IN)

def pir_changed(channel):

if GPIO.input(channel):

print("You moved!") else:

print("You stopped moving!")

GPIO.add_event_detect(PIR_PIN, GPIO.BOTH, callback=pir_changed)

input("Press any key to exit...")


## Slajd 17

Bonus zadatak

◦Povezati sve 3 komponente da rade zajedno

◦Kada se dugme pritisne buzzer treba da se oglasi

◦Kada PIR senzor detektuje pokret buzzer takođe treba da se oglasi

◦Bonus bonusa :) : napraviti da se pritiskom na dugme buzzer ne aktivira programski već da se direktno u mreži do istog dovede napajanje od 3.3V
