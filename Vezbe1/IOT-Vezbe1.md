# IOT-Vezbe1


## Slajd 1

INŽENJERSTVO

SOFTVERA ZA INTERNET / WEB OF

THINGS

Vežbe 1

![slajd 1](IOT-Vezbe1_slajdovi/slajd_01.png)


## Slajd 2

Pregled vezbi

◦Par nedelja senzora i aktuatora

◦Komunikacija pi - računar/server

◦Skladistenje podataka

◦Prikazivanje podataka


## Slajd 3

Projekat

◦Standardni projekat

◦Biće data specifikacija

◦"Pametna kuća" - tema projekta je simulacija različitih senzora i aktuatora unutar jedne "pametne kuće", sa omogućenim udaljenim pristupom podacima i upravljanjem delovima sistema

◦Proizvoljni projekat

◦Zahteva entuzijazam studenata – prilika da se predmet položi radeći nešto zanimljivo ili korisno

◦Sudenti sami smišljaju i implementiraju sistem

◦Studenti samostalno obezbeđuju svu neophodnu opremu

◦Ne donosi dodatne bodove


## Slajd 4

Ocenjivanje

Bodovi Gradivo

KLK1 20 Vežbe 1, 2

KLK2 20 Vežbe 3, 4, 5 i 6

Odbrana 10 Celokupan projekat (može biti standardni ili proizvoljan)


## Slajd 5

Uvod u RaspberryPI – šta je i čemu služi

![slajd 5](IOT-Vezbe1_slajdovi/slajd_05.png)


## Slajd 6

Uvod u RaspberryPI – PIN-ovi

◦Detaljnije o ovome možete pogledati na linku: https://pinout.xyz

![slajd 6](IOT-Vezbe1_slajdovi/slajd_06.png)


## Slajd 7

Komanda Opis

ls Lista sve datoteke i direktorijume u trenutnom radnom direktorijumu

Uvod u RaspberryPI – Linux komande

ls -R Lista datoteke u pod-direktorijumima takođe

ls -a Lista skrivene datoteke takođe

ls -al Lista datoteke i direktorijume sa detaljnim informacijama

cd ili cd ~ Navigacija do HOME direktorijuma

cd .. Pomeranje za jedan nivo unazad

cd Za promenu direktorijuma

cd / Pomeranje na korenski direktorijum

cat > ime_datoteke Kreira novu datoteku

cat ime_datoteke Prikazuje sadržaj datoteke

ssh korisnik@hostname Sigurno povezivanje sa udaljenim serverom

nano ime_datoteke Otvara Nano tekstualni uređivač za uređivanje datoteke

◦ Više o ovome možete pogledati na linku: https://www.geeksforgeeks.or g/linux-commands-cheat- sheet/


## Slajd 8

Uvod u RaspberryPI – Linux komande

Kako kopiram fajlove sa moje development mašine na PI ???

Odgovor:

Lako ☺- scp lokalna_datoteka.py korisnik@udaljeni_server:/putanja/na/udaljeni/server


## Slajd 9

Zadatak 1 – rad sa datotekama na PI-ju

◦Povezati se pomoću SSH na PI

◦Na lokalnom računaru napisati helloword.py skriptu ◦print("hello world!") ◦Kopirati helloworld.py na PI, u direktorijum: /users/student/Vezbe

◦python helloworld.py ◦cat helloworld.py

◦nano hellowrold.py - napraviti izmenu: ◦print("hello pi!") ◦python helloworld.py

◦run sudo poweroff - isključuje PI


## Slajd 10

Rad se komponentama - Pravila ponašanja

◦Isljučiti PI pre rada

◦OBAVEZNO zvati asistenta da proveri pre uključivanja da skinete odgovornost sa sebe

◦Nema igranja sa komponentama i PI-jem dok asistent predaje

◦NA KRAJU SVE SPAKOVATI

◦Ukoliko neko ne ispoštuje ^ (ili ne daj Bože ga/je uhvatim da je pokušao/la nešto da ukrade), leti napolje

◦Ukoliko neko nesto pokvari/polomi u svojoj nemarnosti, mora da pošalje mejl profesoru


## Slajd 11

Protoboard

◦Pregled I kratko uputstvo

![slajd 11](IOT-Vezbe1_slajdovi/slajd_11.png)


## Slajd 12

Otpornici

Prve tri trake su cifre, četvrta je množilac, a peta tolerancija

Npr 220 Ω = crvena (2), crvena (2), crna (2), crna (1), braon (+-1%)

Možete koristiti i kalkulator

![slajd 12](IOT-Vezbe1_slajdovi/slajd_12.png)


## Slajd 13

Zadatak 2 – LED Dioda

◦Povezati diodu na PI: ◦Katodu ( - ) povezati na uzemljenje putem otpornika od 220Ω ◦Anodu ( + ) povezati na GPIO-18 port ◦Napisati skriptu koja će naizmenično da pali i gasi LED diodu na svaki sekund.


## Slajd 14

LED DIODA

![slajd 14](IOT-Vezbe1_slajdovi/slajd_14.png)


## Slajd 15

ZADATAK2

- WIRING

![slajd 15](IOT-Vezbe1_slajdovi/slajd_15.png)


## Slajd 16

Zadatak2 - code

import RPi.GPIO as GPIO import time

GPIO.setmode(GPIO.BCM) GPIO.setup(18,GPIO.OUT)

print "LED on" GPIO.output(18,GPIO.HIGH) time.sleep(1) print "LED off" GPIO.output(18,GPIO.LOW)


## Slajd 17

Bonus zadatak

◦Povezati 4 diode

◦Napisati skriptu koja će da ih pali i gasi redom
