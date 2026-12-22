"""Task 1 - shows colors sent to /boja/set and sends a random color every 30 s

    python zadatak1_boja.py
    python zadatak1_boja.py --host 192.168.1.10
    python zadatak1_boja.py --interval 10
"""
import datetime
import random

from common import Repeater, clear_retained, connect, log, parse_args, publish_json, run_prompt

TOPIC = "/boja/set"

NAMED = {
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "purple": (255, 0, 255),
    "cyan": (0, 255, 255),
    "white": (255, 255, 255),
    "off": (0, 0, 0),
}

HELP = f"""
Topic: {TOPIC}
Commands:
  255 0 0    send color (r g b)
  red        send color: {', '.join(NAMED)}
  n          send random color
  p          pause / resume auto send
  clear      remove retained color
  q          quit
"""


def swatch(r, g, b):
    return f"\033[48;2;{r};{g};{b}m      \033[0m"


def check(data):
    """Returns (r, g, b) or an error message"""
    if not isinstance(data, dict):
        return "payload is not a JSON object"
    missing = [k for k in ("r", "g", "b") if k not in data]
    if missing:
        return f"missing: {', '.join(missing)}"
    values = []
    for k in ("r", "g", "b"):
        v = data[k]
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 255:
            return f"'{k}' must be an integer 0-255 (got {v!r})"
        values.append(v)
    return tuple(values)


def main():
    args = parse_args("Task 1 - color")

    def on_message(topic, data, retained):
        time = datetime.datetime.now().strftime("%H:%M:%S")
        result = check(data)
        if isinstance(result, str):
            log(f"{time}  [INVALID] {data}  ({result})")
        else:
            r, g, b = result
            note = "  [retained]" if retained else ""
            log(f"{time}  {swatch(r, g, b)}  r={r:3} g={g:3} b={b:3}{note}")

    client = connect(args.host, args.port, [TOPIC], on_message)

    last = {"name": None}

    def send_random():
        name = random.choice([c for c in NAMED if c not in ("off", last["name"])])
        last["name"] = name
        publish_json(client, TOPIC, dict(zip("rgb", NAMED[name])), retain=True)
        return f"Random color: {name}"

    repeater = Repeater(args.interval, send_random)

    def handle(line):
        word = line.lower()
        if word == "n":
            print(send_random())
            repeater.reset()
            return
        if word == "clear":
            clear_retained(client, TOPIC)
            print("Retained color removed.")
            return
        if word in NAMED:
            r, g, b = NAMED[word]
        else:
            try:
                r, g, b = (int(x) for x in line.replace(",", " ").split())
            except ValueError:
                print("Unknown command, h for help.")
                return
            if not all(0 <= v <= 255 for v in (r, g, b)):
                print("Values must be 0-255.")
                return
        publish_json(client, TOPIC, {"r": r, "g": g, "b": b}, retain=True)
        repeater.reset()

    run_prompt(handle, HELP, repeater)
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
