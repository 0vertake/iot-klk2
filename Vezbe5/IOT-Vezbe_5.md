# IOT-Vezbe_5


## Slajd 1

INŽENJERSTVO

SOFTVERA ZA INTERNET / WEB OF

THINGS

Vežbe 5

![slajd 1](IOT-Vezbe_5_slajdovi/slajd_01.png)


## Slajd 2

◦Kod za vežbe preuzeti sa canvas-a

![slajd 2](IOT-Vezbe_5_slajdovi/slajd_02.png)


## Slajd 3

HX1838 IR RESIVER

![slajd 3](IOT-Vezbe_5_slajdovi/slajd_03.png)


## Slajd 4

NEC (Nippon Electric Company) protokol

◦Radi na 38 kHz (standard)

◦Struktura Okvira: ◦Zaglavlje (9 ms impulsnog snopa, 4.5 ms prostora) ◦32-bitna data word ◦32-bitna inverted data word

◦Reprezentacija Bita: ◦'0': 562.5 µs impulsa, 562.5 µs prostora ◦'1': 562.5 µs impulsa, 1,687.5 µs prostora

◦Prenos Poruke: ◦Početak sa Liderskim Kodom ◦Prati Adresu (8 bitova) i Komandu (8 bitova)

◦Kodovi Ponavljanja (Repeat Codes): Korišćeni za kontinuirano držanje dugmeta

◦Checksum (Provera): Uključen radi pouzdanosti

◦Adresa i Komanda: 256 mogućih adresa i komandi

◦Primene: Televizori, DVD plejeri, audio-vizuelni uređaji


## Slajd 5

HX1838

◦Wiring

• Postoji veliki broj različitih modela IR resivera od kojih svaki ima različitu šemu spajanja i neke svoje oznake za PIN-ove. U našem slučaju iskoristite GPIO17 (BCM) i ovu šemu.

![slajd 5](IOT-Vezbe_5_slajdovi/slajd_05.png)


## Slajd 6

MQTT protokol

◦MQTT je lightweight, pub-sub protokol za komunikaciju preko mreže

◦Posebno pogodan za IoT

◦Oslanja se na "niži" protokol komunikacije poput TCP/IP

◦Komunikacije se radi preko broker-a, kome se šalju sve poruke, gde ih on prosleđuje drugim klijentima

◦Poruka ima temu – topic, i sadržaj - payload

◦Subscribe-om se klijent prijavljuje na određeni topic, tako da mu se prosleđuju poruke sa tom temom:

◦Jedan klijent može da šalje i prima poruke na više tema.

◦Koristićemo Eclipse Mosquitto broker i paho-mqtt klijentsku python biblioteku


## Slajd 7

![slajd 7](IOT-Vezbe_5_slajdovi/slajd_07.png)


## Slajd 8

Zadatak

◦Povežite IC reciever za Raspberry PI

◦Kodovi sa daljinskog treba da se dekoduju na PI-u, a zatim putem MQTT protokola šalju na server

◦Povežite se na igru koja vam se najviše dopada i uživajte :D

◦Topic za snake je 'snake', a za ostale igre (invaders, tennis i cycles) je '{igra}/{ime}'

![slajd 8](IOT-Vezbe_5_slajdovi/slajd_08.png)
