# IOT-Vezbe_6


## Slajd 1

INŽENJERSTVO

SOFTVERA ZA INTERNET / WEB OF

THINGS

Vežbe 6

![slajd 1](IOT-Vezbe_6_slajdovi/slajd_01.png)


## Slajd 2

◦Kod za vežbe preuzeti sa canvas-a

![slajd 2](IOT-Vezbe_6_slajdovi/slajd_02.png)


## Slajd 3

GY-521

◦Žiroskop i akcelerometar

◦Žiroskop meri rotaciju u 3D prostoru

◦Akcelerometar meri ubrzanje

◦Komunicira pomoću I2C

![slajd 3](IOT-Vezbe_6_slajdovi/slajd_03.png)


## Slajd 4

GY-521 Wiring

◦Poterati skriptu gyro.py

![slajd 4](IOT-Vezbe_6_slajdovi/slajd_04.png)


## Slajd 5

InfluxDB

◦InfluxDB u kratkim crtama

◦InfluxDB je moćna open-source baza podataka koja se specijalizuje za rad s vremenskim serijama (time-series) ◦Razvijena je za brz unos i izuzetno efikasan query podataka sa time-series podacima

◦Ključne Pogodnosti

◦Visoka brzina i efikasna za rad s vremenskim serijama ◦Fleksibilan dizajn podataka

◦Idealno za monitoring, IoT aplikacije i analitiku

◦InfluxDB Eko-Sistem

◦Osim same baze podataka, InfluxDB je deo šireg eko-sistema koji uključuje alate za vizualizaciju i upravljanje podacima

![slajd 5](IOT-Vezbe_6_slajdovi/slajd_05.png)


## Slajd 6

Flux

◦Šta je Flux?

◦Flux je moćan upitni jezik koji se koristi u InfluxDB za analizu i manipulaciju time-series podacima. ◦Razvijen da pruži napredne funkcionalnosti u poređenju s prethodnim InfluxQL jezikom.

◦Pregled Flux Upita

◦Flux upiti se sastoje od niza operacija koje se primenjuju na podatke, poput from, range, filter, i drugih.

◦Primer Flux Upita

◦from(bucket: "senzori")

◦ |> range(start: -1h)

◦ |> filter(fn: (r) => r._measurement == "Temperatura")

◦ |> group(columns: ["_measurement"])

◦ |> mean()

![slajd 6](IOT-Vezbe_6_slajdovi/slajd_06.png)


## Slajd 7

Bonus zadatak

◦Kreirati pipeline, takav da se podaci sa žiroskopa šalju putem MQTT protokola do servera i čuvaju u InfluxDB-u. Kako ne bismo opteretili mrežu (i bazu) redundantnim podacima, podatak o orjentaciji senzora treba slati tek kada se on pomeri za određeni prag

◦Omogućiti pregled podataka za prethodnih 2 minuta

◦Omogućiti pregled prosečne orjentacije žiroskopa u prethodnih 30 sekundi

![slajd 7](IOT-Vezbe_6_slajdovi/slajd_07.png)
