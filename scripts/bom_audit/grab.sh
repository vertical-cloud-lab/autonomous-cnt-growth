#!/bin/sh
# grab.sh URL OUTFILE [WAIT_S] [DISPLAY] [MUST_CONTAIN]: type URL in Chrome's address bar like a person, wait,
# click the page's left margin, select all, copy, and write the clipboard to OUTFILE. No CDP, no Playwright.
URL="$1"; OUT="$2"; W="${3:-8}"; export DISPLAY="${4:-:99}"; MUST="${5:-}"
sl() { python3 -c "import time; time.sleep($1)"; }
copy() { printf '' | xclip -selection clipboard; xdotool mousemove 3 600 click 1; sl 0.4; xdotool key ctrl+a; sl 0.3
         xdotool key ctrl+c; sl 0.6; xclip -o -selection clipboard > "$OUT" 2>/dev/null; }
xdotool mousemove 700 62 click 1; sl 0.4
xdotool key ctrl+a
xdotool type --delay 15 "$URL"
xdotool key Return
sl "$W"
copy
if [ ! -s "$OUT" ] || { [ -n "$MUST" ] && ! grep -qi -- "$MUST" "$OUT"; }; then sl 6; copy; fi
xdotool key Escape
wc -c < "$OUT"
