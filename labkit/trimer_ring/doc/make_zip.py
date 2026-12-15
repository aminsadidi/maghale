"""Build lab_trimer_ring.zip (repo root): labkit/trimer_ring code + MNPBEM17 (GPL-2.0) so that the supervisor's PC needs no internet.
usage: python labkit/trimer_ring/doc/make_zip.py <path to an MNPBEM17 checkout>"""
import os, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(KIT))
mnp = sys.argv[1]; out = os.path.join(ROOT, 'lab_trimer_ring.zip'); n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for d, ds, fs in os.walk(KIT):
        ds[:] = [x for x in ds if x not in ('results', 'summary', 'logs', 'entangle', 'MNPBEM17', '__pycache__')]
        for f in fs:
            if f.endswith('.zip'): continue
            p = os.path.join(d, f); z.write(p, os.path.join('trimer_ring', os.path.relpath(p, KIT))); n += 1
    for d, ds, fs in os.walk(mnp):
        ds[:] = [x for x in ds if x not in ('.git', 'Demo', 'Help', 'html')]
        for f in fs:
            p = os.path.join(d, f); z.write(p, os.path.join('trimer_ring', 'MNPBEM17', os.path.relpath(p, mnp))); n += 1
print(out, n, 'files', round(os.path.getsize(out) / 1e6, 1), 'MB')
