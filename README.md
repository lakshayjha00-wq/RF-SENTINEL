# RF-SENTINEL | Phase 00

Read-only local Wi-Fi hardware feasibility diagnostic. Python 3.10+; no third-party Python dependencies. No occupancy detection yet. Only use an authorized router or hotspot in a consenting research environment.

## Run on Windows

Extract the ZIP, open the RF-SENTINEL folder in VS Code, and open PowerShell in its root. Connect to your authorized Wi-Fi network. Run:

```powershell
py -3 -m backend.main --authorized --seconds 15 --output hardware_report.json
```

If Python is not installed, install Python 3.10 or newer. If `py` is unavailable, substitute `python`. If Windows restricts WLAN information, review its location/privacy permissions and WLAN AutoConfig status. This prototype parses English `netsh` output only. It reports signal quality in percent, not native dBm. No driver changes or administrative privileges are requested by the tool.

## Run on native Linux

Install `iw`; `pciutils` and `ethtool` are optional for extra metadata. On Debian/Ubuntu:

```bash
sudo apt install iw pciutils ethtool
python3 -m backend.main --authorized --seconds 15 --output hardware_report.json
```

Use native Linux rather than WSL for direct access to the laptop's wireless interface. For multiple connected interfaces, add `--interface wlan0` (or `--interface "Wi-Fi"` on Windows), using your actual interface name. The script reads the associated link only, does not scan nearby networks, and does not capture payloads. It does not store SSIDs or BSSIDs. Review the output before sharing; interface and driver names may identify your hardware.

## Report interpretation

- Mode A: observed a successful RSSI (Linux) or signal quality (Windows) API response. This does not establish motion detection capability.
- Mode B: reserved for validated live CSI capture; cannot be enabled by Phase 00.
- Mode C: no verified available signal interface in this run (may be disconnected, missing utilities, permissions or parsing issues; not permanent proof of incompatibility).
- `candidate_unverified`: the adapter description matches a known research chipset name. Actual CSI support requires compatible OS, firmware, drivers and a separate verified acquisition backend.
- `successful_poll_hz`: rate of successful API responses, not independent RF samples. `distinct_values` describes observed quantized values only; unchanged values are not proof of caching.
- Missing metadata is null or omitted. Antenna masks are not proof of active spatial streams. Windows supported radio types are reported as a driver string when available. No SNR or phase values are fabricated.
- Exit status 0 means Mode A; 2 means no supported measurement was verified or invalid arguments.

## Tests

```bash
python -m unittest discover -s tests -v
```

Fixtures are synthetic parser examples only. They are never used for live reporting.

## Scope and next milestone

Phase 00 only. No dashboard, CSI extractor, classifier or person count has been implemented. Native WLAN API and CSI-specific drivers are future integrations. Phase 01 should depend on a verified signal source; collect actual measurements in an authorized controlled environment, rather than treating polling as radar. The included project specification is the requested roadmap, not completed functionality.

## References

- Microsoft WLAN query API: https://learn.microsoft.com/en-us/windows/win32/api/wlanapi/nf-wlanapi-wlanqueryinterface
- Microsoft signal-quality metadata: https://learn.microsoft.com/en-us/windows/win32/api/wlanapi/ns-wlanapi-wlan_association_attributes
- Linux iw: https://wireless.docs.kernel.org/en/latest/en/users/documentation/iw.html
- PicoScenes installation: https://ps.zpj.io/manual/installation.html
- PicoScenes hardware: https://ps.zpj.io/manual/hardware.html

## Phase 01 — signal monitor (Windows native RSSI, legacy fallback)

Connect only to an authorized router/hotspot. The monitor reads local link metrics; it does not scan other networks, capture packets, or estimate occupancy. Stop the monitor before changing networks. Windows native API support is unverified on physical hardware; if the driver denies the RSSI query, auto mode uses the Phase 00 backend. Native mode uses the documented `WlanQueryInterface` RSSI opcode, not a conversion of percentage to dBm. The legacy Windows parser requires English output. Python standard library only.

```powershell
python -m backend.monitor --authorized --interface "Wi-Fi" --seconds 60 --interval 0.5 --output phase01_report.json --csv signal_samples.csv
```

`--backend native` forces native RSSI and fails if unavailable; `--backend legacy` selects the original backend. The terminal prints each successful reading. Use Ctrl+C to stop collection early. JSON and CSV are written only when requested. CSV timestamps are relative to the first recorded sample. The actual RF update frequency remains unknown; repeated driver values may be cached or quantized. The monitor reports constant/variable/no-readings, descriptive statistics, and percentage saturation (if applicable), never a person count. Keep laptop and router fixed during a measurement session. Use only informed consenting participants if later conducting research. This version does not implement CSI or a graphical dashboard.

Official API reference: https://learn.microsoft.com/en-us/windows/win32/api/wlanapi/nf-wlanapi-wlanqueryinterface and https://learn.microsoft.com/en-us/windows/win32/api/wlanapi/ne-wlanapi-wlan_intf_opcode.
