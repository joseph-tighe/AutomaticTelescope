import argparse
import time

import serial

from helpers import CelestialObject
from telescope import Telescope


def open_serial(port: str, baudrate: int) -> serial.Serial:
    connection = serial.Serial(port=port, baudrate=baudrate, timeout=30)
    time.sleep(2)
    return connection


def write(connection: serial.Serial, message: str) -> None:
    connection.write((message + "\n").encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Automatic telescope controller")
    parser.add_argument("--port", default="COM5")
    parser.add_argument("--baudrate", type=int, default=115200)
    parser.add_argument("--longitude", type=float, default=-110.0)
    parser.add_argument("--latitude", type=float, default=32.0)
    parser.add_argument("--height", type=float, default=2000.0)
    parser.add_argument("--ra", type=float, default=10.625)
    parser.add_argument("--dec", type=float, default=41.2)
    parser.add_argument("--name", default="M31")
    args = parser.parse_args()

    telescope = Telescope(args.longitude, args.latitude, args.height)
    telescope.init_tracking(CelestialObject(args.name, args.ra, args.dec))
    locations = telescope.get_corse(interval_minutes=10)
    print(f"Tracking {args.name}: {len(locations)} visible locations")

    connection = open_serial(args.port, args.baudrate)
    try:
        if locations:
            first = locations[0]
            write(connection, f"{first.alt:.3f},{first.az:.3f}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
