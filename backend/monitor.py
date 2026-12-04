"""Local terminal signal monitor. No occupancy predictions or synthetic data."""
import argparse
import csv
import json
import platform
import statistics
import time
from pathlib import Path
from .acquisition.native_wlan import NativeWlan
from .acquisition.windows_wifi import WindowsWifi
from .acquisition.linux_wifi import LinuxWifi

def summarize(rows, attempts, elapsed):
    vals = [r.value for r in rows]
    return {'phase':'01','metric':rows[0].metric if rows else None,'unit':rows[0].unit if rows else None,'source':rows[0].source if rows else None,'attempts':attempts,'successful_polls':len(rows),'elapsed_s':round(elapsed,3),'successful_poll_hz':round(len(rows)/elapsed,3) if elapsed else None,'distinct_values':len(set(vals)), 'minimum':min(vals) if vals else None,'maximum':max(vals) if vals else None,'mean':statistics.mean(vals) if vals else None,'population_stddev':statistics.pstdev(vals) if vals else None,'quality_at_ceiling_fraction':sum(v==100 for v in vals)/len(vals) if vals and rows[0].metric=='signal_quality' else None,'physical_sample_rate_hz':None,'status':'no_readings' if not vals else 'constant' if len(set(vals))==1 else 'variable','occupancy_estimate':None,'note':'Polls may be cached or quantized. Variability does not establish human presence.'}

def collect(reader, seconds, interval):
    rows=[]; errors=[]; attempts=0; start=time.monotonic()
    try:
        while time.monotonic()-start < seconds:
            t=time.monotonic(); attempts+=1
            try:
                r=reader()
                if r is None: raise OSError('No connected reading')
                if rows and (r.metric,r.unit,r.source)!=(rows[0].metric,rows[0].unit,rows[0].source): raise OSError('Measurement source changed; restart monitor')
                rows.append(r)
                print(f'{r.monotonic_s-start:7.2f}s  {r.value:7.1f} {r.unit:4s}  {r.source}',flush=True)
            except OSError as e:
                errors.append(str(e)); print(f'No reading: {e}',flush=True)
            remaining=min(interval-(time.monotonic()-t),seconds-(time.monotonic()-start))
            if remaining>0: time.sleep(remaining)
    except KeyboardInterrupt: pass
    result=summarize(rows,attempts,time.monotonic()-start); result['errors']=list(dict.fromkeys(errors))
    return rows,result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--authorized',action='store_true'); p.add_argument('--seconds',type=float,default=30); p.add_argument('--interval',type=float,default=.5)
    p.add_argument('--interface'); p.add_argument('--backend',choices=['auto','native','legacy'],default='auto'); p.add_argument('--output',type=Path); p.add_argument('--csv',type=Path)
    a=p.parse_args()
    if not a.authorized: p.error('Confirm authorized network use with --authorized')
    if not 1<=a.seconds<=300 or not .25<=a.interval<=10: p.error('seconds 1–300, interval .25–10')
    system=platform.system(); native=None; notes=[]
    if system not in ('Windows','Linux'): p.error('Unsupported OS')
    if system=='Linux' and a.backend=='native': p.error('Native backend means Windows Native WLAN')
    backend=WindowsWifi() if system=='Windows' else LinuxWifi()
    adapters,errors=backend.discover(); notes.extend(errors)
    connected=[x for x in adapters if x.get('state','').lower()=='connected' and (not a.interface or x.get('name')==a.interface)]
    if system=='Windows' and a.backend!='legacy':
        try:
            if a.interface and len(connected)!=1: raise OSError('Cannot resolve specified interface')
            native=NativeWlan(connected[0].get('description') if len(connected)==1 else None)
            native.read() # verify the query before choosing a backend
        except OSError as e:
            notes.append(str(e)); print(f'Native RSSI unavailable: {e}',flush=True)
            if native: native.close(); native=None
            if a.backend=='native': p.exit(2,'Native query failed; use auto for legacy fallback.\n')
    try:
        if native: reader=native.read
        else:
            if len(connected)!=1: p.exit(2,'Connect to one authorized interface or specify --interface.\n')
            reader=lambda:backend.read(connected[0]['name'])
        rows,result=collect(reader,a.seconds,a.interval)
    finally:
        if native: native.close()
    result['diagnostic_notes']=notes
    print(json.dumps(result,indent=2))
    if a.output: a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    if a.csv:
        with a.csv.open('w',newline='',encoding='utf-8') as f:
            writer=csv.writer(f); writer.writerow(['elapsed_s','metric','value','unit','source'])
            for r in rows: writer.writerow([round(r.monotonic_s-rows[0].monotonic_s,6),r.metric,r.value,r.unit,r.source])
    return 0 if rows else 2

if __name__=='__main__': raise SystemExit(main())
