function G = tr_geom(fam, R, L, L3, a, b, C)
%  TR_GEOM - one geometry: dimer (tips at x = -R, +R, arm length L) plus, unless fam = 'dimer', a third rod R3 (length L3).
%    fam = 'ring'  : a = phi (deg), b = rtip (nm): R3 along the radius at angle phi, inner tip at distance R + rtip
%    fam = 'shift' : a = xoff (nm), b = sgap   : R3 vertical (+y), inner tip at (xoff, D/2 + sgap), i.e. sgap nm above the
%                    top surface of the dimer, slid sideways (at xoff = 0 it is straight above the emitter)
%    fam = 'dolmen': a = Y3 (nm, centre height), b unused : R3 parallel to x, centred at (0, Y3)
%    fam = 'dimer' : no R3
%    fam = 'single': only the left rod, its tip at x = -R (emitter positions from C.pos, e.g. on the +x axis)
%  Output: struct with capsules (centre c, unit axis u, length L, diameter D), validity flags, a canonical key
%  (mirror image x -> -x is mapped onto x >= 0, so a geometry and its mirror image share one key and are computed once).
D = C.D;
caps = struct('c', {[-(R + L / 2), 0, 0], [R + L / 2, 0, 0]}, 'u', {[1 0 0], [1 0 0]}, 'L', {L, L}, 'D', {D, D});
if strcmp(fam, 'single'), caps = caps(1); end
G.fam = fam; G.R = R; G.L = L; G.L3 = L3; G.a = a; G.b = b; G.mirrored = false;
switch fam
    case 'ring'
        u = [cosd(a), sind(a), 0];  tip = (R + b) * u;
        caps(3) = struct('c', tip + u * L3 / 2, 'u', u, 'L', L3, 'D', D);
    case 'shift'
        u = [0 1 0];  tip = [a, D / 2 + b, 0];
        caps(3) = struct('c', tip + u * L3 / 2, 'u', u, 'L', L3, 'D', D);
    case 'dolmen'
        caps(3) = struct('c', [0, a, 0], 'u', [1 0 0], 'L', L3, 'D', D);
    case {'dimer', 'single'}
    otherwise, error('tr_geom: unknown family %s', fam);
end
if numel(caps) == 3 && caps(3).c(1) < -1e-9          % canonical orientation: R3 centre at x >= 0
    caps(3).c(1) = -caps(3).c(1);  caps(3).u(1) = -caps(3).u(1);  G.mirrored = true;
end
G.caps = caps;
% ---- validity: rod-rod and emitter-rod distances
G.ok = true;  G.why = '';  G.dsurf = inf;
for i = 1:numel(caps)
    for j = i + 1:numel(caps)
        [p1, q1] = ends(caps(i));  [p2, q2] = ends(caps(j));
        ds = tr_segdist(p1, q1, p2, q2) - caps(i).D / 2 - caps(j).D / 2;  G.dsurf = min(G.dsurf, ds);
        if ds < C.dmin, G.ok = false; G.why = sprintf('rods %d and %d only %.1f nm apart', i, j, ds); end
    end
end
G.posok = true(size(C.pos, 1), 1);
for ip = 1:size(C.pos, 1)
    for i = 1:numel(caps)
        [p1, q1] = ends(caps(i));
        if tr_segdist(C.pos(ip, :), C.pos(ip, :), p1, q1) - caps(i).D / 2 < C.emin, G.posok(ip) = false; end
    end
end
if ~G.posok(1), G.ok = false; G.why = 'emitter (centre) too close to a rod'; end
% ---- canonical key: every capsule rounded to 0.1 nm / 0.1 deg (independent of the family that produced it)
k = sprintf('L%g', round(L * 10) / 10);
if numel(caps) == 3
    c3 = caps(3);  ang = mod(atan2d(c3.u(2), c3.u(1)), 180);
    k = sprintf('%s_R%g_c%g_%g_a%g_L3_%g', k, R, round(c3.c(1) * 10) / 10, round(c3.c(2) * 10) / 10, round(ang * 10) / 10, round(L3 * 10) / 10);
elseif strcmp(fam, 'single')
    k = sprintf('%s_R%g_single', k, R);
else
    k = sprintf('%s_R%g_dimer', k, R);
end
G.key = strrep(k, '.', 'p');  G.key = strrep(G.key, '-', 'm');
G.label = label(G);
end

function [p, q] = ends(c)
p = c.c - c.u * (c.L - c.D) / 2;  q = c.c + c.u * (c.L - c.D) / 2;     % segment of the capsule axis (cap centres)
end

function s = label(G)
switch G.fam
    case 'ring',   s = sprintf('ring R=%g phi=%g rtip=%g L=%g L3=%g', G.R, G.a, G.b, G.L, G.L3);
    case 'shift',  s = sprintf('shift R=%g xoff=%g sgap=%g L=%g L3=%g', G.R, G.a, G.b, G.L, G.L3);
    case 'dolmen', s = sprintf('dolmen R=%g Y3=%g L=%g L3=%g', G.R, G.a, G.L, G.L3);
    case 'single', s = sprintf('single rod L=%g, tip at x=-%g', G.L, G.R);
    otherwise,     s = sprintf('dimer R=%g L=%g', G.R, G.L);
end
end
