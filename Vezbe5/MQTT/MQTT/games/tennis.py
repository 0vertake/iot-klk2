"""Table Tennis - multiplayer team paddle game over MQTT.

Players are automatically split into two teams (LEFT and RIGHT). Every player
has their own paddle in their own column, so a team defends its goal with
several "lines of defense". A team with no players has a wall instead.

    python tennis.py --host localhost

Topic:   tennis/<name>
Payload: UP / DOWN = move paddle
"""
import argparse
import curses
import random

import common
from common import PAIR_DIM, PAIR_TEXT, draw_border, player_attr, put

BASE_TICK = 0.05  # seconds per step at the start of a point
MIN_TICK = 0.025  # fastest the ball can go
SPEEDUP = 0.002  # faster after every hit
SERVE_TICKS = 25  # pause before a serve
COLUMN_GAP = 3  # gap between paddle columns of the same team


class Paddle:
    def __init__(self, name, color, team, y):
        self.name = name
        self.color = color
        self.team = team  # "L" or "R"
        self.y = y  # top edge of the paddle
        self.hits = 0


class TennisGame:
    def __init__(self, rows, cols):
        self.h = rows
        self.w = cols
        self.paddle_h = max(3, rows // 6)
        self.paddle_step = max(2, self.paddle_h // 2)
        self.reset()

    # ------------------------------------------------------------ state

    def reset(self):
        self.players = {}
        self.teams = {"L": [], "R": []}
        self.score = {"L": 0, "R": 0}
        self.serve(random.choice([-1, 1]))

    def serve(self, direction):
        self.bx = self.w // 2
        self.by = self.h / 2 + random.uniform(-self.h / 4, self.h / 4)
        self.vx = direction  # exactly one column per tick
        self.vy = random.choice([-0.5, -0.3, 0.3, 0.5])  # rows per tick
        self.rally = 0
        self.wait = SERVE_TICKS

    def tick_interval(self):
        return max(MIN_TICK, BASE_TICK - SPEEDUP * self.rally)

    def column(self, paddle):
        """Paddle column: the first team member is closest to the goal, the next one in front of them."""
        max_lines = max(1, (self.w // 2 - 4) // COLUMN_GAP)
        k = self.teams[paddle.team].index(paddle) % max_lines
        if paddle.team == "L":
            return 1 + COLUMN_GAP * k
        return self.w - 2 - COLUMN_GAP * k

    # ------------------------------------------------------------ input

    def handle(self, name, command):
        paddle = self.players.get(name)
        if paddle is None:
            team = "L" if len(self.teams["L"]) <= len(self.teams["R"]) else "R"
            paddle = Paddle(name, len(self.players), team, (self.h - self.paddle_h) // 2)
            self.players[name] = paddle
            self.teams[team].append(paddle)
            return

        if command == "UP":
            paddle.y = max(0, paddle.y - self.paddle_step)
        elif command == "DOWN":
            paddle.y = min(self.h - self.paddle_h, paddle.y + self.paddle_step)

    # ------------------------------------------------------------ logic

    def tick(self):
        if self.wait:
            self.wait -= 1
            return

        nx = self.bx + self.vx
        ny = self.by + self.vy

        # bounce off the top and bottom walls
        if ny < 0:
            ny, self.vy = -ny, -self.vy
        elif ny > self.h - 1:
            ny, self.vy = 2 * (self.h - 1) - ny, -self.vy

        # paddles of the defending team (the one whose goal the ball is heading to)
        team = "L" if self.vx < 0 else "R"
        defenders = self.teams[team]
        if not defenders:
            # empty team -> its side is a wall
            if nx < 0 or nx > self.w - 1:
                self.vx = -self.vx
                nx = self.bx
        else:
            for paddle in defenders:
                if nx == self.column(paddle) and paddle.y <= round(ny) < paddle.y + self.paddle_h:
                    center = paddle.y + (self.paddle_h - 1) / 2
                    offset = (ny - center) / (self.paddle_h / 2)  # -1 .. 1
                    self.vy = max(-0.9, min(0.9, offset * 0.8))
                    self.vx = -self.vx
                    nx = self.column(paddle) + self.vx
                    paddle.hits += 1
                    self.rally += 1
                    break

        if nx < 0:
            self.score["R"] += 1
            self.serve(-1)
            return
        if nx > self.w - 1:
            self.score["L"] += 1
            self.serve(1)
            return

        self.bx, self.by = nx, ny

    # ------------------------------------------------------------ drawing

    def render(self, screen):
        text = curses.color_pair(PAIR_TEXT)
        draw_border(screen, 0, 0, self.h, self.w, text)
        oy, ox = 1, 1

        mid = self.w // 2
        for y in range(0, self.h, 2):
            put(screen, oy + y, ox + mid, ":", curses.color_pair(PAIR_DIM))

        for paddle in self.players.values():
            x = ox + self.column(paddle)
            attr = player_attr(paddle.color, bold=True) | curses.A_REVERSE
            label = paddle.name[: self.paddle_h].ljust(self.paddle_h)  # name written down the paddle
            for i, ch in enumerate(label):
                put(screen, oy + paddle.y + i, x, ch, attr)

        put(screen, oy + round(self.by), ox + self.bx, "O", text | curses.A_BOLD)

        score = f" {self.score['L']} : {self.score['R']} "
        put(screen, 0, 1 + mid - len(score) // 2, score, text | curses.A_BOLD | curses.A_REVERSE)
        if not self.players:
            msg = "Send UP/DOWN to tennis/<name> to join"
            put(screen, oy + self.h // 2 - 2, ox + max(0, (self.w - len(msg)) // 2), msg, text)

        self._sidebar(screen)

    def _sidebar(self, screen):
        x = self.w + 4
        text = curses.color_pair(PAIR_TEXT)
        put(screen, 1, x, "TABLE TENNIS", text | curses.A_BOLD)
        put(screen, 3, x, f"LEFT {self.score['L']:>3} : {self.score['R']:<3} RIGHT", text | curses.A_BOLD)
        put(screen, 5, x, "UP/DOWN  move paddle", text)
        row = 7
        for team, title in (("L", "LEFT TEAM"), ("R", "RIGHT TEAM")):
            put(screen, row, x, f"{title:<12}   HITS", text | curses.A_UNDERLINE)
            row += 1
            for paddle in self.teams[team]:
                put(screen, row, x, f"{paddle.name:<10}  {paddle.hits:>5}", player_attr(paddle.color, bold=True))
                row += 1
            row += 1


def main(screen, args):
    rows, cols = common.arena_size(screen)
    mq = common.MqttInput("tennis", args.host, args.port)
    common.run(screen, TennisGame(rows, cols), mq)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common.add_arguments(parser)
    curses.wrapper(main, parser.parse_args())
