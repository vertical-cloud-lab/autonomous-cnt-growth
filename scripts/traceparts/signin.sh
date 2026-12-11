#!/bin/sh
# Sign in once to traceparts.com. The values go from the environment straight into xdotool's stdin:
# they never appear in a command line, a log or a screenshot (screenshots only after the form is submitted).
# Coordinates are the sign-in form's fields at 1600x1000 (https://www.traceparts.com/en/sign-in, 2026-12-11,
# after "Continue without agreeing" on the cookie dialog); check them on a screenshot of the empty form first.
# Run once; stop at an MTCaptcha, a code prompt or a failed sign-in, and never retry in a loop.
export DISPLAY=:99
p() { python3 -c "import time; time.sleep($1)"; }
xdotool mousemove 928 420 click 1; p 0.5; xdotool key ctrl+a
python3 -c 'import os,sys; sys.stdout.write(os.environ["TRACEPARTS_USERNAME"])' | xdotool type --delay 60 --file -
p 0.7
xdotool mousemove 928 473 click 1; p 0.5; xdotool key ctrl+a
python3 -c 'import os,sys; sys.stdout.write(os.environ["TRACEPARTS_PASSWORD"])' | xdotool type --delay 60 --file -
p 0.8
xdotool mousemove 847 583 click 1
echo "submitted"
