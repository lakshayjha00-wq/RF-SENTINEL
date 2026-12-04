
import argparse
import csv
import json
import math
import html

from pathlib import Path

from backend.dsp.filters import rolling_median
from backend.dsp.features import extract_features


def load_signal(path):

    times = []
    values = []
    source = None

    with open(path, newline="", encoding="utf-8-sig") as file:

        reader = csv.DictReader(file)

        for row in reader:

            if row["metric"] != "rssi":
                raise ValueError("Native RSSI required")

            if row["unit"] != "dBm":
                raise ValueError("Invalid measurement unit")

            if source is None:
                source = row["source"]

            if row["source"] != source:
                raise ValueError("Mixed measurement sources")

            timestamp = float(row["elapsed_s"])
            value = float(row["value"])

            if (
                not math.isfinite(timestamp)
                or timestamp < 0
                or not math.isfinite(value)
                or not -127 <= value <= 0
            ):
                raise ValueError("Invalid measurement")

            if times and timestamp <= times[-1]:
                raise ValueError("Invalid timestamp order")

            times.append(timestamp)
            values.append(value)

    if len(values) < 2:
        raise ValueError("Not enough measurements")

    return times, values, source


def create_html_report(times, values, filtered, report):

    low = min(values) - 2
    high = max(values) + 2
    duration = times[-1] - times[0]

    def plot_points(samples):

        points = []

        for t, value in zip(times, samples):

            x = 60 + 820 * (t - times[0]) / duration

            y = 30 + 250 * (high - value) / (high - low)

            points.append(f"{x:.2f},{y:.2f}")

        return " ".join(points)

    raw = plot_points(values)
    smooth = plot_points(filtered)

    grid = ""

    for i in range(6):

        y = 30 + i * 50
        value = high - (high - low) * i / 5

        grid += f"""
        <line x1="60" y1="{y}" x2="880" y2="{y}"
              stroke="#334155"/>
        <text x="50" y="{y + 4}" text-anchor="end">
            {value:.1f}
        </text>
        """

    for i in range(5):

        x = 60 + 820 * i / 4

        grid += f"""
        <text x="{x}" y="300" text-anchor="middle">
            {duration * i / 4:.1f}s
        </text>
        """

    statistics = html.escape(
        json.dumps(report, indent=4)
    )

    document = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>RF-SENTINEL Phase 02</title>

        <style>
            body {{
                background: #0b1120;
                color: #e2e8f0;
                font-family: Consolas, monospace;
                max-width: 1100px;
                margin: 30px auto;
                padding: 20px;
            }}

            .panel {{
                background: #111827;
                border: 1px solid #334155;
                padding: 20px;
                border-radius: 12px;
                margin-bottom: 20px;
            }}

            h1 {{ color: #22d3ee; }}

            svg {{ width: 100%; }}

            svg text {{
                fill: #94a3b8;
                font-size: 12px;
            }}

            pre {{
                color: #86efac;
                white-space: pre-wrap;
            }}

            .warning {{ color: #fbbf24; }}
        </style>
    </head>

    <body>

        <h1>RF-SENTINEL // SIGNAL ANALYSIS</h1>

        <p>Phase 02 - Digital Signal Processing</p>

        <div class="panel">

            <h2>RSSI Signal Trace</h2>

            <p>
                Blue: Raw RSSI |
                Green: Filtered RSSI
            </p>

            <svg viewBox="0 0 900 320">

                {grid}

                <text x="10" y="15">dBm</text>

                <polyline
                    points="{raw}"
                    fill="none"
                    stroke="#38bdf8"
                    stroke-width="1.5"
                />

                <polyline
                    points="{smooth}"
                    fill="none"
                    stroke="#22c55e"
                    stroke-width="2"
                />

            </svg>

        </div>

        <div class="panel">

            <h2>Signal Statistics</h2>

            <pre>{statistics}</pre>

        </div>

        <div class="panel warning">

            Offline measurement analysis.
            Human presence and occupancy are unknown.
            RSSI variations cannot establish their cause.

        </div>

    </body>
    </html>
    """

    Path("reports").mkdir(exist_ok=True)

    Path("reports/phase02_report.html").write_text(
        document,
        encoding="utf-8"
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--csv", required=True)
    parser.add_argument("--window", type=float, default=2.0)

    args = parser.parse_args()

    times, values, source = load_signal(args.csv)

    filtered = rolling_median(
        times,
        values,
        args.window
    )

    report = {
        "phase": "02",
        "source": source,
        "filter_window_s": args.window,
        "raw_signal": extract_features(times, values),
        "filtered_signal": extract_features(times, filtered),
        "occupancy_estimate": None,
        "presence_status": "unknown"
    }

    Path("reports").mkdir(exist_ok=True)

    Path("reports/phase02_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    create_html_report(
        times, values, filtered, report
    )

    print(json.dumps(report, indent=4))

    print("\nRF-SENTINEL: Analysis complete")
    print("HTML: reports/phase02_report.html")
    print("JSON: reports/phase02_report.json")


if __name__ == "__main__":
    main()
