function info = tr_solve(G, h, lams, C, root)
%  TR_SOLVE - BEM (MNPBEM17, retarded) for one geometry at the wavelengths LAMS that are not yet on disk.
%  One result file per wavelength: <root>/results/h<h>/<key>/lam_<lambda>.csv  (written atomically -> safe to stop at any time).
%  Per wavelength and emitter position: for dipoles x, y, z, (x+y)/sqrt2: Purcell factor Fp, radiated power T (both / free dipole),
%  Re G, Im G (normalised), fractions of the radiated power in cones (+z NA 0.9 and 1.3, +-y and +-x 60 deg);
%  and, for plane-wave excitation at normal incidence (pol x and pol y), the local field E_loc / E_inc at the emitter.
info = struct('nsolved', 0, 'seconds', 0, 'faces', NaN);
odir = fullfile(root, 'results', sprintf('h%g', h), G.key);
if ~exist(odir, 'dir'), mkdir(odir); end
todo = [];
for l = lams(:)'
    if ~exist(fullfile(odir, sprintf('lam_%g.csv', l)), 'file'), todo(end + 1) = l; end %#ok<AGROW>
end
writegeom(G, h, fullfile(odir, 'geom.txt'));
lk = @(l) fullfile(odir, sprintf('lam_%g.lock', l));
todo = todo(arrayfun(@(l) ~tr_lock('busy', lk(l)), todo));          % wavelengths another worker is solving right now
if isempty(todo), return; end
W = tr_worker();
nf = tr_faces(G, h);  need = 1.7e-7 * (1.25 * nf) ^ 2;   % tr_faces is ~20 % below the real mesh                          % GB for the retarded BEM matrices (measured order)
if W.n > 1
    % Never start a solve that does not fit in free memory: several big solves at once make Windows swap to disk and
    % the run crawls for days. Big problems (> 25 % of the RAM) also run one at a time (heavy.lock); a worker that
    % cannot start simply leaves the job for later (tr_wait retries) and takes other work.
    [~, totm] = tr_freemem();
    if need > 0.25 * totm
        hl = fullfile(root, 'logs', 'heavy.lock');
        if ~tr_lock('acquire', hl), return; end
        relH = onCleanup(@() tr_lock('release', hl)); %#ok<NASGU>
    end
    t0w = tic;
    while tr_freemem() < 1.3 * need
        if toc(t0w) > 600, return; end
        pause(30);
    end
end
op = bemoptions('sim', 'ret', 'interp', 'curv', 'pinfty', trisphere(1444, 2));
gold = epstable(C.gold);
parts = {};
for i = 1:numel(G.caps)
    c = G.caps(i);
    r = tr_rodmesh(c.D, c.L, h, op);  r = rot(r, 90, [0, 1, 0]);                     % axis z -> x
    ang = atan2d(c.u(2), c.u(1));
    if abs(ang) > 1e-9
        r1 = rot(r, ang, [0, 0, 1]);
        if abs(principal(r1) * c.u(:)) < 0.999, r1 = rot(r, -ang, [0, 0, 1]); end     % MNPBEM sign convention
        if abs(principal(r1) * c.u(:)) < 0.999, error('tr_solve: could not orient rod %d', i); end
        r = r1;
    end
    parts{end + 1} = shift(r, c.c); %#ok<AGROW>
end
nr = numel(parts);  cl = num2cell(1:nr);
p = comparticle({epsconst(C.n ^ 2), gold}, parts, repmat([2, 1], nr, 1), cl{:}, op);
info.faces = p.n;
ipos = find(G.posok);  pos = C.pos(ipos, :);  np = numel(ipos);
pt = compoint(p, pos, op);
if pt.n ~= np, error('tr_solve: compoint lost points (%d of %d)', pt.n, np); end
dirs = C.dirs;  nd = size(dirs, 1);
dip = dipole(pt, dirs, op);
exc = planewave([1 0 0; 0 1 0], [0 0 1; 0 0 1], op);
bem = bemsolver(p, op);
gr = compgreenret(pt, p, op);
pinf = trisphere(1444, 2);
cones = {'zNA09', [0 0 1], asin(0.9 / C.n); 'zNA13', [0 0 1], asin(1.3 / C.n); 'py60', [0 1 0], pi / 3; 'my60', [0 -1 0], pi / 3; ...
         'px60', [1 0 0], pi / 3; 'mx60', [-1 0 0], pi / 3};
nc = size(cones, 1);
hdr = 'lambda_nm,faces,seconds,ext_x,ext_y';
for ip = 1:size(C.pos, 1)
    for k = 1:nd
        s = [C.dlab{k} '_' C.plab{ip}];
        hdr = [hdr, sprintf(',Fp_%s,T_%s,ReG_%s,ImG_%s', s, s, s, s)]; %#ok<AGROW>
        for cc = 1:nc, hdr = [hdr, sprintf(',f_%s_%s', cones{cc, 1}, s)]; end %#ok<AGROW>
    end
    hdr = [hdr, sprintf(',Kxx_%s,Kyx_%s,Kyy_%s,Kxy_%s', C.plab{ip}, C.plab{ip}, C.plab{ip}, C.plab{ip})]; %#ok<AGROW>
end
for l = todo
    if exist(fullfile(odir, sprintf('lam_%g.csv', l)), 'file') || ~tr_lock('acquire', lk(l)), continue; end
    if exist(fullfile(odir, sprintf('lam_%g.csv', l)), 'file'), tr_lock('release', lk(l)); continue; end
    try
    t0 = tic;
    fidn = fopen(fullfile(root, 'logs', sprintf('NOW_w%d.txt', W.id)), 'w');
    fprintf(fidn, 'worker %d: solving %s, mesh %g nm, lambda %g nm, %d elements (~%.0f GB) since %s, expected ~%.0f min\n', W.id, G.key, h, l, nf, need, ...
        datestr(now, 'yyyy-mm-dd HH:MM'), tr_timing(root, 'predict', nf) / 60);  fclose(fidn);
    sig = bem \ dip(p, l);
    [tot, rad] = decayrate(dip, sig);
    e = field(gr, sig);  e = e.e;                                  % [npt, 3, npos, ndip]
    k0 = 2 * pi / l;  gam = 4 / 3 * k0 ^ 3;
    f = farfield(dip.spec, sig) + farfield(dip, dip.spec, l);
    [~, dsca] = scattering(f);  w = bsxfun(@times, dsca.dsca, pinf.area(:));
    w = reshape(w, size(w, 1), np, nd);  ptot = reshape(sum(w, 1), np, nd);
    sx = bem \ exc(p, l);  ext = exc.ext(sx);
    Kl = NaN(np, 4);                                               % |E_loc . x|^2 (pol x), |E.y|^2 (pol x), |E.y|^2 (pol y), |E.x|^2 (pol y)
    try
        ein = exc.field(pt, l);  ein = ein.e;  es = field(gr, sx);  es = es.e;  et = es + ein;    % [npt, 3, npol]
        e0 = 1;                                                    % incident amplitude in the host
        Kl = [abs(et(:, 1, 1)) .^ 2, abs(et(:, 2, 1)) .^ 2, abs(et(:, 2, 2)) .^ 2, abs(et(:, 1, 2)) .^ 2] / e0 ^ 2;
    catch err
        warning('tr_solve: local field not computed (%s)', err.message);
    end
    row = NaN(1, 5 + size(C.pos, 1) * (nd * (4 + nc) + 4));
    row(1:5) = [l, p.n, NaN, ext(1), ext(2)];
    col = 6;
    for ip = 1:size(C.pos, 1)
        j = find(ipos == ip);
        for k = 1:nd
            if ~isempty(j)
                Gv = (squeeze(e(j, :, j, k)) * dirs(k, :)') / (0.5 * C.n * gam);
                v = [tot(j, k), rad(j, k), real(Gv), imag(Gv)];
                for cc = 1:nc
                    in = pinf.nvec * cones{cc, 2}(:) >= cos(cones{cc, 3}) - 1e-9;
                    v = [v, sum(w(in, j, k)) / ptot(j, k)]; %#ok<AGROW>
                end
                row(col:col + 3 + nc) = v;
            end
            col = col + 4 + nc;
        end
        if ~isempty(j), row(col:col + 3) = Kl(j, :); end
        col = col + 4;
    end
    row(3) = toc(t0);
    fn = fullfile(odir, sprintf('lam_%g.csv', l));  tmp = [fn '.tmp'];
    fid = fopen(tmp, 'w');
    fprintf(fid, '# %s | h=%g faces=%d mirrored=%d n=%.3f D=%g gold=%s\n', G.label, h, p.n, G.mirrored, C.n, C.D, C.gold);
    fprintf(fid, '%s\n', hdr);
    fprintf(fid, [repmat('%.8g,', 1, numel(row) - 1), '%.8g\n'], row);
    fclose(fid);
    movefile(tmp, fn, 'f');
    tr_lock('release', lk(l));
    catch err
        tr_lock('release', lk(l));  rethrow(err);
    end
    info.nsolved = info.nsolved + 1;  info.seconds = info.seconds + row(3);
    tr_log(root, sprintf('  solved %-60s h=%g lambda=%g faces=%d  %.0f s', G.key, h, l, p.n, row(3)));
    tr_timing(root, 'add', tr_faces(G, h), row(3));
end
end

function a = principal(r)
v = bsxfun(@minus, r.verts, mean(r.verts, 1));
[~, i] = max(sum(v .^ 2, 2));  a = v(i, :) / norm(v(i, :));
end

function writegeom(G, h, fn)
if exist(fn, 'file'), return; end
fid = fopen(fn, 'w');
fprintf(fid, 'label: %s\nfamily: %s\nR: %g\nL: %g\nL3: %g\na: %g\nb: %g\nmirrored: %d\nh: %g\nmin_rod_gap_nm: %.2f\n', ...
    G.label, G.fam, G.R, G.L, G.L3, G.a, G.b, G.mirrored, h, G.dsurf);
for i = 1:numel(G.caps)
    c = G.caps(i);
    fprintf(fid, 'rod%d: centre %.3f %.3f %.3f  axis %.5f %.5f %.5f  L %.2f  D %.2f\n', i, c.c, c.u, c.L, c.D);
end
fclose(fid);
end
