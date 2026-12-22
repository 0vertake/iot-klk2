"""Writes all messages that go through the broker

    python monitor.py                 all messages (topic #)
    python monitor.py matematika/#    just one
    python monitor.py --host 192.168.1.10
"""
import argparse
import datetime

import paho.mqtt.client as mqtt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", nargs="?", default="#")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=1883)
    args = parser.parse_args()

    try:  # paho-mqtt 2.x
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
    except AttributeError:  # paho-mqtt 1.x
        client = mqtt.Client()

    def on_connect(c, userdata, flags, rc):
        print(f"Connected to {args.host}:{args.port}, subscribed to '{args.topic}'  (Ctrl+C to quit)")
        c.subscribe(args.topic)

    def on_message(c, userdata, msg):
        time = datetime.datetime.now().strftime("%H:%M:%S")
        retained = "  [retained]" if msg.retain else ""
        print(f"{time}  {msg.topic}  {msg.payload.decode('utf-8', 'replace')}{retained}")

    client.on_connect = on_connect
    client.on_message = on_message
    try:
        client.connect(args.host, args.port, 60)
    except OSError as e:
        raise SystemExit(f"Can not connect to broker {args.host}:{args.port} ({e}).")
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        client.disconnect()


if __name__ == "__main__":
    main()
