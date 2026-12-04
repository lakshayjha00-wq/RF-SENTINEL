import argparse
import json
from pathlib import Path
from .acquisition.hardware_detector import diagnose


def main():
    parser = argparse.ArgumentParser(description='RF-SENTINEL Phase 00: local Wi-Fi hardware diagnostics')
    parser.add_argument('--authorized', action='store_true', help='Confirm you own or have permission to use the associated network for research.')
    parser.add_argument('--interface', help='Exact Wi-Fi interface name; automatic only if one is connected.')
    parser.add_argument('--seconds', type=float, default=6)
    parser.add_argument('--interval', type=float, default=1)
    parser.add_argument('--output', type=Path, help='Optional JSON report path; no file is written by default.')
    args = parser.parse_args()
    if not args.authorized:
        parser.error('Connect to your authorized router/hotspot and pass --authorized.')
    if not 1 <= args.seconds <= 120 or not .25 <= args.interval <= 10:
        parser.error('seconds must be 1–120 and interval 0.25–10.')
    report = diagnose(args.interface, args.seconds, args.interval)
    data = json.dumps(report, indent=2, ensure_ascii=False)
    print(data)
    if args.output:
        args.output.write_text(data+'\n', encoding='utf-8')
    return 0 if report['mode'] == 'A' else 2

if __name__ == '__main__':
    raise SystemExit(main())
