function tr_paper1(root, C)
%  TR_PAPER1 - checks for the first article (single rod + dimer) that need the 64 GB of this PC (fine meshes that the
%  GitHub runners cannot hold). The production spectra of the article run on GitHub; here: mesh convergence near the tip.
%    P1  single rods tuned to 1550 (L = 318) and 1320 (L = 255), and the L = 275 rod of the reports:
%        emitter on the axis at h = 4, 6, 10, 20 nm from the tip; meshes 4, 3, 2.5 nm; 7 wavelengths 1250-1700 nm
%    P2  dimers tuned to 1550 nm (gap 20: L = 259; gap 40: L = 272): gap centre and 5 nm off centre;
%        meshes 4 and 3 nm at 1450, 1550, 1650 nm (2.5 nm would need about 70 GB for a dimer; the GitHub symmetric-mesh
%        study already went to 2 nm for the dimer)
%  Output: summary/paper1_mesh.csv (+ figure): Fp, eta and the relative change to the finest mesh, with a Richardson
%  extrapolation (h^2) as the error estimate quoted in the article.
lamP1 = C.p1lam;  hm = C.p1mesh;
jobs = {};
for L = [318 255 275]
    Cp = C;  Cp.pos = [4 0 0; 6 0 0; 10 0 0; 20 0 0];  Cp.plab = {'h4', 'h6', 'h10', 'h20'};
    G = tr_geom('single', 0, L, 0, 0, 0, Cp);
    for h = hm, jobs{end + 1} = {G, h, lamP1, Cp}; end %#ok<AGROW>
end
for gl = [10 259; 20 272]'
    Cp = C;  Cp.pos = [0 0 0; 5 0 0];  Cp.plab = {'c', 'x5'};
    G = tr_geom('dimer', gl(1), gl(2), 0, 0, 0, Cp);
    jobs{end + 1} = {G, hm(1), C.p1lamd, Cp}; %#ok<AGROW>
    jobs{end + 1} = {G, hm(2), C.p1lamd, Cp}; %#ok<AGROW>
end
cost = cellfun(@(j) numel(j{3}) * tr_timing(root, 'predict', tr_faces(j{1}, j{2})), jobs);
[~, o] = sort(cost);  jobs = jobs(o);  cost = cost(o);
tr_log(root, sprintf('paper-1 mesh checks: %d jobs, predicted %.1f h (refined after the first solves)', numel(jobs), sum(cost) / 3600));
T0 = tic;
for i = 1:numel(jobs)
    j = jobs{i};
    tr_log(root, sprintf('P %d/%d: %s, mesh %g nm', i, numel(jobs), j{1}.label, j{2}));
    try
        tr_solve(j{1}, j{2}, j{3}, j{4}, root);
    catch err                                            % e.g. out of memory at the finest mesh: report and go on
        tr_log(root, sprintf('  FAILED (%s) - continuing with the next job', err.message));
    end
    rest = sum(arrayfun(@(k) numel(jobs{k}{3}) * tr_timing(root, 'predict', tr_faces(jobs{k}{1}, jobs{k}{2})), i + 1:numel(jobs)));
    Wk = tr_worker();  fid = fopen(fullfile(root, 'logs', sprintf('STATUS_w%d.txt', Wk.id)), 'w');
    fprintf(fid, 'paper-1 checks %d/%d | elapsed %.1f h | still about %.1f h\n', i, numel(jobs), toc(T0) / 3600, rest / 3600);  fclose(fid);
end
for i = 1:numel(jobs)                                   % barrier: wait for the jobs other workers are solving
    try, tr_wait(jobs{i}{1}, jobs{i}{2}, jobs{i}{3}, jobs{i}{4}, root); catch, end
end
Wk = tr_worker();  if Wk.id > 1, return; end
% ---- summary: Fp vs mesh, relative change, Richardson estimate
sd = fullfile(root, 'summary');  if ~exist(sd, 'dir'), mkdir(sd); end
fid = fopen(fullfile(sd, 'paper1_mesh.csv'), 'w');
fprintf(fid, 'geometry,position,lambda_nm,Fp_h4,Fp_h3,Fp_h2p5,Fp_richardson,change_h4_to_limit_pct,eta_h4,eta_h2p5\n');
done = {};
for i = 1:numel(jobs)
    G = jobs{i}{1};  Cp = jobs{i}{4};
    if any(strcmp(done, G.key)), continue; end
    done{end + 1} = G.key; %#ok<AGROW>
    for ip = 1:numel(Cp.plab)
        lams = [];
        for k = 1:numel(jobs), if strcmp(jobs{k}{1}.key, G.key), lams = union(lams, jobs{k}{3}); end, end
        for l = lams
            F = NaN(1, 3);  E = NaN(1, 3);  hs = hm;
            for q = 1:3
                f = fullfile(root, 'results', sprintf('h%g', hs(q)), G.key, sprintf('lam_%g.csv', l));
                if exist(f, 'file'), m = tr_metrics(f, Cp, Cp.plab{ip}); F(q) = m.Fp_x; E(q) = m.eta_x; end
            end
            ok = ~isnan(F);  Fr = NaN;
            if sum(ok) >= 2, pp = polyfit(hs(ok) .^ 2, F(ok), 1); Fr = pp(2); end
            fprintf(fid, '"%s",%s,%g,%.5g,%.5g,%.5g,%.5g,%.2f,%.4f,%.4f\n', G.label, Cp.plab{ip}, l, F, Fr, 100 * (F(1) - Fr) / Fr, E(1), E(3));
        end
    end
end
fclose(fid);
tr_log(root, 'paper-1 mesh checks finished: summary/paper1_mesh.csv');
end
