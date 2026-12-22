"""Alien Invasion - cooperative multiplayer shooter over MQTT.

Every player has their own ship at the bottom of the screen. Together they
defend against a formation of aliens that keeps coming down.
Lives are shared, points are personal.

    python invaders.py --host localhost

Topic:   invaders/<name>
Payload: LEFT / RIGHT = move,  OK or UP = fire
"""
import argparse
import curses
import random

import common
from common import PAIR_TEXT, draw_border, player_attr, put

TICK = 0.05  # seconds per game step
START_LIVES = 5
SHIP_STEP = 3  # columns a ship moves per button press
MAX_BULLETS = 2  # bullets per player on screen at once
STUN_TICKS = 40  # how long a ship is disabled after being hit
GAME_OVER_TICKS = 100
MESSAGE_TICKS = 40

ALIEN_W = 3
ALIEN_STEP_X = 5
# (look, points, color) for each row of the formation
ALIEN_ROWS = [("/o\\", 30, 4), ("{#}", 20, 2), ("<=>", 10, 1), ("<=>", 10, 1)]


class Ship:
    def __init__(self, name, color, x):
        self.name = name
        self.color = color
        self.x = x
        self.score = 0
        self.times_hit = 0
        self.bullets = []  # [y, x]
        self.stunned = 0  # remaining stunned ticks


class Alien:
    def __init__(self, y, x, glyph, points, color):
        self.y = y
        self.x = x
        self.glyph = glyph
        self.points = points
        self.color = color


class InvadersGame:
    def __init__(self, rows, cols):
        self.h = rows
        self.w = cols
        self.ship_row = rows - 2  # the row under the ship shows the player's name
        self.players = {}
        self.new_game()

    # ------------------------------------------------------------ state

    def reset(self):
        self.players = {}
        self.new_game()

    def new_game(self):
        self.ticks = 0
        self.wave = 0
        self.lives = START_LIVES
        self.state = "running"
        self.over_ticks = 0
        for ship in self.players.values():
            ship.bullets = []
            ship.stunned = 0
        self.next_wave()

    def next_wave(self):
        self.wave += 1
        cols = max(3, min(10, (self.w - 10) // ALIEN_STEP_X))
        top = min(1 + (self.wave - 1), self.h // 3)
        self.aliens = []
        for r, (glyph, points, color) in enumerate(ALIEN_ROWS):
            for c in range(cols):
                self.aliens.append(Alien(top + r * 2, 2 + c * ALIEN_STEP_X, glyph, points, color))
        self.total_aliens = len(self.aliens)
        self.alien_dir = 1
        self.bombs = []  # [y, x]
        self.message = f"WAVE {self.wave}"
        self.message_ticks = MESSAGE_TICKS

    def tick_interval(self):
        return TICK

    # ------------------------------------------------------------ input

    def handle(self, name, command):
        ship = self.players.get(name)
        if ship is None:
            ship = Ship(name, len(self.players), random.randint(0, self.w - ALIEN_W))
            self.players[name] = ship
            return
        if self.state != "running" or ship.stunned:
            return

        if command == "LEFT":
            ship.x = max(0, ship.x - SHIP_STEP)
        elif command == "RIGHT":
            ship.x = min(self.w - ALIEN_W, ship.x + SHIP_STEP)
        elif command in ("OK", "UP"):
            if len(ship.bullets) < MAX_BULLETS:
                ship.bullets.append([self.ship_row - 1, ship.x + 1])

    # ------------------------------------------------------------ logic

    def tick(self):
        self.ticks += 1
        if self.message_ticks:
            self.message_ticks -= 1

        if self.state == "game_over":
            self.over_ticks -= 1
            if self.over_ticks <= 0:
                self.new_game()
            return

        for ship in self.players.values():
            if ship.stunned:
                ship.stunned -= 1
            for bullet in ship.bullets:
                bullet[0] -= 1
            ship.bullets = [b for b in ship.bullets if b[0] >= 0]

        self._move_aliens()
        self._move_bombs()
        self._collisions()

        if not self.aliens:
            self.next_wave()
        elif self.lives <= 0 or any(a.y >= self.ship_row for a in self.aliens):
            self.state = "game_over"
            self.over_ticks = GAME_OVER_TICKS

    def _move_aliens(self):
        # fewer aliens -> they move faster; every wave is faster
        move_every = int(2 + 14 * len(self.aliens) / self.total_aliens) - (self.wave - 1)
        if self.ticks % max(1, move_every):
            return
        hits_edge = any(
            a.x + self.alien_dir < 0 or a.x + ALIEN_W + self.alien_dir > self.w for a in self.aliens
        )
        if hits_edge:
            self.alien_dir = -self.alien_dir
            for a in self.aliens:
                a.y += 1
        else:
            for a in self.aliens:
                a.x += self.alien_dir

    def _move_bombs(self):
        if self.ticks % 2 == 0:
            for bomb in self.bombs:
                bomb[0] += 1
            self.bombs = [b for b in self.bombs if b[0] <= self.ship_row]

        if self.aliens and random.random() < 0.03 + 0.01 * self.wave:
            # the lowest alien in a random column drops a bomb
            shooter = random.choice(self.aliens)
            column = [a for a in self.aliens if a.x == shooter.x]
            lowest = max(column, key=lambda a: a.y)
            self.bombs.append([lowest.y + 1, lowest.x + 1])

    def _collisions(self):
        # player bullets -> aliens and bombs
        for ship in self.players.values():
            remaining = []
            for by, bx in ship.bullets:
                target = next(
                    (a for a in self.aliens if a.y == by and a.x <= bx < a.x + ALIEN_W), None
                )
                if target:
                    self.aliens.remove(target)
                    ship.score += target.points
                    continue
                bomb = next((b for b in self.bombs if b[1] == bx and b[0] in (by, by + 1)), None)
                if bomb:
                    self.bombs.remove(bomb)
                    continue
                remaining.append([by, bx])
            ship.bullets = remaining

        # bombs -> ships
        for bomb in list(self.bombs):
            if bomb[0] != self.ship_row:
                continue
            for ship in self.players.values():
                if not ship.stunned and ship.x <= bomb[1] < ship.x + ALIEN_W:
                    ship.stunned = STUN_TICKS
                    ship.times_hit += 1
                    self.lives -= 1
                    self.bombs.remove(bomb)
                    break

    # ------------------------------------------------------------ drawing

    def render(self, screen):
        text = curses.color_pair(PAIR_TEXT)
        draw_border(screen, 0, 0, self.h, self.w, text)
        oy, ox = 1, 1  # offset of the arena interior

        for a in self.aliens:
            put(screen, oy + a.y, ox + a.x, a.glyph, player_attr(a.color, bold=True))
        for by, bx in self.bombs:
            put(screen, oy + by, ox + bx, "!", text | curses.A_BOLD)

        for ship in self.players.values():
            attr = player_attr(ship.color, bold=True)
            for by, bx in ship.bullets:
                put(screen, oy + by, ox + bx, "|", attr)
            if ship.stunned and (ship.stunned // 4) % 2:
                continue  # blink after being hit
            put(screen, oy + self.ship_row, ox + ship.x, f"{ship.name[:3]:^3}", attr | curses.A_REVERSE)
            put(screen, oy + self.ship_row + 1, ox + ship.x, ship.name[:5], player_attr(ship.color))

        if self.state == "game_over":
            self._center(screen, self.h // 2, " GAME OVER ", text | curses.A_REVERSE | curses.A_BOLD)
            self._center(screen, self.h // 2 + 2, f"new game in {self.over_ticks * TICK:.0f} s", text)
        elif self.message_ticks:
            self._center(screen, self.h // 2, f" {self.message} ", text | curses.A_BOLD)
        elif not self.players:
            self._center(screen, self.h // 2, "Send a command to invaders/<name> to join", text)

        self._sidebar(screen)

    def _center(self, screen, y, msg, attr):
        put(screen, 1 + y, 1 + max(0, (self.w - len(msg)) // 2), msg, attr)

    def _sidebar(self, screen):
        x = self.w + 4
        text = curses.color_pair(PAIR_TEXT)
        put(screen, 1, x, "ALIEN INVASION", text | curses.A_BOLD)
        put(screen, 3, x, f"Wave:  {self.wave}", text)
        put(screen, 4, x, f"Lives: {'*' * max(0, self.lives)}", text)
        put(screen, 6, x, "LEFT/RIGHT  move", text)
        put(screen, 7, x, "OK or UP    fire", text)
        put(screen, 9, x, "PLAYER      SCORE", text | curses.A_UNDERLINE)
        ranking = sorted(self.players.values(), key=lambda s: -s.score)
        for i, ship in enumerate(ranking):
            put(screen, 10 + i, x, f"{ship.name:<10}  {ship.score:>5}", player_attr(ship.color, bold=True))


def main(screen, args):
    rows, cols = common.arena_size(screen)
    mq = common.MqttInput("invaders", args.host, args.port)
    common.run(screen, InvadersGame(rows, cols), mq)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common.add_arguments(parser)
    curses.wrapper(main, parser.parse_args())
