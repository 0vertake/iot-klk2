import argparse
import json
import os
import threading
import time

import paho.mqtt.client as mqtt

os.system("")

_print_lock = threading.RLock()


def log(text=""):
    with _print_lock:
        print("\r" + str(text))
        print("> ", end="", flush=True)


def parse_args(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--interval", type=float, default=30, help="seconds between random sends, 0 = off")
    return parser.parse_args()


class Repeater:
    """Calls action() every interval seconds; action returns text to print"""

    def __init__(self, interval, action, first_delay=1.0):
        self.interval = interval
        self.action = action
        self.paused = interval <= 0
        self.next = time.time() + first_delay
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while True:
            time.sleep(0.2)
            if self.paused or time.time() < self.next:
                continue
            with _print_lock:
                text = self.action()
                self.reset()
                if text:
                    log(text)

    def reset(self):
        self.next = time.time() + self.interval

    def toggle(self):
        if self.interval <= 0:
            return "Auto send is off (--interval 0)."
        self.paused = not self.paused
        self.reset()
        return "Auto send paused." if self.paused else f"Auto send every {self.interval:g} s."


def connect(host, port, subscriptions, on_message):
    try:  # paho-mqtt 2.x
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
    except AttributeError:  # paho-mqtt 1.x
        client = mqtt.Client()

    def _on_connect(c, userdata, flags, rc):
        if rc == 0:
            for topic in subscriptions:
                c.subscribe(topic)
            log(f"Connected to broker {host}:{port}, subscribed to: {', '.join(subscriptions)}")
        else:
            log(f"Broker refused the connection (rc={rc})")

    def _on_disconnect(c, userdata, rc):
        if rc != 0:
            log("Connection with broker disconnected, trying again...")

    def _on_message(c, userdata, msg):
        raw = msg.payload.decode("utf-8", "replace")
        if raw == "":
            return
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            log(f"[INVALID JSON] {msg.topic}: {raw}")
            return
        try:
            on_message(msg.topic, data, bool(msg.retain))
        except Exception as e:
            log(f"[ERROR] {msg.topic}: {raw}  ({e})")

    client.on_connect = _on_connect
    client.on_disconnect = _on_disconnect
    client.on_message = _on_message
    try:
        client.connect(host, port, 60)
    except OSError as e:
        raise SystemExit(f"Can not connect to broker {host}:{port} ({e})")
    client.loop_start()
    return client


def publish_json(client, topic, data, retain=True):
    client.publish(topic, json.dumps(data), qos=1, retain=retain)


def clear_retained(client, topic):
    client.publish(topic, b"", qos=1, retain=True)


def student_id(topic):
    """matematika/odgovor/SV12_3456 -> SV12_3456"""
    return topic.rsplit("/", 1)[-1]


def run_prompt(handle_command, help_text, repeater=None):
    """Main loop: reads commands until q, p pauses/resumes auto send"""
    print(help_text)
    if repeater and not repeater.paused:
        print(f"Auto send every {repeater.interval:g} s, p = pause/resume")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if line.lower() in ("q", "quit", "exit"):
            break
        if line in ("h", "help", "?"):
            print(help_text)
            continue
        if line.lower() == "p" and repeater:
            with _print_lock:
                print(repeater.toggle())
            continue
        if line:
            with _print_lock:
                handle_command(line)
