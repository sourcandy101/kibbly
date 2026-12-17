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
import urllib.error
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


def register_server(camera_ip: str, mine: set, port: int = 8000):
    """Tell a camera running the feeder link program where the AI server (this PC) is."""
    prefix = camera_ip.rsplit(".", 1)[0] + "."
    same_network = sorted(ip for ip in mine if ip.startswith(prefix)) or sorted(mine)
    address = f"{same_network[0]}:{port}"
    try:
        with urllib.request.urlopen(f"http://{camera_ip}/server?addr={address}", timeout=4):
            pass
        print(f"The camera now sends its photos to this PC ({address}).")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            print("The camera runs the camera test program: it does not send photos by itself, nothing to set.")
        else:
            print(f"Could not tell the camera the AI server address: {error}")
    except Exception as error:
        print(f"Could not tell the camera the AI server address: {error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", help="file to write the camera address into")
    parser.add_argument("--camera", help="camera address already known: check it instead of searching")
    parser.add_argument("--register", action="store_true",
                        help="also tell the camera (feeder link program) that this PC is the AI server")
    args = parser.parse_args()

    mine = own_addresses()
    if not mine:
        print("This PC is not on any WiFi. Join the same hotspot as the camera, then try again.")
        sys.exit(1)

    cameras = []
    if args.camera:
        ip, status = ask_status(args.camera)
        if status:
            cameras = [(ip, status)]
        else:
            print(f"No camera answers at {args.camera}, searching the network...")
    if not cameras:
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
    program = "feeder link" if status.get("program") == "feeder_link" else "camera test"
    print(f"Camera found at {ip} (signal {status.get('rssi_dbm')} dBm, {program} program)")
    if len(cameras) > 1:
        print("Other cameras: " + ", ".join(other for other, _ in cameras[1:]))
    if args.save:
        path = pathlib.Path(args.save)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(ip, encoding="ascii")
    if args.register:
        register_server(ip, mine)


if __name__ == "__main__":
    main()
