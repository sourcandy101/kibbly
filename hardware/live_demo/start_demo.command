#!/bin/bash
# Kibbly live demo, macOS: double click this file. It serves this folder on http://localhost:8080
# and opens it in Chrome (Web Serial, needed to read the board, only works in Chrome or Edge).
cd "$(dirname "$0")"
python3 -m http.server 8080 --bind 127.0.0.1 &
SERVER=$!
sleep 1
open -a "Google Chrome" "http://localhost:8080" || open "http://localhost:8080"
echo "Kibbly live demo on http://localhost:8080. Close this window to stop it."
wait $SERVER
