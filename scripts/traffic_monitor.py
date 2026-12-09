import argparse
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Print interface receive rate once per second.")
    parser.add_argument("interface")
    interface = parser.parse_args().interface
    rx_bytes = Path("/sys/class/net") / interface / "statistics" / "rx_bytes"
    previous = int(rx_bytes.read_text())

    while True:
        time.sleep(1)
        current = int(rx_bytes.read_text())
        print(f"{interface}: {(current - previous) * 8 / 1_000_000:.2f} Mbps", flush=True)
        previous = current


if __name__ == "__main__":
    main()
