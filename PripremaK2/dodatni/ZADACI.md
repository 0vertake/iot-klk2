# Dodatni zadaci za vežbu (Klk2)

Ovo NISU zvanični zadaci. Napisani su po uzoru na zadatke iz pripreme, za komponente koje priprema ne pokriva.
Svuda važi isto kao na pripremi:
- broker je na računaru asistenta (`BROKER = "192.168.x.y"`), port 1883
- `INDEKS` je tvoj indeks u obliku `SV00_2023` (donja crta, ne crtica)
- svi payload-i su JSON
- "retained" znači da poruku dobiješ odmah po subscribe-u, čak i ako je poslata pre nego što si se povezao

Pinovi (BCM) su uzeti iz vežbi. Svaki zadatak je zaseban, pa se pinovi ne sudaraju.

| Zadatak | Komponente | Pinovi | Kod iz vežbi |
|---|---|---|---|
| 4 | DHT11 | 17 | `Vezbe3/.../dht/LA_DHT.py` (kopiran ovde) |
| 5 | PIR + aktivni buzzer | PIR 4, buzzer 17 | Vezbe2, slajdovi 9 i 16 |
| 6 | taster + LED | taster 17 (pull-up), LED 27 | Vezbe2, slajd 5 |
| 7 | pasivni buzzer | 16 | Vezbe2, slajd 11 / `musicbox/play.py` |
| 8 | MPU6050 | I2C (SDA 2, SCL 3) | `Vezbe6/MPU6050/` (kopirano ovde) |

---

## Zadatak 4 – Meteo stanica (DHT11)

Asistent na topic `dht/interval` šalje (retained) koliko često želi merenja:
```json
{"seconds": 5}
```
Na svakih `seconds` sekundi očitaj DHT11 i pošalji na `dht/merenje/{INDEKS}`:
```json
{"temperature": 23.0, "humidity": 41}
```
Ako čitanje ne uspe (`readDHT11()` ne vrati `DHTLIB_OK`), ne šalji ništa za to merenje.
Ako asistent promeni interval, odmah počni da ga poštuješ. Dok interval ne stigne, koristi 2 s.

**Šta se uči:** biblioteka iz vežbi + `global` promenljiva koju menja `on_message`, a čita petlja.

---

## Zadatak 5 – Alarm (PIR + aktivni buzzer)

Asistent na `alarm/stanje` šalje (retained):
```json
{"armed": true}
```
Kada PIR detektuje pokret **i** alarm je uključen (`armed: true`):
1. pošalji na `alarm/pokret/{INDEKS}`: `{"motion": true}`
2. oglasi buzzer na 1 sekundu

Kada je `armed: false`, pokret se ignoriše.

**Šta se uči:** digitalni ulaz (PIR) + digitalni izlaz (aktivni buzzer je samo HIGH/LOW).

---

## Zadatak 6 – Pametna sijalica (taster + LED)

Topic `led/set`, payload:
```json
{"on": true}
```
- Kada stigne poruka na `led/set`, upali ili ugasi LED.
- Pritisak na taster menja stanje: pošalji na `led/set` (retained) suprotno od trenutnog stanja.
  LED ne pališ direktno iz tastera, nego tek kada poruka stigne nazad (isto kao boja u Zad. 1).
- Asistent može i sam da pošalje `{"on": ...}`, i LED mora da ga posluša.

**Šta se uči:** isti obrazac kao Zad. 1 (publish → broker → on_message → hardver), sa najprostijim hardverom.

---

## Zadatak 7 – Muzička kutija (pasivni buzzer)

Asistent na `buzzer/nota` šalje (nije retained):
```json
{"frequency": 440, "duration": 0.5}
```
Odsviraj tu frekvenciju `duration` sekundi, pa tek onda pošalji potvrdu na `buzzer/odsvirano/{INDEKS}`:
```json
{"frequency": 440}
```

**Šta se uči:** PWM sa promenljivom frekvencijom (`ChangeFrequency`), i da se sporo (blokirajuće) sviranje
ne radi u `on_message`, nego u petlji.

---

## Zadatak 8 – Detektor udarca (MPU6050)

Asistent na `mpu/prag` šalje (retained) prag u g:
```json
{"g": 1.5}
```
Na svakih 0.1 s očitaj akcelerometar. Ukupno ubrzanje je
`sqrt(ax² + ay² + az²)`, gde je svaka osa `sirova_vrednost / 16384.0` (u g; u mirovanju je ≈ 1 g zbog gravitacije).
Kada ukupno ubrzanje pređe prag, pošalji na `mpu/udarac/{INDEKS}`:
```json
{"g": 2.31}
```
(zaokruženo na 2 decimale). Posle poslatog udarca sačekaj 1 s da jedan udarac ne pošalje 10 poruka.

**Šta se uči:** I2C senzor sa gotovom bibliotekom; samo matematika + publish.
