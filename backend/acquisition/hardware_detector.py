"""Phase 00 capability report; CSI is never marked verified by a model-name match."""
import platform
import re
from .base import probe
from .linux_wifi import LinuxWifi
from .windows_wifi import WindowsWifi

CSI_PATTERN = re.compile(r'\b(?:AX200|AX201|AX210|AX211|QCA9300|AR9300|IWL5300)\b|WiFi\s+Link\s+5300|Wireless\s+Link\s+5300', re.I)


def csi_status(adapter):
    info = adapter.get('driver_info', {})
    identity = ' '.join(str(x) for x in [adapter.get('description', ''), adapter.get('driver', ''), info.get('driver','')])
    candidate = CSI_PATTERN.search(identity)
    return {'candidate_chipset': candidate[0] if candidate else None,
            'status': 'candidate_unverified' if candidate else 'unknown',
            'verified_live_csi': False,
            'note': 'No CSI acquisition backend in Phase 00. No model match is not proof of incompatibility.'}


def diagnose(interface=None, duration=6, interval=1, system=None, backend=None):
    system = system or platform.system()
    backend = backend or {'Windows': WindowsWifi, 'Linux': LinuxWifi}.get(system, lambda: None)()
    result = {'phase': '00', 'os': system, 'os_release': platform.release(), 'python': platform.python_version(),
              'mode': 'C', 'status': 'unverified', 'adapters': [], 'selected_interface': None,
              'polling': None, 'errors': [], 'occupancy_estimate': None,
              'limitations': ['No person detection or counting implemented.', 'No CSI samples acquired.', 'Signal changes are not evidence of human presence.']}
    if backend is None:
        result['errors'].append('Unsupported operating system for this prototype.')
        return result
    rows, errors = backend.discover()
    result['errors'].extend(errors)
    for row in rows:
        row['csi'] = csi_status(row)
        for key in ['firmware_version', 'channel_width_mhz', 'antenna_masks', 'reported_bands', 'reported_phy_features']:
            row.setdefault(key, row.get('firmware-version') if key == 'firmware_version' else None)
    result['adapters'] = rows
    if interface is not None:
        selected = next((r for r in rows if r['name'] == interface), None)
        if not selected:
            result['errors'].append('Requested interface not found.')
            return result
    else:
        connected = [r for r in rows if r.get('state','').lower() == 'connected']
        if len(connected) != 1:
            result['errors'].append('Connect to your authorized access point and select an interface explicitly if multiple are connected.')
            return result
        selected = connected[0]
    result['selected_interface'] = selected['name']
    result['polling'] = probe(lambda: backend.read(selected['name']), duration, interval)
    if result['polling']['successful_polls']:
        result['mode'] = 'A'
        result['status'] = 'signal_quality_available' if result['polling']['metric'] == 'signal_quality' else 'rssi_available'
    else:
        result['errors'].append('No successful signal readings. Check connection, permissions and driver.')
    return result
