#!/usr/bin/env sh
set -eu
DIR=$(cd "$(dirname "$0")" && pwd)
PIDF="$DIR/web.pid"
LOGF="$DIR/web.log"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"

stop_web() {
  if [ -f "$PIDF" ]; then
    PID=$(cat "$PIDF" 2>/dev/null || true)
    if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
      kill "$PID" 2>/dev/null || true
      sleep 0.5
    fi
    rm -f "$PIDF"
    echo "mkarjob stopped"
  fi
}

start_web() {
  stop_web
  nohup env HOST="$HOST" PORT="$PORT" python3 "$DIR/server.py" >> "$LOGF" 2>&1 &
  PID=$!
  echo "$PID" > "$PIDF"
  sleep 0.6
  echo "mkarjob running: http://$HOST:$PORT (pid $PID)"
}

case "${1:-start}" in
  start) start_web ;;
  stop) stop_web ;;
  restart) start_web ;;
  status)
    if [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null; then
      echo "mkarjob running: http://$HOST:$PORT (pid $(cat "$PIDF"))"
    else
      echo "mkarjob stopped"
    fi
    ;;
  *) echo "Usage: $0 {start|stop|restart|status}" >&2; exit 1 ;;
esac
