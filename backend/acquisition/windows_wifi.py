"""Windows read-only discovery using built-in utilities. English netsh output required."""
import json
import re
import time
from .base import run_command, Reading


def parse_interfaces(output):
    records = []
    current = None
    allowed = {'description', 'state', 'radio type', 'band', 'channel', 'signal'}
    for line in output.splitlines():
        if ':' not in line:
            continue
        key, val = (x.strip() for x in line.split(':', 1))
        key = key.lower()
        if key == 'name':
            current = {'name': val}
            records.append(current)
        elif current is not None and key in allowed:
            current[key] = val
    return records


def parse_driver_info(output):
    records = []
    current = None
    allowed = {'driver', 'vendor', 'provider', 'date', 'version', 'radio types supported', 'number of supported bands'}
    for line in output.splitlines():
        if ':' not in line:
            continue
        key, val = (x.strip() for x in line.split(':', 1))
        key = key.lower()
        if key == 'interface name':
            current = {'name': val}
            records.append(current)
        elif current is not None and key in allowed:
            current[key] = val
    return records


def get_reading(record):
    if record.get('state', '').lower() != 'connected':
        return None
    m = re.fullmatch(r'(\d+)\s*%', record.get('signal', ''))
    if not m or not 0 <= int(m[1]) <= 100:
        return None
    return Reading(record['name'], 'signal_quality', float(m[1]), '%', 'netsh wlan show interfaces', time.monotonic())


class WindowsWifi:
    def discover(self):
        interfaces = run_command('netsh', 'wlan', 'show', 'interfaces')
        drivers = run_command('netsh', 'wlan', 'show', 'drivers')
        errors = [r.error for r in (interfaces, drivers) if r.error]
        rows = parse_interfaces(interfaces.output)
        driver_rows = parse_driver_info(drivers.output)
        by_name = {r['name']: r for r in driver_rows}
        for row in rows:
            row['driver_info'] = by_name.get(row['name'], {})
        for row in driver_rows:
            if row['name'] not in {r['name'] for r in rows}:
                rows.append({'name': row['name'], 'driver_info': row})
        if not rows:
            errors.append('No English-language WLAN interface parsed. Check WLAN AutoConfig, permissions, connection and system language.')
        return rows, errors

    def read(self, interface):
        r = run_command('netsh', 'wlan', 'show', 'interfaces')
        for record in parse_interfaces(r.output):
            if record['name'] == interface:
                return get_reading(record)
        return None
