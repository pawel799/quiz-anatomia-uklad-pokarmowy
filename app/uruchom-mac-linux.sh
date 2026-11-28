#!/bin/sh
cd "$(dirname "$0")"
URL=http://localhost:8765/
( sleep 1; (command -v xdg-open >/dev/null && xdg-open "$URL") || open "$URL" ) >/dev/null 2>&1 &
if command -v python3 >/dev/null; then exec python3 -m http.server 8765
elif command -v npx >/dev/null; then exec npx -y serve -l 8765 .
else (xdg-open uklad_pokarmowy_offline.html || open uklad_pokarmowy_offline.html); fi
