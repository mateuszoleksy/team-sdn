import argparse
import subprocess
import time

SCENARIOS = {
    "background": (0, (("2M", 30),)),
    "bursts": (0, (("2M", 10), (None, 5), ("15M", 10), ("5M", 10))),
    "delayed": (8, (("5M", 18),)),
}
DESTINATIONS = {
    "background": ("10.0.0.2", 5201),
    "bursts": ("10.0.0.5", 5202),
    "delayed": ("10.0.0.9", 5203),
}


def main():
    parser = argparse.ArgumentParser(description="Run a timed iperf3 traffic profile.")
    parser.add_argument("scenario", choices=SCENARIOS)
    scenario = parser.parse_args().scenario
    start_delay, phases = SCENARIOS[scenario]
    destination, port = DESTINATIONS[scenario]

    time.sleep(start_delay)
    for rate, duration in phases:
        if rate is None:
            time.sleep(duration)
            continue
        subprocess.run(
            [
                "iperf3",
                "-c",
                destination,
                "-p",
                str(port),
                "-u",
                "-b",
                rate,
                "-t",
                str(duration),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
