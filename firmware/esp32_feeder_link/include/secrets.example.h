// Copy this file to secrets.h (same folder) and fill it in. secrets.h is never pushed to GitHub.
// The ESP32 only joins 2.4 GHz networks: use a phone hotspot (campus WiFi blocks devices from each other).
#pragma once

#define WIFI_SSID "your_hotspot_name"
#define WIFI_PASSWORD "your_hotspot_password"

// AI server: the laptop address on the hotspot and port 8000. Only a first guess:
// ai_v2/kibbly_demo.bat (choice 2) tells the camera the right address, and the camera remembers it.
#define AI_SERVER "172.20.10.6:8000"

// Must match KIBBLY_FEEDER_KEY on the AI server (default demo_feeder_key).
#define FEEDER_KEY "demo_feeder_key"
