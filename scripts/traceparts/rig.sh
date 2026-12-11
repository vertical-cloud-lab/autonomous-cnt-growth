#!/bin/sh
# Xvfb + SSH SOCKS tunnel through the CubXL Pi + a plain headed Chrome (no CDP, no remote
# debugging, no Playwright). Adapted from byu-vcl's pinned rig.sh (record/rig.sh @49677cf).
#   ./rig.sh start   # Xvfb :99, the tunnel on 127.0.0.1:1080, Chrome with its own profile in /tmp
#   ./rig.sh stop    # run in a Bash call of its own: its pkill -f patterns match any shell quoting them
# Downloads land in /tmp/traceparts/_incoming (dl_part.py moves each part's files to /tmp/traceparts/<vendor>/<part>/).
set -eu
DISP=${DISP:-:99}
SIZE=${SIZE:-1600x1000}
SOCKS_PORT=${SOCKS_PORT:-1080}
CHROME=${CHROME:-google-chrome}
PROFILE=/tmp/traceparts-profile
LOGDIR=/tmp/traceparts-logs
DL=/tmp/traceparts/_incoming
sleep_s() { python3 -c "import time; time.sleep($1)"; }

xvfb() {
    mkdir -p "$LOGDIR"
    setsid nohup Xvfb "$DISP" -screen 0 "${SIZE}x24" -nolisten tcp > "$LOGDIR/xvfb.log" 2>&1 < /dev/null &
    sleep_s 2
}
tunnel() {
    [ -n "${CUBXL_PI_USERNAME:-}" ] && [ -n "${CUBXL_PI_HOSTNAME:-}" ] || { echo "CUBXL_PI_* not set"; exit 1; }
    setsid nohup ssh -N -D "127.0.0.1:$SOCKS_PORT" -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 \
        -o BatchMode=yes -o StrictHostKeyChecking=accept-new "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" \
        > "$LOGDIR/tunnel.log" 2>&1 < /dev/null &
    sleep_s 5
}
chrome() {
    mkdir -p "$PROFILE/Default" "$DL"
    # Never offer to save the password; download straight to $DL without a prompt.
    cat > "$PROFILE/Default/Preferences" <<JSON
{"credentials_enable_service": false,
 "profile": {"password_manager_enabled": false},
 "download": {"default_directory": "$DL", "prompt_for_download": false, "directory_upgrade": true},
 "savefile": {"default_directory": "$DL"},
 "translate": {"enabled": false}}
JSON
    W=${SIZE%x*}; H=${SIZE#*x}
    DISPLAY=$DISP setsid nohup "$CHROME" --user-data-dir="$PROFILE" \
        --proxy-server="socks5://127.0.0.1:$SOCKS_PORT" \
        --no-first-run --no-default-browser-check --password-store=basic \
        --window-position=0,0 --window-size="$W,$H" --force-device-scale-factor=1 \
        about:blank > "$LOGDIR/chrome.log" 2>&1 < /dev/null &
    sleep_s 6
}
case "${1:-}" in
    start) xvfb; tunnel; chrome ;;
    xvfb) xvfb ;;
    tunnel) tunnel ;;
    chrome) chrome ;;
    stop) pkill -f "[u]ser-data-dir=$PROFILE" || true; pkill -f "[s]sh -N -D 127.0.0.1:$SOCKS_PORT" || true
          pkill -f "[X]vfb $DISP" || true; sleep_s 2; rm -rf "$PROFILE" ;;
    *) echo "usage: $0 start|xvfb|tunnel|chrome|stop"; exit 2 ;;
esac
