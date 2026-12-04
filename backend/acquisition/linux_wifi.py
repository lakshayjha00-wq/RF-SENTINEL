"""Read only associated-link metadata and local adapter properties."""
from pathlib import Path
import re
import time
from .base import run_command, Reading


def parse_link(output):
    if not re.search(r'^Connected to ', output, re.M):
        return {'state': 'disconnected_or_unknown'}
    row = {'state': 'connected'}
    for key, pattern in [('rssi_dbm', r'^\s*signal:\s*(-?\d+(?:\.\d+)?)\s*dBm'), ('frequency_mhz', r'^\s*freq:\s*(\d+)')]:
        m = re.search(pattern, output, re.M)
        if m:
            row[key] = float(m[1]) if key == 'rssi_dbm' else int(m[1])
    return row


def band(frequency):
    if 2400 <= frequency < 2500:
        return '2.4 GHz'
    if 4900 <= frequency < 5925:
        return '5 GHz'
    if 5925 <= frequency < 7125:
        return '6 GHz'
    return None


def sys_read(path):
    try:
        return path.read_text().strip()
    except OSError:
        return None


class LinuxWifi:
    def discover(self):
        errors = []
        rows = []
        result = run_command('iw', 'dev')
        names = set(re.findall(r'^\s*Interface\s+(\S+)', result.output, re.M))
        root = Path('/sys/class/net')
        if root.is_dir():
            names.update(p.name for p in root.iterdir() if (p/'wireless').exists() or (p/'phy80211').exists())
        if result.error:
            errors.append(result.error)
        for name in sorted(names):
            base = root/name/'device'
            row = {'name': name, 'vendor_id': sys_read(base/'vendor'), 'device_id': sys_read(base/'device')}
            if (base/'driver').exists():
                row['driver'] = (base/'driver').resolve().name
            if base.exists() and re.fullmatch(r'[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]', base.resolve().name):
                pci = run_command('lspci', '-s', base.resolve().name, '-nn')
                if pci.output.strip():
                    row['description'] = pci.output.strip()
            info = run_command('ethtool', '-i', name)
            for line in info.output.splitlines():
                k, _, v = line.partition(':')
                if k in {'driver', 'version', 'firmware-version'}:
                    row[k] = v.strip()
            link = run_command('iw', 'dev', name, 'link')
            row.update(parse_link(link.output))
            if link.error:
                errors.append(link.error)
            if 'frequency_mhz' in row:
                row['band'] = band(row['frequency_mhz'])
            info = run_command('iw', 'dev', name, 'info')
            match = re.search(r'width:\s*(\d+)\s*MHz', info.output)
            if match:
                row['channel_width_mhz'] = int(match[1])
            match = re.search(r'^\s*wiphy\s+(\d+)', info.output, re.M)
            if match:
                phy = run_command('iw', 'phy', 'phy'+match[1], 'info')
                row['reported_bands'] = sorted({band(int(f)) for f in re.findall(r'\*\s+(\d+)\s+MHz', phy.output) if band(int(f))})
                ant = re.search(r'Available Antennas:\s*TX\s+(0x[0-9a-f]+)\s*RX\s+(0x[0-9a-f]+)', phy.output, re.I)
                if ant:
                    row['antenna_masks'] = {'tx': ant[1], 'rx': ant[2]}
                row['reported_phy_features'] = [label for pattern,label in [(r'HT Capabilities', 'HT'),(r'VHT Capabilities','VHT'),(r'HE Iftypes|HE MAC Capabilities','HE'),(r'EHT Iftypes|EHT MAC Capabilities','EHT')] if re.search(pattern,phy.output)]
            rows.append(row)
        if not rows:
            errors.append('No wireless interface found in this environment.')
        return rows, errors

    def read(self, interface):
        result = run_command('iw', 'dev', interface, 'link')
        row = parse_link(result.output)
        if 'rssi_dbm' not in row:
            return None
        return Reading(interface, 'rssi', row['rssi_dbm'], 'dBm', 'iw dev link', time.monotonic())
