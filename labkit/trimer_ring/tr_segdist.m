function d = tr_segdist(p1, q1, p2, q2)
%  TR_SEGDIST - shortest distance between the segments p1-q1 and p2-q2 (3-vectors). Exact (clamped closest points).
%  Two capsules (rods with hemispherical caps) of diameters D1, D2 are separated by d - D1/2 - D2/2.
d1 = q1 - p1;  d2 = q2 - p2;  r = p1 - p2;
a = dot(d1, d1);  e = dot(d2, d2);  f = dot(d2, r);
if a < 1e-12 && e < 1e-12, d = norm(r); return; end
if a < 1e-12
    s = 0;  t = min(max(f / e, 0), 1);
else
    c = dot(d1, r);
    if e < 1e-12
        t = 0;  s = min(max(-c / a, 0), 1);
    else
        b = dot(d1, d2);  den = a * e - b * b;
        if den > 1e-12, s = min(max((b * f - c * e) / den, 0), 1); else, s = 0; end
        t = (b * s + f) / e;
        if t < 0
            t = 0;  s = min(max(-c / a, 0), 1);
        elseif t > 1
            t = 1;  s = min(max((b - c) / a, 0), 1);
        end
    end
end
d = norm((p1 + d1 * s) - (p2 + d2 * t));
end
