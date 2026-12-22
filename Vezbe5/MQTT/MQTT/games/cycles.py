"""Light Cycles - multiplayer game over MQTT.

Every player rides a cycle that leaves a wall behind it. Hit a wall, the
edge or any trail (including your own) and you are out. The last one
standing wins a point. Players who join during a round enter in the next one.

    python cycles.py --host localhost

Topic:   cycles/<name>
Payload: UP / DOWN / LEFT / RIGHT = turn
"""
import argparse
import curses
import random

import common
from common import PAIR_TEXT, draw_border, player_attr, put

TICK = 0.15
CELL_W = 2  # one cell = 2 characters, so the field looks square
COUNTDOWN_TICKS = 20  # 3 s
ROUND_OVER_TICKS = 15

DIRS = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}


class Cycle:
    def __init__(self, name, color):
        self.name = name
        self.color = color
        self.score = 0
        self.in_round = False  # takes part in the current round
        self.alive = False
        self.pos = (0, 0)
        self.direction = "RIGHT"
        self.next_direction = "RIGHT"


class CyclesGame:
    def __init__(self, rows, cols):
        self.h = rows
        self.w = cols
        self.reset()

    # ------------------------------------------------------------ state

    def reset(self):
        self.players = {}
        self.trail = {}  # (y, x) -> Cycle
        self.crashes = []  # (y, x, Cycle)
        self.state = "waiting"
        self.timer = 0
        self.message = ""

    def tick_interval(self):
        return TICK

    def start_countdown(self):
        """Put all players on new positions and start the countdown."""
        self.state = "countdown"
        self.timer = COUNTDOWN_TICKS
        self.trail = {}
        self.crashes = []
        taken = []
        for cycle in self.players.values():
            cycle.pos = self._spawn_position(taken)
            taken.append(cycle.pos)
            y, x = cycle.pos
            # head towards the center, along the axis where it is further away
            if abs(x - self.w / 2) >= abs(y - self.h / 2):
                cycle.direction = "RIGHT" if x < self.w / 2 else "LEFT"
            else:
                cycle.direction = "DOWN" if y < self.h / 2 else "UP"
            cycle.next_direction = cycle.direction
            cycle.alive = True
            cycle.in_round = True
            self.trail[cycle.pos] = cycle

    def _spawn_position(self, taken):
        margin_y, margin_x = 2, 3
        best, best_dist = None, -1
        for _ in range(50):
            pos = (
                random.randint(margin_y, self.h - 1 - margin_y),
                random.randint(margin_x, self.w - 1 - margin_x),
            )
            dist = min((abs(pos[0] - t[0]) + abs(pos[1] - t[1]) for t in taken), default=999)
            if dist > best_dist:
                best, best_dist = pos, dist
            if dist >= 6:
                break
        return best

    # ------------------------------------------------------------ input

    def handle(self, name, command):
        cycle = self.players.get(name)
        if cycle is None:
            cycle = Cycle(name, len(self.players))
            self.players[name] = cycle
            if self.state in ("waiting", "countdown"):
                self.start_countdown()  # a new player gets a spot right away
            return

        if command in DIRS and command != OPPOSITE[cycle.direction]:
            cycle.next_direction = command

    # ------------------------------------------------------------ logic

    def tick(self):
        if self.state == "waiting":
            return
        if self.state == "countdown":
            self.timer -= 1
            if self.timer <= 0:
                self.state = "running"
            return
        if self.state == "round_over":
            self.timer -= 1
            if self.timer <= 0:
                self.start_countdown()
            return

        alive = [c for c in self.players.values() if c.alive]
        moves = {}
        for cycle in alive:
            cycle.direction = cycle.next_direction
            dy, dx = DIRS[cycle.direction]
            moves[cycle] = (cycle.pos[0] + dy, cycle.pos[1] + dx)

        targets = list(moves.values())
        for cycle, (y, x) in moves.items():
            outside = not (0 <= y < self.h and 0 <= x < self.w)
            head_on = targets.count((y, x)) > 1
            if outside or head_on or (y, x) in self.trail:
                cycle.alive = False
                self.crashes.append((*cycle.pos, cycle))

        for cycle, pos in moves.items():
            if cycle.alive:
                cycle.pos = pos
                self.trail[pos] = cycle

        self._check_round_end()

    def _check_round_end(self):
        riders = [c for c in self.players.values() if c.in_round]
        alive = [c for c in riders if c.alive]
        if len(riders) >= 2 and len(alive) <= 1:
            if alive:
                alive[0].score += 1
                self.message = f"WINNER: {alive[0].name}"
            else:
                self.message = "DRAW"
        elif len(riders) == 1 and not alive:
            self.message = "ROUND OVER"
        else:
            return
        self.state = "round_over"
        self.timer = ROUND_OVER_TICKS

    # ------------------------------------------------------------ drawing

    def render(self, screen):
        text = curses.color_pair(PAIR_TEXT)
        draw_border(screen, 0, 0, self.h, self.w * CELL_W, text)
        oy, ox = 1, 1

        for (y, x), cycle in self.trail.items():
            put(screen, oy + y, ox + x * CELL_W, "  ", player_attr(cycle.color) | curses.A_REVERSE)
        for y, x, cycle in self.crashes:
            put(screen, oy + y, ox + x * CELL_W, "XX", player_attr(cycle.color, bold=True))
        for cycle in self.players.values():
            if cycle.alive:
                y, x = cycle.pos
                head = f"{cycle.name[:2]:<2}"  # first two letters of the name
                put(screen, oy + y, ox + x * CELL_W, head, player_attr(cycle.color, bold=True))

        if self.state == "waiting":
            self._center(screen, self.h // 2, "Send a direction to cycles/<name> to join", text)
        elif self.state == "countdown":
            self._center(screen, self.h // 2, f" START IN {self.timer * TICK:.0f} ", text | curses.A_REVERSE | curses.A_BOLD)
        elif self.state == "round_over":
            self._center(screen, self.h // 2, f" {self.message} ", text | curses.A_REVERSE | curses.A_BOLD)

        self._sidebar(screen)

    def _center(self, screen, y, msg, attr):
        width = self.w * CELL_W
        put(screen, 1 + y, 1 + max(0, (width - len(msg)) // 2), msg, attr)

    def _sidebar(self, screen):
        x = self.w * CELL_W + 4
        text = curses.color_pair(PAIR_TEXT)
        put(screen, 1, x, "LIGHT CYCLES", text | curses.A_BOLD)
        put(screen, 3, x, "UP/DOWN/LEFT/RIGHT", text)
        put(screen, 5, x, "PLAYER       WINS STATUS", text | curses.A_UNDERLINE)
        ranking = sorted(self.players.values(), key=lambda c: -c.score)
        for i, cycle in enumerate(ranking):
            status = "riding" if cycle.alive else ("out" if cycle.in_round else "waits")
            put(screen, 6 + i, x, f"{cycle.name:<10} {cycle.score:>6} {status}", player_attr(cycle.color, bold=True))


def main(screen, args):
    rows, cols = common.arena_size(screen, CELL_W)
    mq = common.MqttInput("cycles", args.host, args.port)
    common.run(screen, CyclesGame(rows, cols), mq)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common.add_arguments(parser)
    curses.wrapper(main, parser.parse_args())
