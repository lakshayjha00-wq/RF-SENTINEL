"""Read-only local Wi-Fi diagnostics; no packet capture or network scanning."""
from dataclasses import dataclass
import os
import subprocess
import time
from typing import Optional

@dataclass
class CommandResult:
    output: str = ''
    error: Optional[str] = None

def run_command(*args: str) -> CommandResult:
    try:
        p = subprocess.run(args, capture_output=True, text=True, errors='replace',
                           timeout=8, env={**os.environ, 'LC_ALL': 'C'})
        if p.returncode:
            return CommandResult(error=f'{args[0]} exited with status {p.returncode}: {p.stderr.strip()[:200]}')
        return CommandResult(p.stdout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return CommandResult(error=f'{args[0]}: {exc}')

@dataclass
class Reading:
    interface: str
    metric: str
    value: float
    unit: str
    source: str
    monotonic_s: float


def probe(reader, duration: float = 6, interval: float = 1):
    """Measure successful API polls, not the radio's physical sampling rate."""
    start = time.monotonic()
    attempts = 0
    readings = []
    while time.monotonic() - start < duration:
        before = time.monotonic()
        attempts += 1
        value = reader()
        if value is not None:
            readings.append(value)
        remaining = min(interval - (time.monotonic() - before), duration - (time.monotonic() - start))
        if remaining > 0:
            time.sleep(remaining)
    elapsed = time.monotonic() - start
    return {
        'attempts': attempts, 'successful_polls': len(readings),
        'elapsed_s': round(elapsed, 3),
        'successful_poll_hz': round(len(readings) / elapsed, 3) if elapsed else None,
        'distinct_values': len({r.value for r in readings}),
        'metric': readings[0].metric if readings else None,
        'unit': readings[0].unit if readings else None,
        'last_value': readings[-1].value if readings else None,
        'physical_sample_rate_hz': None,
        'note': 'Repeated OS readings may be cached or quantized; poll rate is not independent RF sample rate.'
    }
