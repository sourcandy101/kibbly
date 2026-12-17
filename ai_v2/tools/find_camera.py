"""Find the ESP32-CAM on the WiFi: asks every address of this PC's network for /status.

Used by kibbly_demo.bat so nobody has to read the IP in a serial monitor.

    python tools/find_camera.py                 # print the camera address
    python tools/find_camera.py --save file.txt # also write it to a file
"""

import argparse
import concurrent.futures
import ipaddress
import json
import pathlib
import socket
import sys
import urllib.request


def own_addresses() -> set:
    found = set()
    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        probe.connect(("8.8.8.8", 80))  # sends nothing, only picks the WiFi address
        found.add(probe.getsockname()[0])
        probe.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            found.add(info[4][0])
    except OSError:
        pass
    return {ip for ip in found if not ip.startswith(("127.", "169.254."))}


def ask_status(ip: str):
    try:
        with urllib.request.urlopen(f"http://{ip}/status", timeout=1.0) as response:
            status = json.loads(response.read().decode("utf-8"))
        return ip, status if "frame_size" in status else None
    except Exception:
        return ip, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", help="file to write the camera address into")
    args = parser.parse_args()

    mine = own_addresses()
    if not mine:
        print("This PC is not on any WiFi. Join the same hotspot as the camera, then try again.")
        sys.exit(1)
    networks = {ipaddress.ip_network(f"{ip}/24", strict=False) for ip in mine}
    candidates = [str(host) for net in networks for host in net.hosts() if str(host) not in mine]
    print(f"This PC: {', '.join(sorted(mine))}. Looking for the camera on {len(candidates)} addresses...")

    with concurrent.futures.ThreadPoolExecutor(max_workers=64) as pool:
        cameras = [(ip, status) for ip, status in pool.map(ask_status, candidates) if status]

    if not cameras:
        print("No camera found. Check that:")
        print("  1. the camera is powered and its serial monitor said 'Ready'")
        print("  2. this PC is on the same hotspot as the camera (2.4 GHz)")
        print("  3. it is not campus WiFi: it blocks devices from reaching each other")
        sys.exit(1)

    ip, status = cameras[0]
    print(f"Camera found at {ip} (signal {status.get('rssi_dbm')} dBm, {status.get('frame_size')})")
    if len(cameras) > 1:
        print("Other cameras: " + ", ".join(other for other, _ in cameras[1:]))
    if args.save:
        path = pathlib.Path(args.save)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(ip, encoding="ascii")


if __name__ == "__main__":
    main()
