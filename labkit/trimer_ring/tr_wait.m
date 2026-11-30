function tr_wait(G, h, lams, C, root)
%  TR_WAIT - make sure the results of (G, h, lams) exist: solve what nobody is solving, wait for what other workers are
%  solving. Used wherever the campaign reads results (tuning, ranking, summaries), so all workers see the same data.
odir = fullfile(root, 'results', sprintf('h%g', h), G.key);
shown = false;
while true
    tr_solve(G, h, lams, C, root);                       % takes every wavelength that is free (none if all are done)
    miss = lams(arrayfun(@(l) ~exist(fullfile(odir, sprintf('lam_%g.csv', l)), 'file'), lams));
    if isempty(miss), return; end
    if ~shown, tr_log(root, sprintf('  waiting for another worker: %s h=%g lambda %s', G.key, h, mat2str(miss))); shown = true; end
    pause(30);
end
end
