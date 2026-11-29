function nf = tr_faces(G, h)
%  TR_FACES - number of boundary elements of a geometry (same rule as tr_rodmesh), without building it.
nf = 0;
for i = 1:numel(G.caps)
    c = G.caps(i);  n = [ceil(pi * c.D / h), 2 * ceil(pi * c.D / (4 * h)), ceil((c.L - c.D) / h) + 1];
    nf = nf + n(1) * (n(2) + n(3));
end
end
