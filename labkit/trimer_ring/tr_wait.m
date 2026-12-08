function tr_wait(G, h, lams, C, root)
%  TR_WAIT - make sure the results of (G, h, lams) exist: solve what nobody is solving, wait for what other workers are
%  solving. Used wherever the campaign reads results (tuning, ranking, summaries), so all workers see the same data.
odir = fullfile(root, 'results', sprintf('h%g', h), G.key);
[~, totm] = tr_freemem();  need = 1.7e-7 * (1.25 * tr_faces(G, h)) ^ 2;
if totm > 0 && 1.3 * need > 0.9 * totm
    tr_log(root, sprintf('  skipped %s h=%g: needs ~%.0f GB, this PC has %.0f GB', G.key, h, need, totm));  return
end
shown = false;  tw = tic;  nrep = 1;
while true
    tr_solve(G, h, lams, C, root);                       % takes every wavelength that is free (none if all are done)
    miss = lams(arrayfun(@(l) ~exist(fullfile(odir, sprintf('lam_%g.csv', l)), 'file'), lams));
    if isempty(miss), return; end
    if ~shown, tr_log(root, sprintf('  waiting for another worker: %s h=%g lambda %s', G.key, h, mat2str(miss))); shown = true; end
    if toc(tw) > nrep * 1800                               % every 30 min: say who holds the job (for diagnosis)
        nrep = nrep + 1;
        for l = miss(:)'
            of = fullfile(odir, sprintf('lam_%g.lock', l), 'owner.txt');  s = 'no owner file';
            if exist(of, 'file'), s = ['pid ' regexprep(strtrim(fileread(of)), '\s*\n\s*', ' since ')]; end
            tr_log(root, sprintf('  still waiting (%.1f h): %s h=%g lambda %g, lock held by %s', toc(tw) / 3600, G.key, h, l, s));
        end
    end
    pause(30);
end
end
