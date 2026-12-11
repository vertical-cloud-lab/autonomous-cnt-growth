#!/bin/sh
# Type a URL into Chrome's address bar on :99 like a person: click the bar, select all, type, Enter.
export DISPLAY=:99
xdotool mousemove 700 62 click 1
python3 -c "import time; time.sleep(0.4)"
xdotool key ctrl+a
xdotool type --delay 35 "$1"
xdotool key Return
