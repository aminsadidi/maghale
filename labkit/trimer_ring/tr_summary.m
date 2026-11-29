function tr_summary(root, C, plan, Lt)
%  TR_SUMMARY - tables and figures of the campaign (summary/), English labels.
sd = fullfile(root, 'summary');  if ~exist(sd, 'dir'), mkdir(sd); end
% ---- tuning table
fid = fopen(fullfile(sd, 'tuning.csv'), 'w');  fprintf(fid, 'band_nm,R_nm,gap_nm,L_best_nm\n');
k = keys(Lt);
for i = 1:numel(k), p = sscanf(strrep(k{i}, '_', ' '), '%f'); fprintf(fid, '%g,%g,%g,%g\n', p(1), p(2), 2 * p(2), Lt(k{i})); end
fclose(fid);
% ---- screening table
fid = fopen(fullfile(sd, 'screening.csv'), 'w');
fprintf(fid, 'key,family,band_nm,R_nm,L_nm,L3_nm,a_param,rtip_nm,mirrored,min_rod_gap_nm,Fp_x,Fp_y,Fp_best,theta_best_deg,eta_x,eta_best,coll_NA09_best,dir_y_best,K2x,K2y,tau_ab_ps_best,I_best_1ueV,I_best_10ueV,score_best,Fp_best_y5,Fp_best_y10\n');
rows = {};
for i = 1:numel(plan)
    G = plan{i}{1};  b = plan{i}{2};
    f = fullfile(root, 'results', sprintf('h%g', C.hscreen), G.key, sprintf('lam_%g.csv', b));
    if ~exist(f, 'file'), continue; end
    m = tr_metrics(f, C);  m5 = tr_metrics(f, C, 'y5');  m10 = tr_metrics(f, C, 'y10');
    fprintf(fid, '%s,%s,%d,%g,%g,%g,%g,%g,%d,%.1f,%.4g,%.4g,%.4g,%g,%.4f,%.4f,%.4f,%.3f,%.4g,%.4g,%.4g,%.4f,%.4f,%.4f,%.4g,%.4g\n', ...
        G.key, G.fam, b, G.R, G.L, G.L3, G.a, G.b, G.mirrored, G.dsurf, m.Fp_x, m.Fp_y, m.Fp_best, m.theta, m.eta_x, m.eta_best, ...
        m.coll_best, m.diry_best, m.K2x, m.K2y, m.tau_ab_ps_best, m.I_best(1), m.I_best(end), m.score_best, m5.Fp_best, m10.Fp_best);
    rows{end + 1} = struct('G', G, 'b', b, 'm', m); %#ok<AGROW>
end
fclose(fid);
if isempty(rows), return; end
% ---- figures per band: RING vs phi and SHIFT vs xoff, for every R
cols = lines(numel(C.R));
for b = C.bands
    fh = figure('Visible', 'off', 'Position', [50 50 1500 820]);
    for fi = 1:2
        fam = {'ring', 'shift'};  fam = fam{fi};
        for q = 1:3
            ax = subplot(2, 3, (fi - 1) * 3 + q);  hold(ax, 'on');  box(ax, 'on');
            for r = 1:numel(C.R)
                sel = rows(cellfun(@(x) strcmp(x.G.fam, fam) && x.b == b && x.G.R == C.R(r) && x.G.b == famb(fam, C) && x.G.L3 == x.G.L, rows));
                if isempty(sel), continue; end
                a = cellfun(@(x) x.G.a, sel);  [a, o] = sort(a);  sel = sel(o);
                switch q
                    case 1, y = cellfun(@(x) x.m.Fp_best, sel);  yl = 'Fp (best in-plane dipole, centre)';  set(ax, 'YScale', 'log');
                    case 2, y = cellfun(@(x) x.m.eta_best, sel) * 100;  yl = 'antenna efficiency (%)';
                    case 3, y = cellfun(@(x) x.m.score_best, sel);  yl = 'score = eta x coll(NA0.9) x I(10 ueV)';
                end
                plot(ax, a, y, '-o', 'Color', cols(r, :), 'LineWidth', 1.6, 'DisplayName', sprintf('R = %g nm (gap %g)', C.R(r), 2 * C.R(r)));
            end
            ylabel(ax, yl);
            if fi == 1, xlabel(ax, 'phi: angle of R3 on the circle (deg)'); else, xlabel(ax, 'xoff: lateral shift of the vertical R3 (nm)'); end
            if q == 1, legend(ax, 'show', 'Location', 'best'); title(ax, sprintf('%s family, band %d nm', upper(fam), b)); end
        end
    end
    print(fh, fullfile(sd, sprintf('screening_%d.png', b)), '-dpng', '-r130');  close(fh);
end
% ---- sketches of the 8 best geometries (per score) with their numbers
sc = cellfun(@(x) x.m.score_best, rows);  [~, o] = sort(sc, 'descend');  o = o(1:min(8, numel(o)));
fh = figure('Visible', 'off', 'Position', [50 50 1600 800]);
for k = 1:numel(o)
    x = rows{o(k)};  ax = subplot(2, 4, k);  hold(ax, 'on');  axis(ax, 'equal');  box(ax, 'on');
    for i = 1:numel(x.G.caps), drawcap(ax, x.G.caps(i)); end
    plot(ax, 0, 0, 'r.', 'MarkerSize', 18);
    th = x.m.theta;  quiver(ax, -12 * cosd(th), -12 * sind(th), 24 * cosd(th), 24 * sind(th), 0, 'r', 'LineWidth', 1.5, 'MaxHeadSize', 0.8);
    title(ax, {sprintf('#%d %s', k, x.G.label), sprintf('band %d: Fp %.0f, eta %.2f, score %.3f', x.b, x.m.Fp_best, x.m.eta_best, x.m.score_best)}, 'FontSize', 8);
    xlim(ax, [-350 350]);  ylim(ax, [-120 420]);
end
print(fh, fullfile(sd, 'best_geometries.png'), '-dpng', '-r130');  close(fh);
% ---- spectra of every geometry computed at the fine mesh
d = dir(fullfile(root, 'results', sprintf('h%g', C.hfine), '*'));  d = d([d.isdir] & ~startsWith({d.name}, '.'));
fh = figure('Visible', 'off', 'Position', [50 50 1300 520]);  ax1 = subplot(1, 2, 1); hold(ax1, 'on'); ax2 = subplot(1, 2, 2); hold(ax2, 'on');
fid = fopen(fullfile(sd, 'spectra.csv'), 'w');  fprintf(fid, 'key,lambda_nm,Fp_x,Fp_best,theta,eta_best,coll_best,dir_y_best,K2x\n');
for i = 1:numel(d)
    f = dir(fullfile(d(i).folder, d(i).name, 'lam_*.csv'));
    if numel(f) < 5, continue; end
    M = [];
    for j = 1:numel(f)
        m = tr_metrics(fullfile(f(j).folder, f(j).name), C);  M(end + 1, :) = [m.lambda, m.Fp_x, m.Fp_best, m.theta, m.eta_best, m.coll_best, m.diry_best, m.K2x]; %#ok<AGROW>
    end
    M = sortrows(M, 1);
    for j = 1:size(M, 1), fprintf(fid, '%s,%g,%.4g,%.4g,%g,%.4f,%.4f,%.3f,%.4g\n', d(i).name, M(j, :)); end
    semilogy(ax1, M(:, 1), M(:, 3), '-o', 'LineWidth', 1.4, 'DisplayName', strrep(d(i).name, '_', ' '));
    plot(ax2, M(:, 1), 100 * M(:, 5), '-o', 'LineWidth', 1.4, 'DisplayName', strrep(d(i).name, '_', ' '));
end
fclose(fid);
for ax = [ax1 ax2]
    for b = C.bands, xline_(ax, b); end
    xlabel(ax, 'wavelength (nm)');  box(ax, 'on');
end
set(ax1, 'YScale', 'log');  ylabel(ax1, 'Fp (best in-plane dipole, centre)');  ylabel(ax2, 'antenna efficiency (%)');  legend(ax1, 'show', 'FontSize', 6);
print(fh, fullfile(sd, 'spectra_best.png'), '-dpng', '-r130');  close(fh);
end

function drawcap(ax, c)
t = linspace(0, 2 * pi, 80);  r = c.D / 2;  a = (c.L - c.D) / 2;  v = [-c.u(2), c.u(1)];
p1 = c.c(1:2) - a * c.u(1:2);  p2 = c.c(1:2) + a * c.u(1:2);
th0 = atan2(c.u(2), c.u(1));  s1 = linspace(th0 + pi / 2, th0 + 3 * pi / 2, 40);  s2 = linspace(th0 - pi / 2, th0 + pi / 2, 40);
X = [p1(1) + r * cos(s1), p2(1) + r * cos(s2)];  Y = [p1(2) + r * sin(s1), p2(2) + r * sin(s2)];
fill(ax, [X X(1)], [Y Y(1)], [0.91 0.77 0.42], 'EdgeColor', [0.54 0.43 0.11]);  %#ok<NASGU>
end

function xline_(ax, x)
yl = get(ax, 'YLim');  plot(ax, [x x], yl, ':', 'Color', [0.4 0.4 0.4], 'HandleVisibility', 'off');
end

function b = famb(fam, C)
if strcmp(fam, 'shift'), b = C.sgap(1); else, b = 0; end
end
