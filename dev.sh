#!/bin/bash
# dev.sh [what blood-canvas takes]
# Live reload: at every saved .blood file, build and restart. A build that fails keeps the last good page up.
set -u
cd "$(dirname "$0")"
pid=
port=18453; for ((i = 1; i <= $#; i++)); do [ "${!i}" = --port ] && { n=$((i + 1)); port=${!n}; }; done
export CANVAS_DEV=1
./shots.sh "$@" & shots=$!
trap 'kill "$shots" 2>/dev/null; [ -n "$pid" ] && kill "$pid" 2>/dev/null; exit' INT TERM EXIT
last= last_ui= last_page=$(stat -c %y page.html)
while :; do
  # The page is read from its file: no build, and the open pages take it at once.
  now_page=$(stat -c %y page.html)
  if [ "$now_page" != "$last_page" ]; then
    last_page=$now_page; curl -s -X POST -H 'X-Canvas: 1' "http://127.0.0.1:$port/changed" >/dev/null
  fi
  now=$(stat -c '%n %y' ./*.blood ui/* components/*)
  if [ "$now" != "$last" ]; then
    last=$now; t=$(date +%s%N); ok=1
    now_ui=$(stat -c '%n %y' ui/*)
    if [ "$now_ui" != "$last_ui" ]; then
      if ui/build.sh; then last_ui=$now_ui; else ok=; fi
    fi
    if [ "$ok" ]; then
      # A `blood check` at the same moment stops the build: try once more.
      ./embed.sh
      if blood build --dev -o ./canvas.next || { sleep 1; blood build --dev -o ./canvas.next; }; then
        ms=$(( ($(date +%s%N) - t) / 1000000 ))
        [ -n "$pid" ] && kill "$pid" && wait "$pid" 2>/dev/null
        mv canvas.next canvas.dev; ./canvas.dev "$@" & pid=$!
        echo "$(date +%T) on air in $ms ms"
      else
        echo "$(date +%T) build failed: the last good page stays"
      fi
    fi
  fi
  sleep 0.1
done
