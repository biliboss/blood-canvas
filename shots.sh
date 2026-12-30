#!/bin/bash
# shots.sh [what blood-canvas takes]: takes the picture of each saved frame, for `/frames/<name>/shot.png`. No model: only Chrome, with no script and no network.
cd "$(dirname "$0")"
screens= state=
while [ $# -gt 0 ]; do case $1 in --state) state=$2; shift 2;; --port) shift 2;; -*) shift;; *) screens=$1; shift;; esac; done
screens=${screens:-canvas}; state=${state:-$screens/.state}
home=${TMPDIR:-$HOME/.cache/blood-live/tmp}/shots; mkdir -p "$home"
csp="default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:"
declare -A done
while :; do
  for html in "$screens"/*.html; do
    [ -f "$html" ] || continue
    name=$(basename "$html" .html)
    # The place file has no line end, so `read` fails even when it reads well: look at the numbers only.
    w= h=; [ -f "$screens/$name.place" ] && read -r _ _ w h < "$screens/$name.place"
    [[ $w =~ ^[0-9]+$ && $h =~ ^[0-9]+$ ]] || { w=1280 h=800; }
    # A very large frame gives a very large picture: 16384 is the limit of Chrome.
    [ "$w" -gt 16384 ] && w=16384; [ "$h" -gt 16384 ] && h=16384
    key="$(stat -c %y "$html") $w $h"
    [ "${done[$name]-}" = "$key" ] && [ -f "$state/$name.png" ] && continue
    { printf '<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="%s">' "$csp"; cat "$html"; } > "$home/page.html"
    rm -f "$home/shot.png"
    timeout 20 google-chrome --headless --hide-scrollbars --user-data-dir="$home/chrome" \
      --window-size="$w,$h" --screenshot="$home/shot.png" "file://$home/page.html" >/dev/null 2>&1
    # The frame changed or left meanwhile: this picture is old.
    [ "$(stat -c %y "$html" 2>/dev/null) $w $h" = "$key" ] || continue
    done[$name]=$key
    if [ -f "$home/shot.png" ]; then mv "$home/shot.png" "$state/$name.png"; else echo "$(date +%T) no picture of $name"; fi
  done
  sleep 0.5
done
