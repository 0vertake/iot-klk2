# Priprema za Klk2 — IoT

Klk2 = **MQTT + komponente iz Vežbi 3–5**. Svaki zadatak spaja dve komponente i razmenjuje JSON preko MQTT brokera.

| Zad. | Komponente | Subscribe | Publish |
|---|---|---|---|
| 1 – boje | RGB LED + keypad | `/boja/set` | `/boja/set` (**retain=True**) `{"r":255,"g":0,"b":0}` |
| 2 – rastojanje | UDS + LCD | `rastojanje/zadatak` `{"target_cm":20}` | `rastojanje/rezultat/{indeks}` `{"target_cm":20,"measured_cm":19,"error_cm":1}` |
| 3 – kviz | LCD + IR daljinski | `matematika/zadatak` `{"task_id":1,"expression":"1+3"}` | `matematika/odgovor/{indeks}` `{"task_id":1,"answer":4}` |

Rešenja: [resenja/](resenja/) (u svakom promeni `BROKER`, a u 2 i 3 i `INDEKS`). Uputstvo profesora: [IoT-Priprema-Klk2.md](IoT-Priprema-Klk2.md).

**Bodovanje:** puni poeni samo uz **jedno zajedničko uzemljenje (GND) za sve komponente**; gleda se i urednost.

---

## 1. MQTT, šta treba znati

- **Pub/sub preko brokera**: klijenti se ne poznaju međusobno. Šalju poruku (topic + payload) brokeru, a on je prosleđuje svima koji su pretplaćeni na taj topic. Broker je Eclipse Mosquitto, port **1883**, a Python klijent je `paho-mqtt`.
- Radi preko TCP/IP-a. Protokol je lagan, pa odgovara IoT uređajima.
- **Topic** je hijerarhija razdvojena sa `/`. Džokeri važe samo za subscribe:
  - `+` menja tačno jedan nivo: `rastojanje/rezultat/+`
  - `#` menja sve nivoe do kraja i mora biti poslednji: `rastojanje/rezultat/#`, ili `#` za sve poruke
  - `/boja/set` i `boja/set` su **različiti** topic-i, jer vodeća kosa crta pravi prazan prvi nivo.
- **Retained** (`retain=True`): broker pamti **poslednju** poruku na topic-u i odmah je šalje svakom novom pretplatniku. Zato se u zad. 1 vidi poslednja boja i kad se uređaj poveže kasnije. Retained poruka se briše objavom praznog payload-a sa `retain=True`.
- **QoS**: 0 = najviše jednom (fire & forget), 1 = bar jednom (uz PUBACK), 2 = tačno jednom (četvorostruki handshake).
- **Payload** su bajtovi. JSON se šalje sa `json.dumps(dict)`, a prima sa `json.loads(msg.payload.decode())`.

### paho šablon (zapamti)

```python
import json, paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc):   # rc == 0 -> uspešno
    client.subscribe("neki/topic")             # ovde, da se obnovi posle reconnect-a

def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())

try:    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)   # paho 2.x
except AttributeError: client = mqtt.Client()                    # paho 1.x
client.on_connect = on_connect
client.on_message = on_message
client.connect("192.168.x.y", 1883, 60)        # IP računara sa brokerom, keepalive 60 s
client.loop_start()                            # mreža u pozadinskoj niti
...
client.publish("topic", json.dumps({...}), qos=1, retain=False)
```

- `loop_forever()` blokira glavnu nit. Koristi se kad program samo prima poruke.
- `loop_start()` pokreće mrežu u posebnoj niti, pa glavna nit može da čita senzor ili taster. **Na kolokvijumu skoro uvek treba `loop_start()`.**
- `on_message` se izvršava u MQTT niti, a glavna petlja u glavnoj. Promenljive koje obe dele (npr. `target`) u `on_message` moraju biti označene sa `global`.
- Uobičajena greška: paho 2.x bez `CallbackAPIVersion` baca grešku pri pravljenju klijenta.

### Broker i testiranje

```bash
cd PripremaK2/MQTT/MQTT/broker && docker compose up -d
```

```bash
cd PripremaK2/MQTT/MQTT/skripte && python3 monitor.py
```

Pi se povezuje na **IP računara** sa brokerom, ne na `localhost`. Skripte `zadatak1_boja.py`, `zadatak2_rastojanje.py` i `zadatak3_matematika.py` glume profesora: šalju zadatke i vode leaderboard. Sve imaju `--host`. U njima `n` šalje odmah, `l` prikazuje leaderboard, a `clear` briše retained poruku.

---

## 2. Komponente

### RGB LED (Vežbe 4)
- Pinovi iz vežbi: R=12, G=13, B=19 (BCM). Kod iz vežbi pretpostavlja da HIGH pali diodu (zajednička katoda na GND), ali je na šemi zajednička nožica na **3V3** (zajednička anoda, LOW pali). Ako su boje obrnute, u `set_color` koristi `100 - v * 100 / 255`.
- **⚠ KONFLIKT:** keypad C1 je takođe **GPIO12**. U zad. 1 premesti crvenu na drugi pin (u rešenju je **GPIO26**).
- Za proizvoljne vrednosti 0–255 koristi PWM: `p = GPIO.PWM(pin, 100); p.start(0); p.ChangeDutyCycle(v*100/255)`. Sa `GPIO.output` dobijaš samo 8 boja.
- Svaka nožica boje ide preko otpornika.

### Membranski keypad 4×4 (Vežbe 4)
- Redovi R1–R4 = **25, 8, 7, 1** (izlazi), kolone C1–C4 = **12, 16, 20, 21** (ulazi sa `PUD_DOWN`).
- **Skeniranje:** jedan red se postavi na HIGH, pročitaju se sve kolone, pa se red vrati na LOW. Kolona koja je 1 znači da je pritisnut taster na preseku.
- Raspored: `123A / 456B / 789C / *0#D`.
- Kod iz vežbi ispisuje taster više puta dok se drži. Zato treba **sačekati da se taster pusti** (u rešenju je `read_key()`).

### UDS HC-SR04 (Vežbe 3)
- TRIG = **GPIO4**, ECHO = **GPIO17**. Napaja se sa 5V.
- **ECHO daje 5V, a GPIO trpi 3.3V**, pa ide **naponski razdelnik**: `Vout = Vin · R2/(R1+R2)`. Sa 330 Ω i 470 Ω: 5 · 470/800 ≈ 2.9 V.
- Merenje: TRIG je HIGH 10 µs, zatim se meri trajanje HIGH impulsa na ECHO.
  `rastojanje = trajanje · 34300 / 2` (brzina zvuka je 343 m/s, a deli se sa 2 jer zvuk ide tamo i nazad).
- Timeout vraća `None`. Za preciznost uzmi prosek više merenja.

### LCD 1602 + PCF8574, I²C (Vežbe 3)
- **I²C** je serijska magistrala sa dve dvosmerne linije: **SDA** (podaci, GPIO2) i **SCL** (takt, GPIO3). Napaja se sa 5V.
- Adresa je `0x27` (PCF8574) ili `0x3F` (PCF8574A). Proverava se sa `i2cdetect -y 1`.
- `mcp.output(3,1)` pali pozadinsko svetlo, `lcd.begin(16,2)`, `lcd.setCursor(col,row)`, `lcd.message("red1\nred2")`, `lcd.clear()`.
- PCF8574 je I/O expander. Bez njega bi LCD tražio 6+ GPIO pinova (RS, E, D4–D7).

### IR prijemnik HX1838 + daljinski (Vežbe 5)
- Signal ide na **GPIO17** (ne kombinuje se sa UDS-om, pa nema konflikta).
- **NEC protokol:** nosilac je 38 kHz. Zaglavlje je 9 ms impuls + 4.5 ms pauza, zatim adresa (8 bita), ~adresa, komanda (8 bita) i ~komanda; invertovani bajtovi služe kao provera.
  - bit `0` = 562.5 µs impuls + 562.5 µs pauza
  - bit `1` = 562.5 µs impuls + **1687.5 µs** pauza (zato kod proverava `> 1000 µs`)
  - Repeat code se šalje dok se taster drži.
- `get_binary()` čeka okvir, meri dužine pauza, pretvara ih u bitove i dobijeni hex poredi sa tabelom tastera.

---

## 3. Mapa pinova (BCM)

| Komponenta | Pinovi |
|---|---|
| RGB LED | R=**26** (u vežbama 12), G=13, B=19 |
| Keypad | R1–R4 = 25, 8, 7, 1 · C1–C4 = 12, 16, 20, 21 |
| UDS | TRIG=4, ECHO=17 (preko razdelnika) |
| LCD (I²C) | SDA=2, SCL=3, VCC=5V |
| IR | Y (signal)=17, R=3.3V, G=GND |
| DHT11 (Vež. 3) | 17 |
| **GND** | **zajednička šina za sve** |

---

## 4. Kako rade rešenja

**Zad. 1** ([resenja/zadatak1_boja.py](resenja/zadatak1_boja.py)): taster `0`–`7` je jedna boja i odmah se šalje na `/boja/set` sa `retain=True`. Uređaj je pretplaćen na isti topic, a diodu menja **samo u `on_message`**. Zato i sopstveni unos prolazi kroz broker.

**Zad. 2** ([resenja/zadatak2_rastojanje.py](resenja/zadatak2_rastojanje.py)): `on_message` pamti cilj i ispisuje ga na LCD. Enter na tastaturi meri rastojanje i šalje `error_cm = |measured − target|`, a LCD prikazuje izmereno. Ako je `measured < target`, granica je pređena.

**Zad. 3** ([resenja/zadatak3_matematika.py](resenja/zadatak3_matematika.py)): `on_message` pamti `task_id` i izraz, briše stari unos i ispisuje izraz na LCD. Cifre sa daljinskog grade odgovor, a `OK` ga šalje kao `int`.

Na Pi-u: `pip install paho-mqtt smbus2`, ili `sudo apt install python3-smbus` (fajlovi koriste `import smbus`). U skripti upiši `BROKER` (IP brokera) i `INDEKS`, pa je pokreni:

```bash
python3 zadatak2_rastojanje.py
```

---

## 5. Moguća pitanja

1. Razlika između publish/subscribe i request/response? *(razdvojenost u vremenu i prostoru; posrednik je broker)*
2. Šta je retained poruka i kada se koristi? Kako se briše?
3. Razlika između `+` i `#`?
4. QoS 0/1/2?
5. Zašto se `subscribe` piše u `on_connect`?
6. `loop_start` naspram `loop_forever`?
7. Zašto UDS treba naponski razdelnik? Izračunaj Vout.
8. Kako se računa rastojanje iz trajanja ECHO impulsa?
9. Šta je I²C, koje su linije i šta radi PCF8574?
10. Kako se skenira matrični keypad i zašto je potreban pull-down?
11. NEC protokol: noseća frekvencija, zaglavlje, kodiranje 0 i 1, provera?
12. Zašto zajednički GND?

## 6. Checklist pre predaje
- [ ] Sve komponente na **istom GND-u**
- [ ] UDS ECHO ide preko razdelnika
- [ ] Nema dva uređaja na istom GPIO-u (RGB i keypad!)
- [ ] `BROKER` je IP brokera, port 1883
- [ ] Topic-i su tačni (`/boja/set` sa kosom crtom, indeks u topic-u)
- [ ] JSON ključevi su tačni (`target_cm`, `measured_cm`, `error_cm`, `task_id`, `answer`)
- [ ] Zad. 1 šalje sa `retain=True`
- [ ] Provereno sa `monitor.py`
- [ ] `GPIO.cleanup()` na izlazu

Simulator: `github.com/bandjeo/rpi-sim` (iz `simulator.txt`), ako se radi bez hardvera.
