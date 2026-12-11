#!/bin/sh
# Type a URL into Chrome's address bar on :99 like a person: click the bar, select all, type, Enter.
# Delete before Enter drops Chrome's inline autocompletion, which otherwise completes a typed URL that is a
# prefix of one visited earlier (a search for "SS-4C" went to the earlier "SS-4C-1%2F3").
export DISPLAY=:99
xdotool mousemove 700 62 click 1
python3 -c "import time; time.sleep(0.4)"
xdotool key ctrl+a
xdotool type --delay 35 "$1"
python3 -c "import time; time.sleep(0.3)"
xdotool key Delete
xdotool key Return
