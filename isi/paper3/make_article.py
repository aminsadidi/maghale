"""Build isi/paper3/main.tex from main.tmpl.tex and isi/results/article.json, then compile main.pdf.
Every number in the text comes from article.json (python isi/analysis/article.py); placeholders are <<name>>.
Sentences whose data are still missing are replaced by a red [TBD] note, never by invented numbers.
usage: python isi/analysis/article.py && python isi/paper3/make_article.py"""
import os, re, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..', 'results')
A = json.load(open(os.path.join(RES, 'article.json')))
S = A['single']; Dm = A['dimer']; s = lambda h: S[str(h)]; d = lambda g: Dm[str(g)]


def f(x, n=0):
    return f'{x:.{n}f}'


def sig(x):
    return f'{x:.2g}' if x < 1 else (f'{x:.1f}' if x < 10 else f'{x:.0f}')


V = {}
Ls = A['L_single']; V['Ls'] = str(Ls); V['peakS'] = f(A['single_peak_nm'])
V['sres'] = ('resonant at \\SI{1550}{nm}' if Ls == 318 else 'with its resonance near \\SI{1400}{nm}')
for h in (4, 10, 20, 40):
    V[f'ts{h}'] = sig(s(h)['tau_ps']); V[f'Fs{h}'] = f(s(h)['Fp']); V[f'es{h}'] = f(100 * s(h)['eta'])
V['ratio40'] = f(1500 / s(40)['tau_ps']); V['hG10'] = f(0.6582119569 / 1.5 * s(10)['Fp'])
V['ty10'] = sig(A['single_y']['10']['tau_ps']); V['Fy4'] = f(A['single_y']['4']['Fp']); V['ey4'] = f(100 * A['single_y']['4']['eta'], 1)
lam = A['single_lam']; V['t1450'] = sig(lam['1450']['10']['tau_ps']); V['t1650'] = sig(lam['1650']['10']['tau_ps'])
Lg = A['lengths']; ks = sorted(Lg, key=float)
V['lenlist'] = ', '.join(f"{k}" for k in ks); V['lentau'] = ', '.join(sig(Lg[k]['tau10']) for k in ks)
V['lenpk'] = ', '.join(f(Lg[k]['peak']) for k in ks)
best = min(ks, key=lambda k: Lg[k]['tau10']); V['lenbest'] = best; V['lenbesttau'] = sig(Lg[best]['tau10'])
an = A['angle']
if '10x' in an:
    V['a10x0'] = sig(an['10x']['t0']); V['a10x45'] = sig(an['10x']['t45']); V['a10x90'] = sig(an['10x']['t90'])
    V['a10y0'] = sig(an['10y']['t0']); V['a10ymin'] = sig(min(an['10y'][p] for p in ('t60', 't75', 't90')))
    V['a10ysm'] = sig(an['10y']['smid'])
for g in (10, 20, 40, 60, 80):
    V[f'td{g}'] = sig(d(g)['tau_ps']); V[f'Fd{g}'] = f(d(g)['Fp']); V[f'pk{g}'] = f(d(g)['peak']); V[f'Ld{g}'] = str(d(g)['L'])
    V[f'tz{g}'] = sig(d(g)['z']['tau_ps']); V[f'tz{g}ns'] = f(d(g)['z']['tau_ps'] / 1000, 1)
    V[f'ed{g}'] = f(100 * d(g)['eta'])
V['ed_min'] = f(100 * min(d(g)['eta'] for g in (10, 20, 30, 40, 60, 80))); V['ed_max'] = f(100 * max(d(g)['eta'] for g in (10, 20, 30, 40, 60, 80)))
V['Rsc_d'] = f(max(d(g)['Rsc'] for g in (10, 20, 30, 40, 60, 80)), 2); V['Rsc_s'] = f(A['single_Rsc_max'], 3)
V['kap_min'] = f(min(d(g)['kappa_meV'] for g in (10, 20, 30, 40, 60, 80))); V['kap_max'] = f(max(d(g)['kappa_meV'] for g in (10, 20, 30, 40, 60, 80)))
V['dl10'] = f(d(10)['hdelta_ueV'] / 1000, 1); V['dl10nm'] = f(abs(d(10)['hdelta_ueV']) * 1e-6 * 1550 ** 2 / 1239.84)
V['K2s_lo'] = f(min(s(h)['K2'] for h in (4, 10, 20, 40))); V['K2s_hi'] = f(max(s(h)['K2'] for h in (4, 10, 20, 40)))
V['K2d_lo'] = f(min(d(g)['K2'] for g in (10, 20, 40, 80))); V['K2d_hi'] = f(max(d(g)['K2'] for g in (10, 20, 40, 80)))
br = [s(h)['bright'] for h in (4, 10, 20, 40)] + [d(g)['bright'] for g in (10, 20, 40, 80)]
V['br_lo'] = f(100 * min(br)); V['br_hi'] = f(100 * max(br))
pos = A['dimer_pos']; V['pgap'] = str(A['dimer_pos_gap']); V['pxc'] = sig(pos['x']['-0.0'] if '-0.0' in pos['x'] else pos['x']['0.0'])
V['pzc'] = sig(pos['z']['-0.0'] if '-0.0' in pos['z'] else pos['z']['0.0'])
ps, pd = A['pulse_single'], A['pulse_dimer']
V['pg_s200'] = f(ps[1]['g20'], 3); V['pg_d20'] = f(pd[0]['g20'], 3); V['pg_d200'] = f(pd[1]['g20'], 2); V['pg_d1600'] = f(pd[2]['g20'], 2)
V['ratio0'] = f(A['adiab_ratio0'], 1)
# O band
if 'o_band' in A:
    o = A['o_band']
    V['oband'] = (f"A rod of \\SI{{255}}{{nm}} places the resonance at \\SI{{{f(A['o_band_peak'])}}}{{nm}}, in the telecom O band. For an emitter at "
                  f"\\SI{{1320}}{{nm}} on its axis, $\\tab$ is \\SI{{{sig(o['40']['tau_ps'])}}}{{ps}} at $h=\\SI{{40}}{{nm}}$, \\SI{{{sig(o['10']['tau_ps'])}}}{{ps}} at "
                  f"\\SI{{10}}{{nm}} and \\SI{{{sig(o['4']['tau_ps'])}}}{{ps}} at \\SI{{4}}{{nm}}, with radiative efficiencies of {f(100 * o['10']['eta'])}\\% at "
                  f"\\SI{{10}}{{nm}}, so that the same antenna concept applies to both telecom windows.")
else:
    V['oband'] = '\\TBD{O-band rod (L = 255 nm): results pending.}'
# mesh table
mesh = A.get('mesh', [])
if mesh:
    rows = []
    for r in mesh:
        F = {float(k): v for k, v in r['F'].items()}
        cells = ' & '.join(f(F[h]) if h in F else '--' for h in (4.0, 3.0, 2.5))
        rows.append(f"{r['case']} & {r['pos']} & {r['lam']} & {cells} & {f(r['limit'])} & {f(r['err4'], 1)} \\\\")
    V['meshtable'] = ('\\begin{table}[t]\\centering\\caption{Convergence of the Purcell factor with the boundary-element size near the tip. '
                      'The limit is a Richardson extrapolation in $h_{\\mathrm{el}}^2$; the last column gives the deviation of the \\SI{4}{nm} values used in the figures.}'
                      '\\label{tab:mesh}\\small\\begin{tabular}{lllrrrrr}\\toprule structure & position & $\\lambda$ (nm) & \\SI{4}{nm} & '
                      '\\SI{3}{nm} & \\SI{2.5}{nm} & limit & dev. (\\%) \\\\ \\midrule ' + ' '.join(rows) + ' \\bottomrule\\end{tabular}\\end{table}')
    res = [r for r in mesh if 'L=275' not in r['case']]
    e6 = [abs(r['err4']) for r in res if r['case'].startswith('single') and r['pos'] != 'h4']
    e4 = [abs(r['err4']) for r in res if r['case'].startswith('single') and r['pos'] == 'h4']
    ed = [abs(r['err4']) for r in res if r['case'].startswith('dimer')]
    e275 = [abs(r['err4']) for r in mesh if 'L=275' in r['case']]
    V['meshtext'] = (f"For the resonant single rods the \\SI{{4}}{{nm}} results used in the figures differ from the extrapolated limit by less "
                     f"than {f(max(e6), 1)}\\% for $h\\ge\\SI{{6}}{{nm}}$ and by {f(min(e4))}--{f(max(e4))}\\% at $h=\\SI{{4}}{{nm}}$; for the dimers "
                     f"the deviation is {f(min(ed), 1)}--{f(max(ed), 1)}\\% (Table~\\ref{{tab:mesh}}). Off resonance the error is larger "
                     f"({f(min(e275))}--{f(max(e275))}\\% for the \\SI{{275}}{{nm}} rod at \\SI{{1550}}{{nm}}), because the emission wavelength then lies "
                     f"on the steep flank of a resonance that shifts slightly with the mesh. Calculations repeated on two independent MATLAB "
                     f"installations give identical Purcell factors for the same mesh.")
else:
    V['meshtable'] = ''; V['meshtext'] = '\\TBD{single-rod and dimer mesh convergence near the tip (meshes 4, 3, 2.5 nm): supervisor\'s PC, in progress.}'
pending = [k for k, v in A['source'].items() if 'fallback' in str(v)]
V['pending'] = ('' if not pending else '\\TBD{Some figures still use fallback data: ' + ', '.join(pending) + '. They will be replaced automatically.}')

t = open(os.path.join(HERE, 'main.tmpl.tex'), encoding='utf-8').read()
miss = sorted(set(re.findall(r'<<(\w+)>>', t)) - set(V))
for k in miss: V[k] = '\\TBD{' + k + '}'
out = re.sub(r'<<(\w+)>>', lambda m: V[m.group(1)], t)
open(os.path.join(HERE, 'main.tex'), 'w', encoding='utf-8').write(out)
for _ in range(2):
    subprocess.run(['pdflatex', '-interaction=nonstopmode', 'main.tex'], cwd=HERE, capture_output=True)
log = open(os.path.join(HERE, 'main.log'), errors='replace').read()
errs = [l for l in log.splitlines() if l.startswith('!')]
print('missing placeholders:', miss or 'none'); print('LaTeX errors:', errs or 'none'); print('sources:', A['source'])
