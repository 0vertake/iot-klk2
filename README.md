# IoT: priprema za drugi kolokvijum (Klk2)

Materijali sa vežbi, okruženje za vežbanje, rešeni zadaci iz pripreme i dodatni zadaci.

**Ukratko:** na Raspberry Pi povežeš dve komponente i napišeš Python skriptu koja preko MQTT-a prima zadatak i šalje rezultat. Kod za komponente kopiraš iz vežbi, a ti pišeš MQTT deo i petlju na kraju.

> Ovo su studentski materijali, ne zvanično uputstvo. Zvanični su samo [slajdovi pripreme](PripremaK2/IoT-Priprema-Klk2.pdf). Ono što piše o organizaciji kolokvijuma je prema onome što nam je rečeno, pa proveri kod asistenta.

## 1. Kako izgleda kolokvijum

```
 računar asistenta                              tvoj Raspberry Pi
┌──────────────────────────┐                  ┌──────────────────────┐
│ MQTT broker (port 1883)  │ ── zadatak ────> │ tvoja skripta        │
│ skripte koje šalju       │                  │  + komponente        │
│ zadatke i proveravaju    │ <── rezultat ─── │                      │
└──────────────────────────┘                  └──────────────────────┘
```

| Dobijaš | Radiš sam |
|---|---|
| broker i skripte koje šalju zadatke (rade kod asistenta) | povezivanje komponenti |
| materijale sa vežbi: PDF-ove i kod za komponente | spajanje koda komponenti u jednu skriptu |
| tekst zadatka: topic-i i oblik JSON-a | `on_connect`, `on_message`, petlju i `publish` |

7-segmentni displej i InfluxDB ne dolaze.

**Bodovanje (sa slajdova):** maksimum je moguć samo ako sve komponente imaju **jedno zajedničko uzemljenje (GND)**. Gleda se i urednost.

### Zadaci iz pripreme

| # | Komponente | Primaš | Šalješ |
|---|---|---|---|
| 1 | RGB LED + keypad | `/boja/set` | `/boja/set`, retained: `{"r": 255, "g": 0, "b": 0}` |
| 2 | UDS + LCD | `rastojanje/zadatak`: `{"target_cm": 20}` | `rastojanje/rezultat/{indeks}`: `{"target_cm": 20, "measured_cm": 21, "error_cm": 1}` |
| 3 | LCD + IR daljinski | `matematika/zadatak`: `{"task_id": 1, "expression": "1+3"}` | `matematika/odgovor/{indeks}`: `{"task_id": 1, "answer": 4}` |

Indeks se piše kao `SV12_3456`. U zadatku 2 je izmereno rastojanje manje od cilja prelazak granice.

## 2. Kostur svake skripte

Svako rešenje ima isti oblik. Ako ovo umeš da napišeš i objasniš, menjaju se samo setup komponenti i petlja.

```python
import json
import paho.mqtt.client as mqtt
import RPi.GPIO as GPIO

BROKER = "192.168.x.y"                  # IP računara na kom je broker

# 1. setup komponenti: kopiraš iz vežbi, menjaš pinove

vrednost = None                         # deli je on_message sa petljom

def on_connect(client, userdata, flags, rc):
    client.subscribe("topic/zadatak")   # 2. na šta se pretplaćuješ

def on_message(client, userdata, msg):
    global vrednost                     # 3. zapamti šta je stiglo
    vrednost = json.loads(msg.payload.decode())

client = mqtt.Client()                  # paho 2.x: mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()                     # MQTT radi u pozadini

try:
    while True:                         # 4. pročitaj komponentu, pa pošalji
        ...
        client.publish("topic/rezultat/SV12_3456", json.dumps({"kljuc": 1}))
except KeyboardInterrupt:
    GPIO.cleanup()
```

## 3. Kako da učiš

1. prodji kroz resen zadatak
2. skontaj koji kod pripada kojoj komponenti i iz kog fajla vezbi dolazi
3. uradi sam zadatak tako sto copy+paste iz tih fajlova i pravis sitne promene ako je potrebno
4. zadatak ce ti biti kombinacija kostura + kod za dve komponente + jedini kod koji pises sam je jednostavan publish i subscribe na osnovu zahteva zadatka

## 4. Vežbanje kod kuće

Tvoj računar glumi asistentov. Trebaju ti Docker Desktop i Python 3, a za rešenja i Raspberry Pi sa komponentama.

### Pokreni broker

**Windows**, iz foldera `PripremaK2/MQTT/MQTT`. Pokreće broker i skriptu za zadatak 1, i ispisuje IP adresu:
```powershell
.\start.bat 1
```

**macOS / Linux**, iz korena repozitorijuma:
```bash
docker compose -f PripremaK2/MQTT/MQTT/broker/docker-compose.yml up -d
```
```bash
python3 -m pip install paho-mqtt==1.6.1
```

IP adresu nađeš sa `ipconfig getifaddr en0` (macOS, Wi-Fi) ili `hostname -I` (Linux).

### Pokreni skriptu za zadatak

Na Windows-u je to `start.bat` već uradio. Inače, iz foldera `PripremaK2/MQTT/MQTT/skripte`:
```bash
python3 zadatak1_boja.py
```

Ona šalje novi zadatak na 30 s i ispisuje šta je stiglo od tebe. Komande: `n` šalje odmah, `p` pauzira, `l` prikazuje rang listu (zadaci 2 i 3), `h` je pomoć, `q` je izlaz.

U drugom terminalu možeš da pratiš sve poruke:
```bash
python3 monitor.py
```

Dodatni zadaci 4–8 nemaju svoju skriptu, pa poruke šalješ ručno, na primer:
```bash
docker exec mqtt-kolokvijum mosquitto_pub -t dht/interval -r -m '{"seconds": 5}'
```

### Pokreni rešenje na Pi-u

Prvo u skripti upiši `BROKER` i `INDEKS`. Zatim iz foldera `PripremaK2`:
```bash
scp -r resenja korisnik@IP_PIja:~/kolokvijum
```
```bash
ssh korisnik@IP_PIja
```
```bash
cd ~/kolokvijum && python3 zadatak1_boja.py
```

- Kopiraj ceo folder, jer skripte koriste biblioteke pored sebe (`PCF8574.py`, `Adafruit_LCD1602.py`).
- Ako `~/kolokvijum` već postoji, fajlovi završe u `~/kolokvijum/resenja`.
- Na Pi-u trebaju `paho-mqtt`, a za LCD i MPU6050 i `smbus` (`sudo apt install python3-smbus`) i uključen I2C (`sudo raspi-config`).

**Nemaš Pi?** Postoji simulator [rpi-sim](https://github.com/bandjeo/rpi-sim), ali nema keypad, a ova rešenja na njemu nismo probali.

## 5. Najčešće greške

| Problem | Uzrok |
|---|---|
| `Connection refused` ili `timed out` | pogrešan IP, `localhost` umesto IP-a brokera, druga mreža ili firewall na portu 1883 |
| poruke ne stižu | pogrešan topic: `/boja/set` i `boja/set` nisu isto |
| greška pri `mqtt.Client()` | paho 2.x, vidi komentar u kosturu |
| `on_message` radi, a petlja ne vidi vrednost | fali `global` |
| boje su obrnute | RGB sa zajedničkom anodom: koristi `100 - v * 100 / 255` |
| RGB i keypad smetaju jedno drugom | oba u vežbama koriste GPIO12, pa je crvena ovde na GPIO26 |
| `I2C Address Error` ili prazan LCD | proveri sa `i2cdetect -y 1` da li je adresa `0x27` ili `0x3F` |
| `TabError` | pomešani tabovi i razmaci posle kopiranja |

**Pazi:** ECHO na UDS-u daje 5 V, a Pi podnosi 3.3 V. Obavezno stavi naponski razdelnik (330 Ω i 470 Ω).

## 6. Pre predaje

- [ ] sve komponente su na istom GND-u, a žice uredne
- [ ] `BROKER` je IP asistentovog računara
- [ ] u topic-u je tvoj indeks, sa donjom crtom
- [ ] JSON ključevi su isti kao u tekstu zadatka, a brojevi nisu stringovi
- [ ] zadatak 1 šalje sa `retain=True`

## 7. Šta je gde

| Folder | Sadržaj |
|---|---|
| [PripremaK2/](PripremaK2/) | sve za drugi kolokvijum |
| [PripremaK2/MQTT/MQTT/](PripremaK2/MQTT/MQTT/) | asistentovo okruženje: broker i skripte sa zadacima |
| [PripremaK2/resenja/](PripremaK2/resenja/) | rešenja 1–3; `my_zadatak*.py` su druga varijanta istih zadataka |
| [PripremaK2/dodatni/](PripremaK2/dodatni/) | zadaci 4–8 sa rešenjima |
| `Vezbe1`–`Vezbe6` | materijali sa vežbi |
| [musicbox/](musicbox/) | primer za buzzer |
| [PripremaK1/](PripremaK1/) | priprema za prvi kolokvijum |

Pored svakog PDF-a je i `.md` verzija, zgodna za pretragu.

**Koliko je provereno:** rešenja su prošla testove sa simuliranim komponentama i brokerom, ali nisu pokrenuta na pravom Pi-u. Zato ih isprobaj na hardveru pre kolokvijuma.
