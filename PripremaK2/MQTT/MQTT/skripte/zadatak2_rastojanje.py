"""Task 2 - sends a random target distance every 30 s and collects results into a leaderboard

Measured distance must not be below the target (crossing the line).
Best valid attempt of each student counts.

    python zadatak2_rastojanje.py
    python zadatak2_rastojanje.py --host 192.168.1.10
    python zadatak2_rastojanje.py --interval 60
"""
import datetime
import random

from common import Repeater, clear_retained, connect, log, parse_args, publish_json, run_prompt, student_id

TOPIC_TASK = "rastojanje/zadatak"
TOPIC_RESULTS = "rastojanje/rezultat/#"

HELP = f"""
Topics: {TOPIC_TASK}, {TOPIC_RESULTS}
Commands:
  20       send target distance in cm (new round)
  n        send random target (10-50 cm)
  l        show leaderboard
  p        pause / resume auto send
  clear    remove retained target
  q        quit
"""


class Round:
    def __init__(self):
        self.target = None
        self.best = {}      # student -> best valid error
        self.attempts = {}  # student -> number of attempts
        self.crossed = {}   # student -> attempts below target

    def start(self, target):
        self.__init__()
        self.target = target

    def add(self, student, data):
        time = datetime.datetime.now().strftime("%H:%M:%S")
        try:
            target = float(data["target_cm"])
            measured = float(data["measured_cm"])
        except (KeyError, TypeError, ValueError):
            return f"{time}  [INVALID] {student}: {data}"

        notes = []
        if "error_cm" not in data:
            notes.append("missing error_cm")
        else:
            try:
                if abs(float(data["error_cm"]) - abs(measured - target)) > 0.5:
                    notes.append(f"wrong error_cm={data['error_cm']}")
            except (TypeError, ValueError):
                notes.append("error_cm is not a number")

        if self.target is None:
            return f"{time}  {student}: {data}  (no target yet, ignored)"
        if abs(target - self.target) > 1e-9:
            return f"{time}  {student}: target_cm={fmt(target)}, current target is {fmt(self.target)}, ignored"

        self.attempts[student] = self.attempts.get(student, 0) + 1
        error = measured - target
        if error < 0:
            self.crossed[student] = self.crossed.get(student, 0) + 1
            status = "CROSSED THE LINE"
        else:
            if student not in self.best or error < self.best[student]:
                self.best[student] = error
            status = f"error {fmt(error)} cm"
        extra = f"  [{'; '.join(notes)}]" if notes else ""
        return f"{time}  {student}: measured {fmt(measured)} cm -> {status}{extra}"

    def leaderboard(self):
        lines = [f"--- LEADERBOARD (target {fmt(self.target)} cm) ---"]
        ranked = sorted(self.best.items(), key=lambda kv: kv[1])
        for i, (student, error) in enumerate(ranked, start=1):
            lines.append(f"{i:3}. {student:<14} error {fmt(error):>6} cm   ({self.attempts[student]} attempts)")
        for student in sorted(s for s in self.attempts if s not in self.best):
            lines.append(f"   -  {student:<14} crossed the line ({self.attempts[student]} attempts)")
        if len(lines) == 1:
            lines.append("   (no results yet)")
        return "\n".join(lines)


def fmt(x):
    return "-" if x is None else f"{x:g}"


def main():
    args = parse_args("Task 2 - distance")
    game = Round()

    def on_message(topic, data, retained):
        if topic == TOPIC_TASK:
            if isinstance(data, dict) and "target_cm" in data and game.target is None:
                game.start(float(data["target_cm"]))
                log(f"Current target on broker: {fmt(game.target)} cm")
            return
        log(game.add(student_id(topic), data))
        if game.best or game.crossed:
            log(game.leaderboard())

    client = connect(args.host, args.port, [TOPIC_TASK, TOPIC_RESULTS], on_message)

    def send(target):
        lines = []
        if game.best or game.crossed:
            lines += ["Previous round:", game.leaderboard()]
        game.start(float(target))
        publish_json(client, TOPIC_TASK, {"target_cm": target}, retain=True)
        lines.append(f"New target: {target} cm")
        return "\n".join(lines)

    def send_random():
        target = random.randint(10, 50)
        while target == game.target:
            target = random.randint(10, 50)
        return send(target)

    repeater = Repeater(args.interval, send_random)

    def handle(line):
        word = line.lower()
        if word == "l":
            print(game.leaderboard())
            return
        if word == "clear":
            clear_retained(client, TOPIC_TASK)
            print("Retained target removed.")
            return
        if word == "n":
            print(send_random())
        else:
            try:
                target = int(line)
            except ValueError:
                print("Unknown command, h for help.")
                return
            if not 2 <= target <= 400:
                print("Target must be 2-400 cm.")
                return
            print(send(target))
        repeater.reset()

    run_prompt(handle, HELP, repeater)
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
