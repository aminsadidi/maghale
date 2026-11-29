function m = tr_metrics(fn, C, plab)
%  TR_METRICS - figures of merit of one result file (one geometry, one wavelength) for emitter position PLAB (default 'c').
%  In-plane dipole orientation theta (0 = x): every quantity is a quadratic form of the dipole moment, so the x, y and
%  (x+y)/sqrt2 dipoles give it for any theta:  Q(theta) = Qxx cos^2 + Qyy sin^2 + 2 Qxy sin cos,  Qxy = Qd - (Qxx + Qyy)/2.
%  Returned (x dipole, y dipole and the best in-plane orientation):
%    Fp, eta = T/Fp, coll = fraction of the emitted power into NA 0.9 (+z), diry = P(+y 60 deg)/P(-y 60 deg),
%    K2 = |E_loc . n|^2 / |E_inc|^2 for the matching pump polarisation, I(gamma*) = Gamma / (Gamma + 2 gamma*),
%    score = eta * coll * I(gamma* = C.gstar_ueV(end))   (bright AND indistinguishable single photons)
if nargin < 3, plab = 'c'; end
fid = fopen(fn, 'r');  fgetl(fid);  hdr = strsplit(fgetl(fid), ',');
v = textscan(fid, '%f', 'Delimiter', ',');  fclose(fid);  v = v{1}';
col = @(name) v(find(strcmp(hdr, name), 1));
m.lambda = v(1);  m.faces = v(2);  m.seconds = v(3);
q = @(name, d) col(sprintf('%s_%s_%s', name, d, plab));
F = [q('Fp', 'x'), q('Fp', 'y'), q('Fp', 'd')];  T = [q('T', 'x'), q('T', 'y'), q('T', 'd')];
Pc = [q('f_zNA09', 'x'), q('f_zNA09', 'y'), q('f_zNA09', 'd')] .* T;          % power into the NA 0.9 cone
Py = [q('f_py60', 'x'), q('f_py60', 'y'), q('f_py60', 'd')] .* T;  Pm = [q('f_my60', 'x'), q('f_my60', 'y'), q('f_my60', 'd')] .* T;
th = 0:1:179;  c2 = cosd(th) .^ 2;  s2 = sind(th) .^ 2;  sc = sind(th) .* cosd(th);
qf = @(Q) Q(1) * c2 + Q(2) * s2 + 2 * (Q(3) - (Q(1) + Q(2)) / 2) * sc;
Fth = qf(F);  [Fb, i] = max(Fth);
m.theta = th(i);  m.Fp_x = F(1);  m.Fp_y = F(2);  m.Fp_best = Fb;  m.Fp_z = q('Fp', 'z');
Tth = qf(T);  Cth = qf(Pc);  Yth = qf(Py);  Mth = qf(Pm);
m.eta_x = T(1) / F(1);  m.eta_best = Tth(i) / Fb;
m.coll_x = Pc(1) / T(1);  m.coll_best = Cth(i) / Tth(i);
m.diry_x = Py(1) / Pm(1);  m.diry_best = Yth(i) / Mth(i);
m.K2x = col(['Kxx_' plab]);  m.K2y = col(['Kyy_' plab]);
G0 = 1 / C.tau0_ns;  hb = 0.6582119569;                 % 1/ns, ueV*ns
for k = 1:numel(C.gstar_ueV)
    gs = C.gstar_ueV(k) / hb;
    m.I_x(k) = G0 * F(1) / (G0 * F(1) + 2 * gs);  m.I_best(k) = G0 * Fb / (G0 * Fb + 2 * gs);
end
m.tau_ab_ps_x = 1e3 * C.tau0_ns / F(1);  m.tau_ab_ps_best = 1e3 * C.tau0_ns / Fb;
m.score_x = m.eta_x * m.coll_x * m.I_x(end);  m.score_best = m.eta_best * m.coll_best * m.I_best(end);
end
