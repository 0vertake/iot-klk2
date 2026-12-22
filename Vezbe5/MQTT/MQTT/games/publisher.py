"""Keyboard publisher: sends game commands to the broker.

    python publisher.py snake                 -> topic "snake" (everyone shares one snake)
    python publisher.py cycles ime           -> topic "cycles/ime"
    python publisher.py tennis ime --host 192.168.1.10

w/a/s/d = UP/LEFT/DOWN/RIGHT,  o or f = OK (fire)
Several keys at once work too, e.g. "ddd" + Enter.
"""
import argparse

import paho.mqtt.client as mqtt

KEYS = {"w": "UP", "a": "LEFT", "s": "DOWN", "d": "RIGHT", "o": "OK", "f": "OK"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("game", help="snake, invaders, tennis or cycles")
    parser.add_argument("name", nargs="?", help="player name, max 10 letters (not used for snake)")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=1883)
    args = parser.parse_args()

    if args.game == "snake" and args.name:
        print("Snake has one shared topic 'snake' - the name is ignored.")
        args.name = None
    topic = f"{args.game}/{args.name}" if args.name else args.game

    client = mqtt.Client()
    try:
        client.connect(args.host, args.port, 60)
    except OSError as e:
        hint = (
            "There is no broker on this computer. Add the IP address of the computer "
            "running the broker, e.g.:  --host 192.168.1.10"
            if args.host in ("localhost", "127.0.0.1")
            else "Check the IP address, that the broker is running, and that the firewall allows port 1883."
        )
        raise SystemExit(f"Cannot connect to the broker at {args.host}:{args.port} ({e}).\n{hint}")
    client.loop_start()
    print(f"Publishing to topic '{topic}'.  w/a/s/d = direction, o/f = OK, q = quit")

    while True:
        line = input("> ").lower()
        if line == "q":
            break
        for ch in line:
            command = KEYS.get(ch)
            if command:
                client.publish(topic, command)
            else:
                print(f"unknown key: {ch!r}")

    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
