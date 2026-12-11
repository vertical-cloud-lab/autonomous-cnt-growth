#!/bin/sh
# Sign in once to mks.com. The values go from the environment straight into xdotool's stdin:
# they never appear in a command line, a log or a screenshot (screenshots only after the form is submitted).
# Coordinates are the "Sign In" modal's fields at 1600x1000 (https://www.mks.com/login, header "Sign In",
# after "Decline all optional cookies" on the consent banner, 2026-12-11); check them on a screenshot of the
# empty form first. "Show Password" stays unchecked. Run once; stop at a captcha, a code prompt or a failed
# sign-in, and never retry in a loop.
export DISPLAY=:99
p() { python3 -c "import time; time.sleep($1)"; }
xdotool mousemove 798 260 click 1; p 0.5; xdotool key ctrl+a
python3 -c 'import os,sys; sys.stdout.write(os.environ["MKS_USERNAME"])' | xdotool type --delay 60 --file -
p 0.7
xdotool mousemove 798 325 click 1; p 0.5; xdotool key ctrl+a
python3 -c 'import os,sys; sys.stdout.write(os.environ["MKS_PASSWORD"])' | xdotool type --delay 60 --file -
p 0.8
xdotool mousemove 798 397 click 1
echo "submitted"
