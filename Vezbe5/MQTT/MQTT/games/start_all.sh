#!/usr/bin/env bash
# Starts the MQTT broker (Docker) and all four games on Linux or macOS,
# in one tmux session split into 4 panes (1/4 of the terminal each):
#
#     SNAKE          | ALIEN INVASION
#     TABLE TENNIS   | LIGHT CYCLES
#
#   bash start_all.sh            broker + 4 games
#   bash start_all.sh --stop     close the games and stop the broker
#
# Maximize the terminal window BEFORE running it - the games measure their size at start.
# Inside tmux: click a pane to select it (mouse is on), Ctrl+b d = detach (games keep running),
#              "tmux attach -t mqtt-games" = back to the games.

set -u

SESSION="mqtt-games"
GAMES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BROKER_DIR="$(cd "$GAMES_DIR/../broker" && pwd)"
OS="$(uname -s)"

STOP=0
for arg in "$@"; do
    case "$arg" in
        --stop) STOP=1 ;;
        -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
        *) echo "Unknown option: $arg (use --stop or --help)"; exit 1 ;;
    esac
done

red()    { printf '\033[31m%s\033[0m\n' "$*"; }
green()  { printf '\033[32m%s\033[0m\n' "$*"; }
yellow() { printf '\033[33m%s\033[0m\n' "$*"; }

# ---------------------------------------------------------------- docker

DOCKER="docker"

docker_ok() { $DOCKER info >/dev/null 2>&1; }

compose() {
    if $DOCKER compose version >/dev/null 2>&1; then
        (cd "$BROKER_DIR" && $DOCKER compose -p mqtt5 "$@")
    elif command -v docker-compose >/dev/null 2>&1; then
        if [ "$DOCKER" = "sudo docker" ]; then
            (cd "$BROKER_DIR" && sudo docker-compose -p mqtt5 "$@")
        else
            (cd "$BROKER_DIR" && docker-compose -p mqtt5 "$@")
        fi
    else
        red "Docker Compose is not installed."
        exit 1
    fi
}

ensure_docker() {
    if ! command -v docker >/dev/null 2>&1; then
        red "Docker is not installed."
        exit 1
    fi
    docker_ok && return

    if [ "$OS" = "Darwin" ]; then
        printf 'Starting Docker Desktop'
        open -a Docker || { red " - could not start Docker Desktop."; exit 1; }
        for _ in $(seq 60); do
            docker_ok && { echo " OK"; return; }
            printf '.'
            sleep 3
        done
        red " timed out. Start Docker Desktop manually and try again."
        exit 1
    fi

    # Linux: the user may not be in the "docker" group, or the service is not running
    if sudo docker info >/dev/null 2>&1; then
        DOCKER="sudo docker"
        return
    fi
    echo "Starting the Docker service (needs sudo)..."
    sudo systemctl start docker 2>/dev/null || sudo service docker start 2>/dev/null
    if docker_ok; then return; fi
    if sudo docker info >/dev/null 2>&1; then
        DOCKER="sudo docker"
        return
    fi
    red "Docker is not running. Start it and try again."
    exit 1
}

port_open() {
    if command -v nc >/dev/null 2>&1; then
        nc -z 127.0.0.1 "$1" >/dev/null 2>&1
    else
        (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null
    fi
}

# ---------------------------------------------------------------- stop

if [ "$STOP" = 1 ]; then
    tmux kill-session -t "$SESSION" 2>/dev/null && echo "Games closed."
    ensure_docker
    compose down
    exit 0
fi

# ---------------------------------------------------------------- checks

if ! command -v tmux >/dev/null 2>&1; then
    red "tmux is not installed. Install it and run this script again:"
    if [ "$OS" = "Darwin" ]; then
        echo "    brew install tmux"
    else
        echo "    sudo apt install tmux      (Debian/Ubuntu/Raspberry Pi OS)"
        echo "    sudo dnf install tmux      (Fedora)"
    fi
    exit 1
fi

# ---------------------------------------------------------------- broker

ensure_docker
echo "Starting the MQTT broker (Mosquitto)..."
compose up -d || { red "docker compose failed, see the message above."; exit 1; }

for _ in $(seq 60); do
    port_open 1883 && break
    sleep 0.5
done
if ! port_open 1883; then
    red "The broker is not answering on port 1883."
    exit 1
fi
green "Broker is running on port 1883."

# ---------------------------------------------------------------- python packages

PY="$(command -v python3 || command -v python)"
if [ -z "$PY" ]; then
    red "Python 3 is not installed."
    exit 1
fi

has_packages() { "$1" -c "import paho.mqtt, curses" >/dev/null 2>&1; }

if ! has_packages "$PY"; then
    # newer Linux distributions do not allow "pip install" system-wide,
    # so the packages go into a virtual environment next to the games
    VENV="$GAMES_DIR/.venv"
    if [ ! -x "$VENV/bin/python" ]; then
        echo "Creating a Python virtual environment in $VENV ..."
        "$PY" -m venv "$VENV" || {
            red "Could not create a virtual environment."
            echo "On Debian/Ubuntu install it with:  sudo apt install python3-venv"
            exit 1
        }
    fi
    if ! has_packages "$VENV/bin/python"; then
        echo "Installing Python packages..."
        "$VENV/bin/python" -m pip install -q -r "$GAMES_DIR/requirements.txt" || {
            red "pip install failed."
            exit 1
        }
    fi
    PY="$VENV/bin/python"
fi

# ---------------------------------------------------------------- broker address

if [ "$OS" = "Darwin" ]; then
    IPS="$(for i in en0 en1 en2; do ipconfig getifaddr "$i" 2>/dev/null; done | tr '\n' ' ')"
else
    IPS="$(hostname -I 2>/dev/null | tr ' ' '\n' | grep -E '^[0-9]+\.' | grep -vE '^(127|172\.17)\.' | tr '\n' ' ')"
fi
IPS="${IPS% }"
[ -z "$IPS" ] && IPS="(unknown - check your network settings)"

# ---------------------------------------------------------------- games in tmux

run_cmd() {
    # wait until tmux has its final size (the games measure it only at start)
    printf 'sleep 1.5; "%s" %s; echo; echo "Game stopped. To start it again:  %s %s"; exec "${SHELL:-bash}"' \
        "$PY" "$1" "$(basename "$PY")" "$1"
}

tmux kill-session -t "$SESSION" 2>/dev/null

COLS="$(tput cols 2>/dev/null || echo 200)"
LINES_="$(tput lines 2>/dev/null || echo 50)"

# one line less for the tmux status bar, so the size is already final when the games start
tmux new-session -d -s "$SESSION" -n games -x "$COLS" -y "$((LINES_ - 1))" -c "$GAMES_DIR" "$(run_cmd snake.py)"
tmux split-window -t "$SESSION:games" -c "$GAMES_DIR" "$(run_cmd invaders.py)"
tmux split-window -t "$SESSION:games" -c "$GAMES_DIR" "$(run_cmd tennis.py)"
tmux split-window -t "$SESSION:games" -c "$GAMES_DIR" "$(run_cmd cycles.py)"
# 4 panes in a 2x2 grid, in creation order: snake | invaders / tennis | cycles
tmux select-layout -t "$SESSION:games" tiled

tmux set-option -t "$SESSION" mouse on >/dev/null
tmux set-option -t "$SESSION" status-left " MQTT games " >/dev/null
tmux set-option -t "$SESSION" status-right " broker: $IPS : 1883 " >/dev/null
tmux set-option -t "$SESSION" status-right-length 80 >/dev/null

tmux select-pane -t "$SESSION:games.0"

echo
green "All games started. Broker address:  $IPS  (port 1883)"
echo "Topics:  snake  |  invaders/<name>  |  tennis/<name>  |  cycles/<name>"
echo "tmux: click a pane to select it, Ctrl+b d = detach, Ctrl+b z = zoom one pane to full screen."
echo "Stop everything at the end:  bash start_all.sh --stop"

# attach right away: the games wait 1.5 s and must start at the attached size
if [ -n "${TMUX:-}" ]; then
    tmux switch-client -t "$SESSION"
else
    tmux attach -t "$SESSION"
fi
