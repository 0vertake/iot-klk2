"""Shared code for all multiplayer games: MQTT input and curses helpers.

Every player publishes commands to the topic  <game>/<name>,  e.g. "cycles/ime".
The game subscribes to  <game>/+  and reads the player's name from the topic.
Payload is one of: UP, DOWN, LEFT, RIGHT, OK
"""
import queue

import paho.mqtt.client as mqtt

VALID_COMMANDS = {"UP", "DOWN", "LEFT", "RIGHT", "OK"}
MAX_NAME_LEN = 10


class MqttInput:
    """Receives commands from the broker and keeps them in a queue.

    on_message runs in the paho network thread (loop_start), while the game runs
    in the main thread, so commands go through a thread-safe queue instead of
    changing the game state directly.
    """

    def __init__(self, game, host="localhost", port=1883):
        self.game = game
        self.queue = queue.Queue()
        self.connected = False

        self.client = mqtt.Client()
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        try:
            self.client.connect(host, port, 60)
        except OSError as e:
            raise SystemExit(f"Cannot connect to the broker at {host}:{port} ({e}). Is it running?")
        self.client.loop_start()

    def _on_connect(self, client, userdata, flags, rc):
        self.connected = rc == 0
        client.subscribe(f"{self.game}/+")

    def _on_disconnect(self, client, userdata, rc):
        self.connected = False

    def _on_message(self, client, userdata, msg):
        name = msg.topic.split("/", 1)[1].strip()[:MAX_NAME_LEN]
        command = msg.payload.decode("utf-8", "ignore").strip().upper()
        if name and command in VALID_COMMANDS:
            self.queue.put((name, command))

    def poll(self):
        """Return all commands received since the last call."""
        commands = []
        while True:
            try:
                commands.append(self.queue.get_nowait())
            except queue.Empty:
                return commands

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()


# ---------------------------------------------------------------- curses

PLAYER_COLORS = 6  # number of player colors (pairs 1..6)
PAIR_TEXT = 7
PAIR_DIM = 8
SIDEBAR_WIDTH = 28


def init_colors():
    import curses

    curses.start_color()
    try:
        curses.use_default_colors()
        background = -1
    except curses.error:
        background = curses.COLOR_BLACK

    palette = [
        curses.COLOR_GREEN,
        curses.COLOR_CYAN,
        curses.COLOR_YELLOW,
        curses.COLOR_MAGENTA,
        curses.COLOR_RED,
        curses.COLOR_BLUE,
    ]
    for i, color in enumerate(palette, start=1):
        curses.init_pair(i, color, background)
    curses.init_pair(PAIR_TEXT, curses.COLOR_WHITE, background)
    curses.init_pair(PAIR_DIM, curses.COLOR_BLUE, background)


def player_attr(color_index, bold=False):
    import curses

    attr = curses.color_pair(color_index % PLAYER_COLORS + 1)
    if bold:
        attr |= curses.A_BOLD
    return attr


def put(screen, y, x, text, attr=0):
    """addstr that does not crash when the text goes off screen."""
    import curses

    h, w = screen.getmaxyx()
    if y < 0 or y >= h or x >= w:
        return
    if x < 0:
        text = text[-x:]
        x = 0
    text = text[: w - x]
    if not text:
        return
    try:
        screen.addstr(y, x, text, attr)
    except curses.error:
        pass  # writing to the bottom-right corner always raises


def draw_border(screen, top, left, height, width, attr=0):
    """Border around a rectangle with inner size height x width."""
    put(screen, top, left, "+" + "-" * width + "+", attr)
    for y in range(1, height + 1):
        put(screen, top + y, left, "|", attr)
        put(screen, top + y, left + width + 1, "|", attr)
    put(screen, top + height + 1, left, "+" + "-" * width + "+", attr)


def arena_size(screen, cell_width=1):
    """Inner arena size (rows, columns in cells) for the given screen."""
    h, w = screen.getmaxyx()
    rows = h - 3  # top and bottom border + status line
    cols = (w - SIDEBAR_WIDTH - 2) // cell_width
    if rows < 12 or cols < 18:
        raise SystemExit(
            f"Terminal is too small ({w}x{h}). Make the window bigger or the font smaller "
            f"(at least {SIDEBAR_WIDTH + 2 + 18 * cell_width}x15) and start again."
        )
    return rows, cols


def run(screen, game, mq):
    """Main loop: MQTT commands -> game tick -> draw.

    Keys on the host computer:  q = quit,  r = reset (removes players and scores)
    """
    import curses
    import time

    try:
        curses.curs_set(0)
    except curses.error:
        pass
    screen.nodelay(True)
    init_colors()

    next_tick = time.time()
    while True:
        for name, command in mq.poll():
            game.handle(name, command)

        key = screen.getch()
        if key in (ord("q"), ord("Q")):
            break
        if key in (ord("r"), ord("R")):
            game.reset()

        now = time.time()
        if now >= next_tick:
            game.tick()
            next_tick = now + game.tick_interval()

        screen.erase()
        game.render(screen)
        h, _ = screen.getmaxyx()
        status = "connected" if mq.connected else "NOT CONNECTED"
        put(
            screen,
            h - 1,
            0,
            f" MQTT: {status} | topic: {mq.game}/<name> | q = quit, r = reset",
            curses.color_pair(PAIR_DIM),
        )
        screen.refresh()
        time.sleep(0.01)

    mq.stop()


def add_arguments(parser):
    parser.add_argument("--host", default="localhost", help="MQTT broker address")
    parser.add_argument("--port", type=int, default=1883)
