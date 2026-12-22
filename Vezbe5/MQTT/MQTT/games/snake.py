"""Snake over MQTT - everyone controls the SAME snake.

    python snake.py --host localhost

Topic:   snake          (one shared topic, no player names)
Payload: UP / DOWN / LEFT / RIGHT
"""
import argparse
import curses
import time

import paho.mqtt.client as mqtt

from snake_game import Field, Snake


def on_connect(client, userdata, flags, rc):
    client.subscribe("snake")


def main(screen, args):
    screen.timeout(0)

    # Init snake & field
    field = Field(args.size)
    snake = Snake("Joe")
    snake.set_field(field)

    client = mqtt.Client()
    client.on_connect = on_connect
    def on_message(client, userdata, msg):
        snake.set_direction(msg.payload.decode('utf-8').strip().upper())
    client.on_message = on_message

    try:
        client.connect(args.host, args.port, 60)
    except OSError as e:
        raise SystemExit(f"Cannot connect to the broker at {args.host}:{args.port} ({e}). Is it running?")
    client.loop_start()

    while(True):
        if screen.getch() in (ord('q'), ord('Q')):
            break
        # Move snake
        snake.move()
        # Render field
        screen.erase()
        field.render(screen)
        screen.addstr(args.size + 1, 0, f"SNAKE   length: {len(snake.coords)}   deaths: {snake.deaths}")
        screen.addstr(args.size + 2, 0, "topic: snake   (UP/DOWN/LEFT/RIGHT)   q = quit")
        screen.refresh()

        time.sleep(.4)

    client.loop_stop()
    client.disconnect()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", default="localhost", help="MQTT broker address")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--size", type=int, default=10, help="field size")
    curses.wrapper(main, parser.parse_args())
