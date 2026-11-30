"""Bring the results of the supervisor's PC (lab kit labkit/trimer_ring) into the repository.
usage: python isi/analysis/ingest_pc.py path/to/results_trimer_YYYYMMDD_HHMM.zip [more zips ...]
Extracts results/, summary/ and logs/ into isi/results/pc/ (newer files win), prints what is there:
paper-1 mesh checks (summary/paper1_mesh.csv), trimer screening (summary/screening.csv), number of solved wavelengths."""
import os, sys, zipfile, csv, glob
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'results', 'pc')


def main(zips):
    os.makedirs(OUT, exist_ok=True)
    for z in zips:
        with zipfile.ZipFile(z) as f:
            for m in f.infolist():
                name = m.filename.replace('\\', '/')
                if name.endswith('/') or '..' in name: continue
                if not name.split('/')[0] in ('results', 'summary', 'logs'): continue
                dst = os.path.join(OUT, *name.split('/'))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with f.open(m) as src, open(dst, 'wb') as d: d.write(src.read())
        print('extracted', z)
    n = len(glob.glob(os.path.join(OUT, 'results', '*', '*', 'lam_*.csv')))
    print('solved (geometry, mesh, wavelength) files:', n)
    for h in sorted(glob.glob(os.path.join(OUT, 'results', 'h*'))):
        print('  mesh', os.path.basename(h), ':', len(glob.glob(os.path.join(h, '*'))), 'geometries')
    f = os.path.join(OUT, 'summary', 'paper1_mesh.csv')
    if os.path.exists(f):
        rows = list(csv.DictReader(open(f))); print('paper-1 mesh table:', len(rows), 'rows')
        for r in rows[:12]: print('  ', r['geometry'], r['position'], r['lambda_nm'], r['Fp_h4'], r['Fp_h3'], r['Fp_h2p5'], r['change_h4_to_limit_pct'])
    f = os.path.join(OUT, 'summary', 'screening.csv')
    if os.path.exists(f): print('trimer screening rows:', len(list(csv.DictReader(open(f)))))
    log = os.path.join(OUT, 'logs', 'run_log.txt')
    if os.path.exists(log): print('last log line:', open(log, encoding='utf-8', errors='replace').read().strip().splitlines()[-1])


if __name__ == '__main__':
    main(sys.argv[1:])
