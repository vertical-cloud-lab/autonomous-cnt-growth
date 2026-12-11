#!/bin/sh
# Sign in once. The values go from the environment straight into xdotool's stdin: they never
# appear in a command line, a log or a screenshot (screenshots only after the form is submitted).
# The coordinates are the sign-in page's fields at 1600x1000 (account-login.cfm?alt=1, 2026-12-11); check them on a
# screenshot of the empty form first. Run once; stop at a captcha, a code prompt or a failed sign-in.
export DISPLAY=:99
p() { python3 -c "import time; time.sleep($1)"; }
xdotool mousemove 424 304 click 1; p 0.5; xdotool key ctrl+a
python3 -c 'import os,sys; sys.stdout.write(os.environ["LESKER_USERNAME"])' | xdotool type --delay 60 --file -
p 0.7
xdotool mousemove 424 372 click 1; p 0.5; xdotool key ctrl+a
python3 -c 'import os,sys; sys.stdout.write(os.environ["LESKER_PASSWORD"])' | xdotool type --delay 60 --file -
p 0.8
xdotool mousemove 260 414 click 1
echo "submitted"
