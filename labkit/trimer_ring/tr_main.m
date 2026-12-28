function tr_main(mode, wid, nw)
%  TR_MAIN - "ring trimer" BEM campaign for the supervisor's PC (MATLAB R2018b or newer + MNPBEM17, bundled in this folder).
%  Run with RUN_TRIMER.bat, or in MATLAB:  cd <this folder>; tr_main      (tr_main('quick') or tr_main('ci') for shorter runs)
%
%  Stages (each skips everything already on disk, so a stopped run simply continues where it was):
%    0  smoke test (small rod), timing of this computer, first time estimate
%    T  dimer arm length L tuned for each band (1320, 1550 nm) and each radius R: maximise Fp(x dipole, centre) at the band
%    A  screening at both bands, mesh C.hscreen: RING (phi), SHIFT (xoff, sgap), TIP (R3 tip further out), DUAL, DOLMEN (reference)
%    B  adaptive refinement: phi and xoff halfway between the best value and its neighbours; then the arm length of the
%       three best trimers per band is re-tuned with R3 present (L +-10, +-20 nm)
%    C  full spectra (C.lamspec, mesh C.hfine) of the best geometries; how many is set by the remaining time budget
%    D  mesh check (C.hcheck) of the best geometry per band
%    S  summary tables, figures and the results zip
%  Every geometry is identified by its rods only (canonical key, mirror images merged): the same rods are never solved twice,
%  whatever family or stage asks for them; a wavelength already on disk is never recomputed.
if nargin < 1, mode = 'full'; end
if nargin < 3, wid = 1; nw = 1; end
W = tr_worker(wid, nw);
root = fileparts(mfilename('fullpath'));
addpath(root);
mnp = fullfile(root, 'MNPBEM17');
if exist(mnp, 'dir'), addpath(genpath(mnp)); end
if ~exist('bemoptions', 'file'), error('MNPBEM17 not found: put it in %s or on the MATLAB path', mnp); end
C = tr_config(mode);
if strcmp(mode, 'all'), C = tr_config('full'); end
nth = max(1, floor(2 * feature('numcores') / nw));  maxNumCompThreads(nth);   % share the logical processors between the workers
tr_log(root, sprintf('===== ring-trimer campaign, mode %s, worker %d of %d (%d threads), MATLAB %s, %d cores, %.0f GB free =====', mode, wid, nw, nth, version, feature('numcores'), tr_freemem()));
T0 = tic;
if any(strcmp(mode, {'entangle', 'entci'})), entangle(root, mode, W, T0); return; end   % entanglement follow-up (Dec 2026)

% ---------------- stage 0: smoke test
Cs = C;  Cs.D = 30;  Cs.pos = [0 0 0];  Cs.plab = {'c'};
G0 = tr_geom('dimer', 20, 120, 0, 0, 0, Cs);
tr_wait(G0, 10, 1550, Cs, root);
m = tr_metrics(resfile(root, 10, G0, 1550), Cs);
tr_log(root, sprintf('smoke test OK: small dimer Fp = %.1f, eta = %.2f, |K|^2 = %.1f, %.0f s', m.Fp_x, m.eta_x, m.K2x, m.seconds));
if ~(m.Fp_x > 1 && m.eta_x > 0 && m.eta_x <= 1.05), error('smoke test: unphysical result, stop'); end
if strcmp(mode, 'test'), tr_log(root, 'test finished: MATLAB, MNPBEM and this code work on this PC'); return; end

% ---------------- paper 1 (single rod + dimer) fine-mesh checks: modes 'paper1' and 'all'
if any(strcmp(mode, {'paper1', 'all', 'ci'}))
    try
        tr_paper1(root, C);
    catch err                                          % never let the checks block the trimer campaign
        tr_log(root, sprintf('paper-1 checks stopped with an error (%s); continuing', err.message));
        fid = fopen(fullfile(root, 'logs', 'paper1_error.txt'), 'w');  fprintf(fid, '%s', getReport(err, 'extended', 'hyperlinks', 'off'));  fclose(fid);
    end
    if strcmp(mode, 'paper1')
        if W.id == 1, packit(root); end
        return
    end
end

% ---------------- stage T: tuning of the dimer arm length per band and radius
Lt = containers.Map();
for b = C.bands                                         % first pass: every worker grabs free tuning points (no waiting)
    for R = C.R
        for dL = C.Ltune, tr_solve(tr_geom('dimer', R, guessL(b, 2 * R) + dL, 0, 0, 0, C), C.hscreen, b, C, root); end
    end
end
for b = C.bands
    for R = C.R
        L0 = guessL(b, 2 * R);  Ls = L0 + C.Ltune;
        for it = 1:3                                               % extend the scan if the maximum is at an edge
            F = zeros(size(Ls));
            for k = 1:numel(Ls)
                G = tr_geom('dimer', R, Ls(k), 0, 0, 0, C);
                tr_wait(G, C.hscreen, b, C, root);
                mm = tr_metrics(resfile(root, C.hscreen, G, b), C);  F(k) = mm.Fp_x;
            end
            [~, i] = max(F);
            if i == 1 && it < 3, Ls = [Ls(1) - 20, Ls]; continue; end %#ok<AGROW>
            if i == numel(Ls) && it < 3, Ls = [Ls, Ls(end) + 20]; continue; end %#ok<AGROW>
            break
        end
        [Ls, o] = sort(Ls);  F = F(o);  [~, i] = max(F);
        if i > 1 && i < numel(Ls)                                  % parabola through the three best points
            pp = polyfit(Ls(i - 1:i + 1), F(i - 1:i + 1), 2);  Lb = -pp(2) / (2 * pp(1));
            if ~(Lb > Ls(i - 1) && Lb < Ls(i + 1)), Lb = Ls(i); end
        else
            Lb = Ls(i);
        end
        Lb = round(Lb);  Lt(tkey(b, R)) = Lb;
        tr_log(root, sprintf('tuning: band %d nm, R = %g (gap %g): best arm length L = %d nm (Fp = %.0f)', b, R, 2 * R, Lb, max(F)));
    end
end

% ---------------- stage A: screening (both bands, mesh hscreen)
plan = {};
for b = C.bands
    ob = C.bands(C.bands ~= b);  if isempty(ob), ob = b; end
    for R = C.R
        L = Lt(tkey(b, R));
        for phi = C.phi, plan{end + 1} = {tr_geom('ring', R, L, L, phi, 0, C), b}; end %#ok<AGROW>
        for sg = C.sgap, for x = C.xoff, plan{end + 1} = {tr_geom('shift', R, L, L, x, sg, C), b}; end, end %#ok<AGROW>
        for rt = C.rtip, plan{end + 1} = {tr_geom('ring', R, L, L, 90, rt, C), b}; end %#ok<AGROW>
        if isKey(Lt, tkey(ob(1), R)) && ob(1) ~= b
            L3 = Lt(tkey(ob(1), R)) + 20;                          % R3 resonant near the other band (single rod ~ dimer arm + 20 nm)
            plan{end + 1} = {tr_geom('ring', R, L, L3, 90, 0, C), b}; %#ok<AGROW>
            plan{end + 1} = {tr_geom('ring', R, L, L3, 90, 0, C), ob(1)}; %#ok<AGROW>
        end
        plan{end + 1} = {tr_geom('dolmen', R, L, L + 20, 160, 0, C), b}; %#ok<AGROW>
        plan{end + 1} = {tr_geom('dimer', R, L, 0, 0, 0, C), b}; %#ok<AGROW>
    end
end
plan = runplan(plan, C.hscreen, C, root, T0, 'A');

% ---------------- stage B: refinement around the best phi and xoff
if C.refine
    add = {};
    for b = C.bands
        for R = C.R
            L = Lt(tkey(b, R));
            [ph, sc] = famscores(plan, 'ring', R, b, C, root, 0);
            if numel(ph) >= 2
                [~, i] = max(sc);  nb = ph(max(i - 1, 1):min(i + 1, numel(ph)));
                for v = unique((nb(1:end - 1) + nb(2:end)) / 2), add{end + 1} = {tr_geom('ring', R, L, L, v, 0, C), b}; end %#ok<AGROW>
            end
            for sg = C.sgap
                [xs, sc] = famscores(plan, 'shift', R, b, C, root, sg);
                if numel(xs) >= 2
                    [~, i] = max(sc);  nb = xs(max(i - 1, 1):min(i + 1, numel(xs)));
                    for v = unique((nb(1:end - 1) + nb(2:end)) / 2), add{end + 1} = {tr_geom('shift', R, L, L, v, sg, C), b}; end %#ok<AGROW>
                end
            end
        end
    end
    add = runplan(add, C.hscreen, C, root, T0, 'B');
    plan = [plan, add];
    % re-tune the arm length with R3 present: R3 shifts the resonance, so the best trimers get L (and L3 = L) +-10, +-20 nm
    [best, ~] = ranking(plan, C, root);  add = {};
    for b = C.bands
        ib = find(cellfun(@(x) x{2} == b && ~strcmp(x{1}.fam, 'dolmen'), best));
        for k = ib(1:min(3, numel(ib)))
            G = best{k}{1};
            for dL = [-20 -10 10 20]
                L3 = G.L3 + dL * (G.L3 == G.L);
                Gn = tr_geom(G.fam, G.R, G.L + dL, L3, G.a, G.b, C);
                add{end + 1} = {Gn, b}; %#ok<AGROW>
            end
        end
    end
    add = runplan(add, C.hscreen, C, root, T0, 'B2');
    plan = [plan, add];
end

% ---------------- stage C: full spectra of the best geometries (as many as the time budget allows)
[best, bs] = ranking(plan, C, root);
left = C.budget_h * 3600 - toc(T0);
K = 0;  need = 0;
for k = 1:min(C.topK, numel(best))
    t = numel(C.lamspec) * tr_timing(root, 'predict', tr_faces(best{k}{1}, C.hfine));
    if need + t > 0.85 * left && k > 1, break; end
    need = need + t;  K = k;
end
tr_log(root, sprintf('stage C: spectra of the best %d geometries (predicted %.1f h, %.1f h of the budget left)', K, need / 3600, left / 3600));
for k = 1:K
    tr_log(root, sprintf('  #%d %s  (band %d, score %.3f)', k, best{k}{1}.label, best{k}{2}, bs(k)));
    tr_solve(best{k}{1}, C.hfine, C.lamspec, C, root);  status(root, T0, sprintf('C %d/%d', k, K), NaN);
end
for k = 1:K, tr_wait(best{k}{1}, C.hfine, C.lamspec, C, root); end

% ---------------- stage D: mesh check of the best geometry per band
for b = C.bands
    i = find(cellfun(@(x) x{2} == b, best), 1);
    if ~isempty(i)
        tr_wait(best{i}{1}, C.hcheck, b, C, root);  tr_wait(best{i}{1}, C.hfine, b, C, root);
    end
end

% ---------------- summary
if W.id > 1, tr_log(root, 'worker done (worker 1 writes the summary)'); return; end
tr_summary(root, C, plan, Lt);
tr_log(root, sprintf('===== finished in %.1f h =====', toc(T0) / 3600));
packit(root);
end

function packit(root)
zipname = fullfile(root, sprintf('results_trimer_%s.zip', datestr(now, 'yyyymmdd_HHMM')));
d = {'results', 'summary', 'logs'};  d = d(cellfun(@(x) exist(fullfile(root, x), 'dir') == 7, d));
zip(zipname, d, root);
tr_log(root, ['results packed: ' zipname]);
end

% =====================================================================================================================
function L = guessL(b, g)
%  first guess of the dimer arm length that puts the bonding mode at band b (from the GitHub BEM runs, mesh 4-5 nm)
if b >= 1450, L = 272 + 0.45 * (g - 40) * (g < 40) + 0.2 * (g - 40) * (g >= 40);
else,         L = 220 + 0.5 * (g - 40) * (g < 40) + 0.2 * (g - 40) * (g >= 40);
end
L = round(L);
end

function k = tkey(b, R)
k = sprintf('%d_%g', b, R);
end

function f = resfile(root, h, G, l)
f = fullfile(root, 'results', sprintf('h%g', h), G.key, sprintf('lam_%g.csv', l));
end

function plan = runplan(plan, h, C, root, T0, stage)
%  drop invalid geometries, merge duplicates (same canonical key and band), then solve in order of increasing cost
ok = true(size(plan));  keys = cell(size(plan));
for i = 1:numel(plan)
    G = plan{i}{1};  keys{i} = sprintf('%s@%d', G.key, plan{i}{2});
    if ~G.ok, ok(i) = false; tr_log(root, sprintf('skip (%s): %s', G.why, G.label)); end
end
[~, iu] = unique(keys, 'stable');  dup = true(size(plan));  dup(iu) = false;
nd = sum(dup & ok);  plan = plan(ok & ~dup);
cost = cellfun(@(x) tr_timing(root, 'predict', tr_faces(x{1}, h)), plan);
[~, o] = sort(cost);  plan = plan(o);  cost = cost(o);
tr_log(root, sprintf('stage %s: %d geometries (%d duplicates merged), predicted %.1f h', stage, numel(plan), nd, sum(cost) / 3600));
for i = 1:numel(plan)
    tr_solve(plan{i}{1}, h, plan{i}{2}, C, root);
    status(root, T0, sprintf('%s %d/%d', stage, i, numel(plan)), sum(cost(i + 1:end)));
end
for i = 1:numel(plan), tr_wait(plan{i}{1}, h, plan{i}{2}, C, root); end      % barrier: every worker sees the whole stage
end

function [vals, sc] = famscores(plan, fam, R, b, C, root, rt)
vals = [];  sc = [];
for i = 1:numel(plan)
    G = plan{i}{1};
    if strcmp(G.fam, fam) && G.R == R && plan{i}{2} == b && G.b == rt && G.L3 == G.L
        f = resfile(root, C.hscreen, G, b);
        if exist(f, 'file'), m = tr_metrics(f, C); vals(end + 1) = G.a; sc(end + 1) = m.score_best; end %#ok<AGROW>
    end
end
[vals, o] = sort(vals);  sc = sc(o);
end

function [best, bs] = ranking(plan, C, root)
s = -inf(size(plan));
for i = 1:numel(plan)
    f = resfile(root, C.hscreen, plan{i}{1}, plan{i}{2});
    if exist(f, 'file') && ~strcmp(plan{i}{1}.fam, 'dimer'), m = tr_metrics(f, C); s(i) = m.score_best; end
end
[bs, o] = sort(s, 'descend');  best = plan(o);  keep = isfinite(bs);  best = best(keep);  bs = bs(keep);
% keep the best of each band alternately so both bands get spectra
if numel(C.bands) > 1
    b1 = find(cellfun(@(x) x{2} == C.bands(1), best));  b2 = find(cellfun(@(x) x{2} == C.bands(2), best));
    o = reshape([b1(1:min(end, numel(b2))); b2(1:min(end, numel(b1)))], 1, []);
    o = [o, setdiff(1:numel(best), o, 'stable')];  best = best(o);  bs = bs(o);
end
end

function status(root, T0, where, rest)
el = toc(T0);
if isnan(rest), s = sprintf('%s | elapsed %.1f h', where, el / 3600);
else, s = sprintf('%s | elapsed %.1f h | this stage still about %.1f h (estimate from the measured speed of this PC)', where, el / 3600, rest / 3600); end
W = tr_worker();  fid = fopen(fullfile(root, 'logs', sprintf('STATUS_w%d.txt', W.id)), 'w');  fprintf(fid, '%s\n', s);  fclose(fid);
fprintf('>>> %s\n', s);
end

% =====================================================================================================================
function entangle(root, mode, W, T0)
%  ENTANGLE - follow-up run for the entanglement study (XX-X cascade pairs, December 2026). Its own folder <root>/entangle
%  (results, logs), so it never mixes with the trimer campaign. Emitter positions: a cross of 26 points around the best
%  spot (x = 0, y = 5 nm): along y (0..12 nm), and along x and z at y = 5 nm (+-1.5 .. +-6 nm); all come from one BEM solve.
%    E1  mesh 5 nm: best trimers + reference dimers at the band and the biexciton line (band + 2 nm); arm length L +-8 nm
%    E2  mesh 5 nm: coarse spectra 1150..1750 nm (step 50) of the two best trimers per band
%    E3  mesh 4 nm: the two best trimers per band at the band (mesh check of the small polarization-dependent Lamb shift)
%  At the end worker 1 writes results_entangle_<date>.zip here and on the Desktop.
eroot = fullfile(root, 'entangle');
for d = {'logs', 'results'}, if ~exist(fullfile(eroot, d{1}), 'dir'), mkdir(fullfile(eroot, d{1})); end, end
tf = fullfile(root, 'logs', 'timing.csv');  te = fullfile(eroot, 'logs', 'timing.csv');
if exist(tf, 'file') && ~exist(te, 'file'), copyfile(tf, te); end                % speed of this PC, for the estimates
C = tr_config('full');
ys = sort([0:1.5:12, 5]);  xs = [-6 -4.5 -3 -1.5 1.5 3 4.5 6];          % y line includes 5 nm, where the x and z lines cross
P = [zeros(numel(ys), 1), ys(:), zeros(numel(ys), 1); xs(:), 5 * ones(numel(xs), 1), zeros(numel(xs), 1); ...
     zeros(numel(xs), 1), 5 * ones(numel(xs), 1), xs(:)];
lab = @(v) strrep(strrep(sprintf('%g', v), '.', 'p'), '-', 'm');
C.pos = P;  C.plab = cell(1, size(P, 1));
for i = 1:size(P, 1), C.plab{i} = sprintf('x%sy%sz%s', lab(P(i, 1)), lab(P(i, 2)), lab(P(i, 3))); end
%            family  R    L   L3    phi   rtip  band
Gs = {{'ring', 20, 284, 284, 90, 0, 1550}, {'ring', 25, 288, 288, 90, 0, 1550}, {'ring', 25, 288, 253, 90, 0, 1550}, ...
      {'ring', 20, 284, 284, 86.25, 0, 1550}, {'ring', 20, 229, 229, 86.25, 0, 1320}, {'ring', 25, 233, 233, 90, 0, 1320}};
best = [1 2 5 6];                                  % the two best per band (E2, E3)
Ds = {{20, 284, 1550}, {25, 288, 1550}, {20, 229, 1320}, {25, 233, 1320}};
hs = 5;  hf = 4;  dxx = 2;  lspec = 1150:50:1750;
if strcmp(mode, 'entci')                           % GitHub test: coarse and tiny, same code path
    hs = 14;  hf = 12;  Gs = Gs([1 4]);  best = 1;  Ds = Ds(1);  lspec = [1450 1550 1650];          % all 25 positions, as on the PC
end
mk = @(g, dL) tr_geom(g{1}, g{2}, g{3} + dL, g{4}, g{5}, g{6}, C);
tr_log(eroot, sprintf('===== entanglement run, mode %s, worker %d of %d, %d emitter positions =====', mode, W.id, W.n, size(C.pos, 1)));
plan = {};
for i = 1:numel(Gs), g = Gs{i};  plan{end + 1} = {mk(g, 0), [g{7}, g{7} + dxx]}; end                %#ok<AGROW>
for i = 1:numel(Ds), d = Ds{i};  plan{end + 1} = {tr_geom('dimer', d{1}, d{2}, 0, 0, 0, C), [d{3}, d{3} + dxx]}; end %#ok<AGROW>
for i = 1:numel(Gs), g = Gs{i};  for dL = [-8 8], plan{end + 1} = {mk(g, dL), g{7}}; end, end    %#ok<AGROW>
runplan(plan, hs, C, eroot, T0, 'E1');
plan = {};
for i = best, plan{end + 1} = {mk(Gs{i}, 0), lspec}; end                                            %#ok<AGROW>
runplan(plan, hs, C, eroot, T0, 'E2');
plan = {};
for i = best, plan{end + 1} = {mk(Gs{i}, 0), Gs{i}{7}}; end                                         %#ok<AGROW>
runplan(plan, hf, C, eroot, T0, 'E3');
if W.id > 1, tr_log(eroot, 'worker done (worker 1 packs the results)'); return; end
z = sprintf('results_entangle_%s.zip', datestr(now, 'yyyymmdd_HHMM'));
zip(fullfile(root, z), {'results', 'logs'}, eroot);
try
    dt = fullfile(getenv('USERPROFILE'), 'Desktop');
    if exist(dt, 'dir'), copyfile(fullfile(root, z), fullfile(dt, z)); end
catch
end
tr_log(eroot, sprintf('===== entanglement run finished in %.1f h: %s (also on the Desktop) =====', toc(T0) / 3600, z));
end

