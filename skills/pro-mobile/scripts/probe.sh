#!/usr/bin/env bash
# Compatible with the Bash shipped by macOS.
set -eu

fail() { printf '%s\n' "$1" >&2; exit 1; }
route=${1:-}
serial=${2:-}
if [ "$#" -gt 2 ] || { [ -n "$serial" ] && [ "$route" != android ]; }; then
  fail 'Only android accepts one serial.'
fi
case "$route" in
  pinky)
    if command -v pinkyctl >/dev/null; then exec pinkyctl devices; fi
    pinky=/Applications/Pinky.app/Contents/MacOS/Pinky
    [ -x "$pinky" ] || fail pinky=missing
    exec "$pinky" devices ;;
  android|android-local) ;;
  *) fail 'Usage: bash probe.sh android [serial] | android-local | pinky' ;;
esac

command -v android >/dev/null || fail android=missing
if [ -f "$HOME/.androidrc" ] && tr -d '\r' < "$HOME/.androidrc" | grep -Fxq -- '--no-metrics'; then
  echo metrics=configured
else
  echo metrics=use-flag
fi
android --no-metrics -V || fail android=failed
if [ "$route" = android-local ]; then exit 0; fi

command -v adb >/dev/null || fail adb=missing
listing=$(adb devices -l) || fail adb=failed
printf '%s\n' "$listing"
count=0
selected=
while read -r id status rest; do
  [ -n "$id" ] && [ -n "$status" ] || continue
  [ "$id $status" != 'List of' ] || continue
  count=$((count + 1))
  if [ -z "$serial" ] || [ "$serial" = "$id" ]; then
    if [ "${status%$'\r'}" = device ]; then selected=$id; fi
  fi
done <<< "$listing"
[ "$count" -gt 0 ] || fail device=none
if [ -z "$serial" ] && [ "$count" -gt 1 ]; then fail device=select; fi
[ -n "$selected" ] || fail device=unavailable

rc=0
result=$(adb -s "$selected" shell pm path com.android.cli.interact.instrumentation 2>&1) || rc=$?
if [ "$rc" -eq 0 ] && [[ "$result" == package:* ]]; then
  echo helper=present
elif [ "$rc" -le 1 ] && [ -z "$result" ]; then
  echo helper=missing
else
  fail helper=failed
fi
