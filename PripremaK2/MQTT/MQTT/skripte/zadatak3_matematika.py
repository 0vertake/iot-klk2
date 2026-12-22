"""Task 3 - sends a random math expression every 30 s and checks answers

Only the first answer of each student per task counts.
Leaderboard: correct answers, then total answer time.

    python zadatak3_matematika.py
    python zadatak3_matematika.py --host 192.168.1.10
    python zadatak3_matematika.py --interval 20
"""
import ast
import datetime
import operator
import random
import time

from common import Repeater, clear_retained, connect, log, parse_args, publish_json, run_prompt, student_id

TOPIC_TASK = "matematika/zadatak"
TOPIC_ANSWERS = "matematika/odgovor/#"

HELP = f"""
Topics: {TOPIC_TASK}, {TOPIC_ANSWERS}
Commands:
  n          send random expression
  12*3-5     send expression (+ - * / and brackets)
  l          show leaderboard
  p          pause / resume auto send
  reset      reset scores, next task_id is 1
  clear      remove retained task
  q          quit
"""

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def evaluate(expression):
    """Safe eval: numbers, + - * / and brackets only"""

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        raise ValueError("only numbers, + - * / and brackets are allowed")

    return ev(ast.parse(expression.replace("x", "*").replace(":", "/"), mode="eval"))


def random_expression():
    """Short expression with a non-negative integer result"""
    while True:
        kind = random.choice(["a+b", "a-b", "a*b", "a+b*c", "a*b-c", "(a+b)*c"])
        a, b, c = random.randint(2, 30), random.randint(2, 20), random.randint(2, 9)
        if "*" in kind:
            a, b = random.randint(2, 12), random.randint(2, 12)
        expr = kind.replace("a", str(a)).replace("b", str(b)).replace("c", str(c))
        if evaluate(expr) >= 0:
            return expr


class Quiz:
    def __init__(self):
        self.task_id = 0
        self.expression = None
        self.correct_answer = None
        self.sent_at = None
        self.answered = {}    # task_id -> {student: (answer, correct, seconds)}
        self.score = {}       # student -> correct answers
        self.total_time = {}  # student -> time of correct answers

    def new_task(self, expression, value, task_id=None):
        self.task_id = task_id if task_id is not None else self.task_id + 1
        self.expression = expression
        self.correct_answer = value
        self.sent_at = time.time()
        self.answered.setdefault(self.task_id, {})

    def add(self, student, data):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        if not isinstance(data, dict) or "task_id" not in data or "answer" not in data:
            return f"{now}  [INVALID] {student}: {data}"
        try:
            task_id = int(data["task_id"])
            answer = float(data["answer"])
        except (TypeError, ValueError):
            return f"{now}  [INVALID] {student}: {data}"

        if self.expression is None:
            return f"{now}  {student}: {data}  (no task yet, ignored)"
        if task_id != self.task_id:
            return f"{now}  {student}: task_id={task_id}, current is {self.task_id}, ignored"
        answers = self.answered[task_id]
        if student in answers:
            return f"{now}  {student}: already answered task {task_id}, ignored"

        seconds = time.time() - self.sent_at
        correct = abs(answer - self.correct_answer) < 1e-6
        answers[student] = (answer, correct, seconds)
        self.score.setdefault(student, 0)
        self.total_time.setdefault(student, 0.0)
        if correct:
            self.score[student] += 1
            self.total_time[student] += seconds
        mark = "CORRECT" if correct else f"WRONG (correct is {fmt(self.correct_answer)})"
        return f"{now}  {student}: {fmt(answer)} -> {mark}   [{seconds:.1f} s, #{len(answers)}]"

    def leaderboard(self):
        lines = [f"--- LEADERBOARD (after task {self.task_id}) ---"]
        ranked = sorted(self.score, key=lambda s: (-self.score[s], self.total_time[s]))
        for i, student in enumerate(ranked, start=1):
            lines.append(f"{i:3}. {student:<14} {self.score[student]:3} correct   {self.total_time[student]:6.1f} s")
        if not ranked:
            lines.append("   (no answers yet)")
        return "\n".join(lines)


def fmt(x):
    return f"{x:g}"


def main():
    args = parse_args("Task 3 - math quiz")
    quiz = Quiz()

    def on_message(topic, data, retained):
        if topic == TOPIC_TASK:
            if retained and quiz.expression is None and isinstance(data, dict):
                try:
                    value = evaluate(str(data["expression"]))
                    quiz.new_task(str(data["expression"]), value, int(data["task_id"]))
                    log(f"Current task on broker: #{quiz.task_id}  {quiz.expression} = {fmt(value)}")
                except (KeyError, ValueError, SyntaxError, ZeroDivisionError):
                    pass
            return
        log(quiz.add(student_id(topic), data))

    client = connect(args.host, args.port, [TOPIC_TASK, TOPIC_ANSWERS], on_message)

    def send(expression):
        try:
            value = evaluate(expression)
        except (ValueError, SyntaxError, ZeroDivisionError) as e:
            return f"Invalid expression: {e}"
        lines = []
        if quiz.expression is not None:
            answers = quiz.answered[quiz.task_id]
            right = sum(1 for _, ok, _ in answers.values() if ok)
            lines += [f"Task {quiz.task_id} closed: {right}/{len(answers)} correct.", quiz.leaderboard()]
        quiz.new_task(expression, value)
        publish_json(client, TOPIC_TASK, {"task_id": quiz.task_id, "expression": expression}, retain=True)
        lines.append(f"Task #{quiz.task_id}: {expression} = {fmt(value)}")
        return "\n".join(lines)

    repeater = Repeater(args.interval, lambda: send(random_expression()))

    def handle(line):
        word = line.lower()
        if word == "l":
            print(quiz.leaderboard())
        elif word == "n":
            print(send(random_expression()))
            repeater.reset()
        elif word == "reset":
            quiz.__init__()
            print("Scores reset.")
        elif word == "clear":
            clear_retained(client, TOPIC_TASK)
            print("Retained task removed.")
        else:
            print(send(line.replace(" ", "")))
            repeater.reset()

    run_prompt(handle, HELP, repeater)
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
