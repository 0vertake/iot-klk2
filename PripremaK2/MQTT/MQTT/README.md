# MQTT - preparation for the 2nd colloquium

MQTT broker and scripts that send the tasks and collect results.
Devices connect to the IP address of the computer running the broker, port **1883**.

Requirements: [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Python 3.

## Broker

```powershell
.\start.bat
```

Starts Docker Desktop if needed, starts Mosquitto, installs `paho-mqtt` and prints the broker address.

```powershell
.\start.bat 1 2 3
```

Broker + task scripts, each in its own window.

```powershell
.\start.bat -Stop
```

If devices can not connect, allow port 1883 (PowerShell as administrator):

```powershell
New-NetFirewallRule -DisplayName "MQTT 1883" -Direction Inbound -Protocol TCP -LocalPort 1883 -Action Allow
```

Linux / macOS: `docker compose up -d` in the `broker` folder.

## Scripts (`skripte` folder)

Run from the `skripte` folder, e.g. `python zadatak2_rastojanje.py`. Other broker: `--host <ip>`.
`h` = help, `q` = quit.

Task scripts send a new random color / target / expression every 30 s.
`p` = pause / resume, `n` = send one now, `--interval 60` = other interval, `--interval 0` = off.

| Script | Topics |
|---|---|
| `zadatak1_boja.py` | `/boja/set` - sends random colors, shows received colors |
| `zadatak2_rastojanje.py` | sends `rastojanje/zadatak`, collects `rastojanje/rezultat/#`, leaderboard |
| `zadatak3_matematika.py` | sends `matematika/zadatak`, checks `matematika/odgovor/#`, leaderboard |
| `monitor.py` | prints all messages (`python monitor.py matematika/#` for one topic) |

Notes:
- Task 1 topic is `/boja/set`, with a leading slash.
- Target (task 2) and expression (task 3) are sent as retained.
- Task 2: measured distance below the target means the line was crossed.
- Retained messages survive a broker restart. `clear` in a script removes them.

## Contents

```
start.bat / start.ps1      start / stop the broker
requirements.txt           paho-mqtt
broker/                    Mosquitto (docker-compose.yml, config/mosquitto.conf, data/)
skripte/                   task scripts and monitor
```
