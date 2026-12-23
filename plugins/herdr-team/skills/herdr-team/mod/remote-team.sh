#!/bin/sh
# The team launcher for agents on a remote machine. The herdr window is on the
# person's PC, so this only leaves a request on this terminal; the window picks
# it up and answers with a message.
#   team --add claude|codex
#   team <folder> --claude N --codex N
[ -n "$HC_TERMINAL_ID" ] || { echo "run this from a herdr terminal" >&2; exit 1; }
[ $# -gt 0 ] || { echo "usage: team --add claude|codex | team <folder> --claude N --codex N" >&2; exit 1; }
request="$(date +%s%N)"
for arg in "$@"; do request="$request|$arg"; done
hc label "$HC_TERMINAL_ID" "team=$request" >/dev/null || exit 1
echo "Request sent. The result arrives as a message; if none does within a minute, ask the person to use 'Agent team' in the command palette."
